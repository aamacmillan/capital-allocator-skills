#!/usr/bin/env python3
"""Compare term sheet offers on economics, and test for a zone of possible agreement.

Deterministic, stdlib only. Reads one JSON file, prints markdown (or --json).
Part of capital-allocator-skills (Apache-2.0). Not legal or investment advice.

Input:
  currency
  company: {common_shares, existing_pool}   required with offers; fully diluted shares
                                            before the round (existing_pool = unissued options)
  offers: [{name, pre_money, amount, pool_target_post, pool_timing,
            liq_pref, participating, participation_cap}]
      pool_timing "pre" (default, the option pool shuffle) or "post"
      participation_cap total return multiple for participating preferred
  exits: [exit equity values]
  zopa: {our_walk_away, our_target, their_estimated_walk_away, their_opening,
         higher_is_better_for_us}       one issue at a time, e.g. pre-money
  scorecard: {issues: {issue: weight}, packages: {name: {issue: score 0-10}}}

Single new series, one preferred class, no existing preferred. For stacked
series and SAFE conversion use the cap-table-dilution script instead.
Effective pre-money = headline pre-money minus the value, at the round price,
of pool shares created before the round (the pool shuffle).

Usage:
  offer_compare.py model.json [--json]

Exit codes: 1 if the report has warnings, else 0; 2 = input error (message on stderr)
"""
import argparse
import json
import sys


class InputError(Exception):
    """Bad input; the message names the key path or location that is wrong."""


def require(obj, key, where):
    if not isinstance(obj, dict):
        raise InputError(f"{where or 'input'} must be an object")
    if key not in obj:
        raise InputError(f"missing key {where}.{key}" if where else f"missing key {key}")
    return obj[key]


def number(v, where, positive=False, unit=False):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise InputError(f"{where} must be a number")
    if positive and v <= 0:
        raise InputError(f"{where} must be positive")
    if unit and not 0 <= v < 1:
        raise InputError(f"{where} must be between 0 and 1")
    return float(v)


def validate(spec):
    if not isinstance(spec, dict):
        raise InputError("top level must be a JSON object")
    if not any(spec.get(k) for k in ("offers", "zopa", "scorecard")):
        raise InputError("nothing to compare: provide at least one of offers, zopa or scorecard")
    offers = spec.get("offers")
    if offers:
        c = require(spec, "company", "")
        if not isinstance(c, dict):
            raise InputError("company must be an object")
        number(require(c, "common_shares", "company"), "company.common_shares", positive=True)
        if "existing_pool" in c:
            v = c["existing_pool"]
            if isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0:
                raise InputError("company.existing_pool must be a non-negative number")
    if offers is not None:
        if not isinstance(offers, list):
            raise InputError("offers must be a list")
        for i, o in enumerate(offers):
            w = f"offers[{i}]"
            if not isinstance(o, dict):
                raise InputError(f"{w} must be an object")
            if not isinstance(require(o, "name", w), str):
                raise InputError(f"{w}.name must be a string")
            pre = number(require(o, "pre_money", w), f"{w}.pre_money", positive=True)
            amt = number(require(o, "amount", w), f"{w}.amount", positive=True)
            tgt = o.get("pool_target_post", 0) or 0
            number(tgt, f"{w}.pool_target_post", unit=True)
            timing = o.get("pool_timing", "pre")
            if timing not in ("pre", "post"):
                raise InputError(f"{w}.pool_timing must be 'pre' or 'post'")
            if timing == "pre" and tgt and tgt * (1 + amt / pre) >= 1:
                raise InputError(f"{w}.pool_target_post is too large for this round size")
            number(o.get("liq_pref", 1.0), f"{w}.liq_pref", positive=True)
            if not isinstance(o.get("participating", False), bool):
                raise InputError(f"{w}.participating must be a boolean")
            cap = o.get("participation_cap")
            if cap is not None:
                number(cap, f"{w}.participation_cap", positive=True)
    exits = spec.get("exits")
    if exits is not None:
        if not isinstance(exits, list):
            raise InputError("exits must be a list")
        for i, x in enumerate(exits):
            number(x, f"exits[{i}]")
    z = spec.get("zopa")
    if z is not None:
        if not isinstance(z, dict):
            raise InputError("zopa must be an object")
        number(require(z, "our_walk_away", "zopa"), "zopa.our_walk_away")
        number(require(z, "their_estimated_walk_away", "zopa"), "zopa.their_estimated_walk_away")
        if not isinstance(z.get("higher_is_better_for_us", True), bool):
            raise InputError("zopa.higher_is_better_for_us must be a boolean")
    sc = spec.get("scorecard")
    if sc is not None:
        if not isinstance(sc, dict):
            raise InputError("scorecard must be an object")
        issues = require(sc, "issues", "scorecard")
        packages = require(sc, "packages", "scorecard")
        if not isinstance(issues, dict) or not issues:
            raise InputError("scorecard.issues must be a non-empty object of weights")
        for k, w in issues.items():
            number(w, f"scorecard.issues.{k}")
        if sum(float(w) for w in issues.values()) <= 0:
            raise InputError("scorecard.issues weights must sum to a positive number")
        if not isinstance(packages, dict):
            raise InputError("scorecard.packages must be an object")
        for name, s in packages.items():
            if not isinstance(s, dict):
                raise InputError(f"scorecard.packages.{name} must be an object")
            for k, v in s.items():
                number(v, f"scorecard.packages.{name}.{k}")


