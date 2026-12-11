#!/usr/bin/env python3
"""Fees-for-equity, vesting and leaver maths for an operator or late co-founder.

Deterministic, stdlib only. Reads one JSON file, prints markdown (or --json).
Part of capital-allocator-skills (Apache-2.0). Not legal, tax or investment advice.

Input:
  currency
  fees: {standard_monthly_fee, cash_monthly_fee, months}
  valuation: {post_money}            reference post-money for the cash equivalent
  risk_premium_multiple              multiple on the cash-equivalent stake for
                                     illiquidity and risk (1.0 = none)
  dilution_retained                  fraction of the stake expected to survive
                                     future rounds (1.0 = none modelled)
  vesting: {total_shares, months, cliff_months, as_of_month}
  leaver: {type: good|bad, fmv_per_share, cost_per_share,
           good_unvested: fmv|cost|forfeit, good_vested: keep|fmv|cost,
           bad_unvested: forfeit|cost|nominal, bad_vested: keep|fmv|lower|cost|nominal,
           nominal_per_share}
  convertible_accrual: {cap_post_money}   monthly fee gap accrues as a post-money
                                     SAFE at this cap (alternative structure)
Maths:
  forgone fees  = (standard - cash) x months
  cash-equivalent stake = forgone fees / post-money
  proposed stake = cash-equivalent x risk_premium_multiple
  stake at exit after dilution = proposed x dilution_retained
  vested(m) = 0 before the cliff, else total x min(m, months) / months
  convertible accrual stake = forgone fees / cap (post-money SAFE arithmetic)
Usage:
  python scripts/fees_for_equity.py examples/fees-for-equity-input.json [--json]
Exit codes: 1 if the report has warnings, else 0; 2 = input error (message on stderr)
"""
import argparse
import json
import sys


class InputError(ValueError):
    "Bad input: missing key, wrong type or impossible value."


def require(obj, key, where):
    if not isinstance(obj, dict):
        raise InputError(f"{where or 'input'} must be an object, got {type(obj).__name__}")
    if key not in obj:
        raise InputError(f"missing key {where}.{key}" if where else f"missing key {key}")
    return obj[key]


def num(val, where, positive=False):
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise InputError(f"{where} must be a number, got {type(val).__name__}")
    if positive and val <= 0:
        raise InputError(f"{where} must be positive, got {val}")
    return float(val)


def validate(spec):
    if not isinstance(spec, dict):
        raise InputError(f"top level must be a JSON object, got {type(spec).__name__}")
    f = require(spec, "fees", "")
    num(require(f, "standard_monthly_fee", "fees"), "fees.standard_monthly_fee", positive=True)
    num(require(f, "cash_monthly_fee", "fees"), "fees.cash_monthly_fee")
    num(require(f, "months", "fees"), "fees.months", positive=True)
    if spec.get("valuation") is not None:
        num(require(spec["valuation"], "post_money", "valuation"), "valuation.post_money", positive=True)
    for k in ("risk_premium_multiple", "dilution_retained"):
        if k in spec:
            num(spec[k], k)
    if spec.get("convertible_accrual") is not None:
        num(require(spec["convertible_accrual"], "cap_post_money", "convertible_accrual"),
            "convertible_accrual.cap_post_money", positive=True)
    if spec.get("vesting") is not None:
        v = spec["vesting"]
        num(require(v, "total_shares", "vesting"), "vesting.total_shares", positive=True)
        num(require(v, "months", "vesting"), "vesting.months", positive=True)
        for k in ("cliff_months", "as_of_month"):
            if k in v:
                num(v[k], f"vesting.{k}")
    if spec.get("leaver") is not None:
        lv = spec["leaver"]
        t = require(lv, "type", "leaver")
        if t not in ("good", "bad"):
            raise InputError("leaver.type must be good or bad")
        num(require(lv, "fmv_per_share", "leaver"), "leaver.fmv_per_share")
        num(require(lv, "cost_per_share", "leaver"), "leaver.cost_per_share")


def forgone(standard, cash, months):
    if cash > standard:
        raise InputError("fees.cash_monthly_fee exceeds fees.standard_monthly_fee; nothing is forgone")
    return (standard - cash) * months


def vested(total, months, cliff, m):
    if m < cliff:
        return 0.0
    return total * min(m, months) / months


def leaver_value(total, vest_months, cliff, m, lv):
    v = vested(total, vest_months, cliff, m)
    u = total - v
    fmv, cost = float(lv["fmv_per_share"]), float(lv["cost_per_share"])
    nominal = float(lv.get("nominal_per_share", 0.0001))
    price = {"fmv": fmv, "cost": cost, "nominal": nominal, "lower": min(fmv, cost), "forfeit": 0.0}
    if lv["type"] == "good":
        uv, vv = lv.get("good_unvested", "cost"), lv.get("good_vested", "keep")
    elif lv["type"] == "bad":
        uv, vv = lv.get("bad_unvested", "forfeit"), lv.get("bad_vested", "keep")
    else:
        raise ValueError("leaver type must be good or bad")
    kept = v if vv == "keep" else 0.0
    cash_vested = 0.0 if vv == "keep" else v * price[vv]
    cash_unvested = u * price[uv]
    return {"vested": v, "unvested": u, "shares_kept": kept, "kept_value_at_fmv": kept * fmv,
            "buyback_cash": cash_vested + cash_unvested, "total_value": kept * fmv + cash_vested + cash_unvested}


