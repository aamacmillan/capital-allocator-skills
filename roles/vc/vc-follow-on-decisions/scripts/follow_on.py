#!/usr/bin/env python3
"""Follow-on and reserve maths for a venture position. Deterministic, stdlib only.

Reads one JSON file and prints a markdown report (or JSON with --json).
Part of capital-allocator-skills (Apache-2.0). Not investment advice.

Input keys (all optional except where a section needs them):
  currency                 "USD" by default
  position: {ownership, invested, entry_post_money}
      ownership            current fully diluted ownership, e.g. 0.08
      invested             cost basis to date
      entry_post_money     post-money of our first entry (for the step-up)
  round: {pre_money, amount, pool_increase_post, participation}
      pool_increase_post   new unissued pool created in the round as a
                           fraction of post-money fully diluted (pre-money
                           pool, so it dilutes existing holders only)
      participation        fraction of our contractual pro rata we take (0..1+)
  scenarios: [{name, prob, exit_equity_value}]
      probabilities must sum to 1
  retention_to_exit        fraction of post-round ownership kept to exit
                           after future dilution (default 1.0)
  hurdle_multiple          minimum expected gross multiple on new money
  reserves: {initial_check, companies, rounds: [{name, graduation_prob, check}]}
      graduation_prob is the probability of reaching that round given the
      previous one was reached

Conventions: ownership maths on a fully diluted basis; proceeds ignore
liquidation preferences (run the cap-table-dilution waterfall when a
preference stack matters); expected values are probability weighted, not
forecasts.

Usage:
  follow_on.py <model.json> [--json]
  Exit codes: 1 if the report has warnings else 0; 2 = input error (message on stderr)
"""
import argparse
import json
import sys


class InputError(Exception):
    "Bad input: message is printed as one line on stderr and the exit code is 2"


def require(obj, key, where):
    if not isinstance(obj, dict):
        raise InputError(f"{where} must be an object, got {type(obj).__name__}")
    if key not in obj:
        raise InputError(f"missing key {where}.{key}")
    return obj[key]


def num(val, where, positive=False):
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise InputError(f"{where} must be a number, got {type(val).__name__}")
    if positive and val <= 0:
        raise InputError(f"{where} must be positive, got {val}")
    return float(val)


def validate(spec):
    "Check the whole spec up front so the maths never sees bad input"
    if not isinstance(spec, dict):
        raise InputError(f"top level must be a JSON object, got {type(spec).__name__}")
    if not any(k in spec for k in ("position", "round", "scenarios", "reserves")):
        raise InputError("missing key position (the model has no position, round, scenarios or reserves)")
    pos, rnd = spec.get("position"), spec.get("round")
    if pos is not None:
        own = num(require(pos, "ownership", "position"), "position.ownership")
        if not 0 <= own < 1:
            raise InputError(f"position.ownership must be in [0, 1), got {own}")
        if "entry_post_money" in pos:
            num(pos["entry_post_money"], "position.entry_post_money", positive=True)
    if rnd is not None:
        pre = num(require(rnd, "pre_money", "round"), "round.pre_money", positive=True)
        amount = num(require(rnd, "amount", "round"), "round.amount", positive=True)
        pool = num(rnd.get("pool_increase_post", 0.0), "round.pool_increase_post")
        part = num(rnd.get("participation", 1.0), "round.participation")
        if pool < 0:
            raise InputError(f"round.pool_increase_post must not be negative, got {pool}")
        if part < 0:
            raise InputError(f"round.participation must not be negative, got {part}")
        if amount / (pre + amount) + pool >= 1:
            raise InputError("round.amount plus round.pool_increase_post must be below 100% of post-money")
    if "scenarios" in spec:
        sc = spec["scenarios"]
        if not isinstance(sc, list):
            raise InputError(f"scenarios must be a list, got {type(sc).__name__}")
        total = 0.0
        for i, s in enumerate(sc):
            w = f"scenarios[{i}]"
            require(s, "name", w)
            total += num(require(s, "prob", w), w + ".prob")
            num(require(s, "exit_equity_value", w), w + ".exit_equity_value")
        if sc and abs(total - 1) > 1e-9:
            raise InputError(f"scenario probabilities sum to {total:.6f}, not 1")
    if "retention_to_exit" in spec:
        num(spec["retention_to_exit"], "retention_to_exit")
    if "hurdle_multiple" in spec:
        num(spec["hurdle_multiple"], "hurdle_multiple")
    if "reserves" in spec:
        rv = spec["reserves"]
        num(require(rv, "initial_check", "reserves"), "reserves.initial_check", positive=True)
        rounds = require(rv, "rounds", "reserves")
        if not isinstance(rounds, list):
            raise InputError(f"reserves.rounds must be a list, got {type(rounds).__name__}")
        for i, r in enumerate(rounds):
            w = f"reserves.rounds[{i}]"
            require(r, "name", w)
            p = num(require(r, "graduation_prob", w), w + ".graduation_prob")
            if not 0 <= p <= 1:
                raise InputError(f"{w}.graduation_prob must be in [0, 1], got {p}")
            num(require(r, "check", w), w + ".check", positive=True)
        if "companies" in rv:
            c = rv["companies"]
            if isinstance(c, bool) or not isinstance(c, int) or c < 1:
                raise InputError(f"reserves.companies must be a positive integer, got {c}")


