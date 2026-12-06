#!/usr/bin/env python3
"""Required return and liquidity coverage for an investment policy statement.

Deterministic, stdlib only. Reads one JSON file, prints markdown (or --json).
Part of capital-allocator-skills (Apache-2.0). Not investment advice.

Input:
  spending_rate      annual payout as a fraction of assets, e.g. 0.04
  inflation          expected annual inflation, e.g. 0.025
  costs              all-in annual costs (fees, admin) as a fraction, e.g. 0.008
  real_growth        optional extra real growth target, e.g. 0.0
  expected_vol       optional portfolio volatility to convert to arithmetic
  liquidity: {assets_liquid_30d, annual_outflows, unfunded_commitments_24m,
              months_required, stress_haircut}
Maths:
  required geometric nominal return = (1+s)(1+i)(1+c)(1+g) - 1
  the additive shortcut s+i+c+g understates it; both are shown
  arithmetic mean needed ~= geometric + vol^2 / 2 (volatility drag)
  coverage = liquid assets after haircut / (outflows for the required months
             + unfunded commitments expected over 24 months)
"""
import argparse
import json
import sys


def required_return(spending_rate, inflation, costs, real_growth=0.0, expected_vol=None):
    geo = (1 + spending_rate) * (1 + inflation) * (1 + costs) * (1 + real_growth) - 1
    add = spending_rate + inflation + costs + real_growth
    arith = geo + expected_vol ** 2 / 2 if expected_vol is not None else None
    return {"geometric": geo, "additive_shortcut": add, "arithmetic_needed": arith}


def liquidity(assets_liquid_30d, annual_outflows, unfunded_commitments_24m, months_required=24, stress_haircut=0.0):
    need = annual_outflows * months_required / 12 + unfunded_commitments_24m
    have = assets_liquid_30d * (1 - stress_haircut)
    return {"need": need, "have_after_haircut": have, "coverage": have / need if need else float("inf")}


def report(spec):
    r = required_return(float(spec["spending_rate"]), float(spec["inflation"]), float(spec["costs"]),
                        float(spec.get("real_growth", 0)), spec.get("expected_vol"))
    res = {"required_return": r, "warnings": []}
    L = ["# Required return and liquidity", "", "Deterministic output of required_return.py. Not investment advice.", "",
         f"- Required geometric nominal return: {r['geometric']:.2%}",
         f"- Additive shortcut (understates): {r['additive_shortcut']:.2%}"]
    if r["arithmetic_needed"] is not None:
        L.append(f"- Arithmetic mean needed at {float(spec['expected_vol']):.1%} volatility: {r['arithmetic_needed']:.2%}")
    if spec.get("liquidity"):
        q = spec["liquidity"]
        lq = liquidity(float(q["assets_liquid_30d"]), float(q["annual_outflows"]), float(q["unfunded_commitments_24m"]),
                       float(q.get("months_required", 24)), float(q.get("stress_haircut", 0)))
        res["liquidity"] = lq
        L += ["", f"- Liquidity need ({float(q.get('months_required', 24)):.0f} months of outflows plus unfunded commitments): {lq['need']:,.0f}",
              f"- Liquid within 30 days after a {float(q.get('stress_haircut', 0)):.0%} stress haircut: {lq['have_after_haircut']:,.0f}",
              f"- Coverage: {lq['coverage']:.2f}x"]
        if lq["coverage"] < 1:
            res["warnings"].append("liquidity coverage below 1.0x")
    L += ["", "## Checks", ""] + ([f"- WARNING: {w}" for w in res["warnings"]] or ["- No warnings."])
    return "\n".join(L) + "\n", res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("model")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    with open(a.model) as f:
        spec = json.load(f)
    md, res = report(spec)
    print(json.dumps(res, indent=2) if a.json else md)
    return 1 if res["warnings"] else 0


if __name__ == "__main__":
    sys.exit(main())