def report(spec):
    validate(spec)
    cur = spec.get("currency", "USD")
    res, L = {"warnings": []}, ["# Fees-for-equity model", "", "Deterministic output of fees_for_equity.py. Not legal, tax or investment advice.", ""]
    if spec.get("fees"):
        f = spec["fees"]
        fg = forgone(float(f["standard_monthly_fee"]), float(f["cash_monthly_fee"]), float(f["months"]))
        res["forgone_fees"] = fg
        L += [f"- Forgone fees: ({cur} {float(f['standard_monthly_fee']):,.0f} - {cur} {float(f['cash_monthly_fee']):,.0f}) x {float(f['months']):.0f} months = {cur} {fg:,.0f}"]
        if spec.get("valuation"):
            post = float(spec["valuation"]["post_money"])
            ce = fg / post
            prem = float(spec.get("risk_premium_multiple", 1.0))
            ret = float(spec.get("dilution_retained", 1.0))
            res.update({"cash_equivalent_pct": ce, "proposed_pct": ce * prem, "pct_after_dilution": ce * prem * ret})
            L += [f"- Cash-equivalent stake at {cur} {post:,.0f} post-money: {ce:.2%}",
                  f"- With a {prem:.2f}x risk and illiquidity premium: {ce * prem:.2%}",
                  f"- Expected at exit if {ret:.0%} survives later rounds: {ce * prem * ret:.2%}"]
        if spec.get("convertible_accrual"):
            cap = float(spec["convertible_accrual"]["cap_post_money"])
            res["convertible_pct"] = fg / cap
            L.append(f"- Alternative: fee gap accrued as a post-money SAFE at a {cur} {cap:,.0f} cap converts to {fg / cap:.2%} (before the round's own dilution)")
    if spec.get("vesting"):
        v = spec["vesting"]
        tot, mo, cl, at = float(v["total_shares"]), int(v["months"]), int(v.get("cliff_months", 12)), int(v.get("as_of_month", 0))
        sched = [(m, vested(tot, mo, cl, m)) for m in sorted({cl - 1, cl, mo // 2, mo, at}) if m >= 0]
        res["vesting"] = {str(m): x for m, x in sched}
        L += ["", "## Vesting", "", "| Month | Vested shares | Vested % |", "|---|---|---|"]
        L += [f"| {m} | {x:,.0f} | {x / tot:.0%} |" for m, x in sched]
        if spec.get("leaver"):
            lvr = leaver_value(tot, mo, cl, at, spec["leaver"])
            res["leaver"] = lvr
            L += ["", f"## Leaver outcome at month {at} ({spec['leaver']['type']} leaver)", "",
                  f"- Vested {lvr['vested']:,.0f}, unvested {lvr['unvested']:,.0f}",
                  f"- Shares kept: {lvr['shares_kept']:,.0f} (worth {cur} {lvr['kept_value_at_fmv']:,.0f} at fair market value)",
                  f"- Buyback cash: {cur} {lvr['buyback_cash']:,.0f}",
                  f"- Total value to the leaver: {cur} {lvr['total_value']:,.0f}"]
    L += ["", "## Checks", ""] + ([f"- WARNING: {w}" for w in res["warnings"]] or ["- No warnings."])
    return "\n".join(L) + "\n", res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("model")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        with open(a.model) as fh:
            spec = json.load(fh)
    except FileNotFoundError:
        print(f"error: fees_for_equity.py: file not found: {a.model}", file=sys.stderr)
        return 2
    except IsADirectoryError:
        print(f"error: fees_for_equity.py: {a.model} is a directory", file=sys.stderr)
        return 2
    except PermissionError:
        print(f"error: fees_for_equity.py: permission denied: {a.model}", file=sys.stderr)
        return 2
    except OSError as e:
        print(f"error: fees_for_equity.py: cannot read {a.model}: {e.strerror or e}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as e:
        print(f"error: fees_for_equity.py: invalid JSON in {a.model} at line {e.lineno}, column {e.colno}: {e.msg}", file=sys.stderr)
        return 2
    try:
        md, res = report(spec)
    except InputError as e:
        print(f"error: fees_for_equity.py: {e}", file=sys.stderr)
        return 2
    print(json.dumps(res, indent=2) if a.json else md)
    return 1 if res["warnings"] else 0


if __name__ == "__main__":
    sys.exit(main())