def offer_economics(common, pool0, o):
    pre, amt = float(o["pre_money"]), float(o["amount"])
    tgt = float(o.get("pool_target_post", 0) or 0)
    timing = o.get("pool_timing", "pre")
    S0 = common + pool0
    if timing == "pre" and tgt:
        k = 1 + amt / pre
        p_new = max(0.0, (tgt * k * S0 - pool0) / (1 - tgt * k))
        price = pre / (S0 + p_new)
        inv = amt / price
        total = S0 + p_new + inv
    else:
        price = pre / S0
        inv = amt / price
        total = S0 + inv
        p_new = max(0.0, (tgt * total - pool0) / (1 - tgt)) if tgt else 0.0
        total += p_new
    eff_pre = pre - p_new * price if timing == "pre" else pre
    return {"name": o["name"], "price": price, "new_pool_shares": p_new, "investor_shares": inv, "total_fd": total,
            "common_pct": common / total, "investor_pct": inv / total, "pool_pct": (pool0 + p_new) / total,
            "effective_pre_money": eff_pre, "headline_pre_money": pre, "amount": amt,
            "liq_pref": float(o.get("liq_pref", 1.0)), "participating": bool(o.get("participating", False)),
            "participation_cap": o.get("participation_cap")}


def payout(e, exit_value, common):
    """Split exit equity value between investor and common holders (pool excluded as unissued)."""
    inv, outstanding = e["investor_shares"], common + e["investor_shares"]
    pref = e["liq_pref"] * e["amount"]
    if exit_value <= pref:
        return {"investor": exit_value, "common": 0.0, "converted": False}
    as_converted = exit_value * inv / outstanding
    if not e["participating"]:
        if as_converted > pref:
            return {"investor": as_converted, "common": exit_value - as_converted, "converted": True}
        return {"investor": pref, "common": exit_value - pref, "converted": False}
    take = pref + (exit_value - pref) * inv / outstanding
    cap = e["participation_cap"]
    if cap is not None:
        capped = float(cap) * e["amount"]
        if take > capped:
            if as_converted > capped:
                return {"investor": as_converted, "common": exit_value - as_converted, "converted": True}
            take = capped
    return {"investor": take, "common": exit_value - take, "converted": False}


def zopa(z):
    hib = z.get("higher_is_better_for_us", True)
    ours, theirs = float(z["our_walk_away"]), float(z["their_estimated_walk_away"])
    if hib:
        lo, hi = ours, theirs
    else:
        lo, hi = theirs, ours
    exists = lo <= hi
    return {"exists": exists, "low": lo if exists else None, "high": hi if exists else None,
            "gap": None if exists else lo - hi}