def pro_rata(ownership, pre_money, amount, pool_increase_post=0.0, participation=1.0):
    if not 0 <= ownership < 1:
        raise ValueError("ownership must be in [0, 1)")
    if pre_money <= 0 or amount <= 0:
        raise ValueError("pre_money and amount must be positive")
    post = pre_money + amount
    new_money_share = amount / post
    if new_money_share + pool_increase_post >= 1:
        raise ValueError("new money plus pool increase must be below 100% of post")
    own_if_pass = ownership * (1 - new_money_share - pool_increase_post)
    contractual = ownership * amount
    check = contractual * participation
    own_if_invest = own_if_pass + check / post
    maintain_check = (ownership - own_if_pass) * post
    return {
        "post_money": post,
        "ownership_if_pass": own_if_pass,
        "contractual_pro_rata_check": contractual,
        "check": check,
        "ownership_if_invest": own_if_invest,
        "check_to_fully_maintain": maintain_check,
        "round_price_step_up": None,
    }


def scenario_value(scenarios, ownership_from_check, check, retention=1.0):
    total = sum(float(s["prob"]) for s in scenarios)
    if abs(total - 1) > 1e-9:
        raise ValueError(f"scenario probabilities sum to {total:.6f}, not 1")
    rows, ev = [], 0.0
    for s in scenarios:
        proceeds = ownership_from_check * retention * float(s["exit_equity_value"])
        ev += float(s["prob"]) * proceeds
        rows.append({"name": s["name"], "prob": float(s["prob"]),
                     "proceeds": proceeds, "multiple": proceeds / check if check else 0.0})
    p_loss = sum(r["prob"] for r in rows if r["multiple"] < 1)
    return {"rows": rows, "expected_proceeds": ev,
            "expected_multiple": ev / check if check else 0.0, "prob_below_1x": p_loss}


def reserves(initial_check, rounds, companies=1):
    reach, exp_follow, rows = 1.0, 0.0, []
    for r in rounds:
        p = float(r["graduation_prob"])
        if not 0 <= p <= 1:
            raise ValueError("graduation_prob must be in [0, 1]")
        reach *= p
        e = reach * float(r["check"])
        exp_follow += e
        rows.append({"name": r["name"], "prob_reached": reach, "check": float(r["check"]), "expected": e})
    return {"rows": rows, "expected_follow_on_per_company": exp_follow,
            "reserve_ratio": exp_follow / initial_check if initial_check else 0.0,
            "initial_total": initial_check * companies,
            "reserves_total": exp_follow * companies,
            "max_follow_on_per_company": sum(float(r["check"]) for r in rounds)}


def money(x, cur):
    return f"{cur} {x:,.0f}"


def report(spec):
    cur = spec.get("currency", "USD")
    out, res, warn = ["# Follow-on and reserves model", "",
                      "Deterministic output of follow_on.py. Not investment advice. Proceeds ignore preferences unless stated.", ""], {}, []
    pos, rnd = spec.get("position"), spec.get("round")
    if pos and rnd:
        pr = pro_rata(float(pos["ownership"]), float(rnd["pre_money"]), float(rnd["amount"]),
                      float(rnd.get("pool_increase_post", 0)), float(rnd.get("participation", 1.0)))
        if pos.get("entry_post_money"):
            pr["round_price_step_up"] = float(rnd["pre_money"]) / float(pos["entry_post_money"])
        res["pro_rata"] = pr
        out += ["## Pro rata", "",
                f"- Post-money: {money(pr['post_money'], cur)}",
                f"- Ownership if we pass: {pr['ownership_if_pass']:.2%} (from {float(pos['ownership']):.2%})",
                f"- Contractual pro rata (ownership x round): {money(pr['contractual_pro_rata_check'], cur)}",
                f"- Check modelled ({float(rnd.get('participation', 1.0)):.0%} of pro rata): {money(pr['check'], cur)}",
                f"- Ownership if we invest: {pr['ownership_if_invest']:.2%}",
                f"- Check needed to fully hold ownership (covers pool dilution too): {money(pr['check_to_fully_maintain'], cur)}"]
        if pr["round_price_step_up"]:
            out.append(f"- Valuation step-up since entry (this pre-money / entry post-money): {pr['round_price_step_up']:.2f}x")
        out.append("")
        if spec.get("scenarios") and pr["check"] > 0:
            own_new = pr["check"] / pr["post_money"]
            sv = scenario_value(spec["scenarios"], own_new, pr["check"], float(spec.get("retention_to_exit", 1.0)))
            res["follow_on_scenarios"] = sv
            out += ["## Value of the follow-on dollars only", "",
                    "| Scenario | Probability | Proceeds | Multiple |", "|---|---|---|---|"]
            out += [f"| {r['name']} | {r['prob']:.0%} | {money(r['proceeds'], cur)} | {r['multiple']:.2f}x |" for r in sv["rows"]]
            out += ["", f"- Expected multiple on the follow-on: {sv['expected_multiple']:.2f}x",
                    f"- Probability of returning less than 1x: {sv['prob_below_1x']:.0%}"]
            h = spec.get("hurdle_multiple")
            if h is not None:
                ok = sv["expected_multiple"] >= float(h)
                res["clears_hurdle"] = ok
                out.append(f"- Hurdle {float(h):.2f}x: {'CLEARS' if ok else 'DOES NOT CLEAR'} (decision rule input, not a decision)")
            out.append("")
    if spec.get("reserves"):
        rv = spec["reserves"]
        r = reserves(float(rv["initial_check"]), rv["rounds"], int(rv.get("companies", 1)))
        res["reserves"] = r
        out += ["## Reserve plan", "", "| Round | Probability reached | Check if reached | Expected |", "|---|---|---|---|"]
        out += [f"| {x['name']} | {x['prob_reached']:.0%} | {money(x['check'], cur)} | {money(x['expected'], cur)} |" for x in r["rows"]]
        out += ["", f"- Expected follow-on per company: {money(r['expected_follow_on_per_company'], cur)}",
                f"- Reserve ratio (expected follow-on / initial check): {r['reserve_ratio']:.2f}",
                f"- Portfolio of {int(rv.get('companies', 1))}: initial {money(r['initial_total'], cur)}, reserves {money(r['reserves_total'], cur)}",
                f"- Worst case per company if every round happens: {money(r['max_follow_on_per_company'], cur)}", ""]
    res["warnings"] = warn
    return "\n".join(out) + "\n", res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("model")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        with open(a.model) as f:
            spec = json.load(f)
        validate(spec)
        md, res = report(spec)
    except json.JSONDecodeError as e:
        print(f"error: follow_on.py: invalid JSON in {a.model} at line {e.lineno}, column {e.colno}: {e.msg}", file=sys.stderr)
        return 2
    except FileNotFoundError:
        print(f"error: follow_on.py: file not found: {a.model}", file=sys.stderr)
        return 2
    except IsADirectoryError:
        print(f"error: follow_on.py: {a.model} is a directory", file=sys.stderr)
        return 2
    except PermissionError:
        print(f"error: follow_on.py: permission denied: {a.model}", file=sys.stderr)
        return 2
    except OSError as e:
        print(f"error: follow_on.py: cannot read {a.model}: {e.strerror or e}", file=sys.stderr)
        return 2
    except InputError as e:
        print(f"error: follow_on.py: {e}", file=sys.stderr)
        return 2
    print(json.dumps(res, indent=2) if a.json else md)
    return 1 if res["warnings"] else 0


if __name__ == "__main__":
    sys.exit(main())