def score(sc):
    w = sc["issues"]
    tw = sum(w.values())
    out = {}
    for name, s in sc["packages"].items():
        missing = [i for i in w if i not in s]
        if missing:
            raise ValueError(f"package {name} missing scores for {missing}")
        out[name] = sum(w[i] * float(s[i]) for i in w) / tw
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))


def report(spec):
    cur = spec.get("currency", "USD")
    c = spec.get("company") or {}
    common, pool0 = float(c.get("common_shares", 0)), float(c.get("existing_pool", 0))
    res, L = {"offers": [], "warnings": []}, ["# Offer comparison", "", "Deterministic output of offer_compare.py. Not legal or investment advice.", ""]
    ex = [float(x) for x in spec.get("exits", [])]
    if spec.get("offers"):
        econ = [offer_economics(common, pool0, o) for o in spec["offers"]]
        L += ["| Offer | Headline pre | Effective pre | Common after | Investor | Pool | Preference |", "|---|---|---|---|---|---|---|"]
        for e in econ:
            pref = f"{e['liq_pref']:.1f}x {'participating' if e['participating'] else 'non-participating'}"
            L.append(f"| {e['name']} | {cur} {e['headline_pre_money']:,.0f} | {cur} {e['effective_pre_money']:,.0f} | {e['common_pct']:.1%} | {e['investor_pct']:.1%} | {e['pool_pct']:.1%} | {pref} |")
            if abs(e["common_pct"] + e["investor_pct"] + e["pool_pct"] - 1) > 1e-9:
                res["warnings"].append(f"{e['name']}: ownership does not sum to 100%")
        if ex:
            L += ["", "Proceeds to existing common holders at each exit:", "",
                  "| Offer | " + " | ".join(f"{cur} {x:,.0f}" for x in ex) + " |", "|" + "---|" * (len(ex) + 1)]
            for e in econ:
                pays = [payout(e, x, common) for x in ex]
                e["exits"] = {str(x): p for x, p in zip(ex, pays)}
                L.append(f"| {e['name']} | " + " | ".join(f"{cur} {p['common']:,.0f}" for p in pays) + " |")
        res["offers"] = econ
    if spec.get("zopa"):
        z = zopa(spec["zopa"])
        res["zopa"] = z
        L += ["", "## Zone of possible agreement", ""]
        L.append(f"- ZOPA exists between {z['low']:,.0f} and {z['high']:,.0f}." if z["exists"] else
                 f"- No ZOPA on this issue: gap of {z['gap']:,.0f}. Move to other issues, improve the alternative, or walk.")
    if spec.get("scorecard"):
        s = score(spec["scorecard"])
        res["scores"] = s
        L += ["", "## Weighted scorecard (0 to 10)", "", "| Package | Score |", "|---|---|"] + [f"| {k} | {v:.2f} |" for k, v in s.items()]
    L += ["", "## Checks", ""] + ([f"- WARNING: {w}" for w in res["warnings"]] or ["- Ownership sums to 100% for every offer."])
    return "\n".join(L) + "\n", res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("model")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        with open(a.model) as fh:
            spec = json.load(fh)
        validate(spec)
    except InputError as exc:
        print(f"error: offer_compare.py: {exc}", file=sys.stderr)
        return 2
    except FileNotFoundError:
        print(f"error: offer_compare.py: file not found: {a.model}", file=sys.stderr)
        return 2
    except IsADirectoryError:
        print(f"error: offer_compare.py: {a.model} is a directory", file=sys.stderr)
        return 2
    except PermissionError:
        print(f"error: offer_compare.py: permission denied: {a.model}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"error: offer_compare.py: cannot read {a.model}: {exc.strerror or exc}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"error: offer_compare.py: invalid JSON in {a.model} at line {exc.lineno}, column {exc.colno}: {exc.msg}",
              file=sys.stderr)
        return 2
    md, res = report(spec)
    print(json.dumps(res, indent=2) if a.json else md)
    return 1 if res["warnings"] else 0


if __name__ == "__main__":
    sys.exit(main())
