#!/usr/bin/env python3
"""Allocation drift, band breaches and rebalancing trades. Deterministic, stdlib only.

Reads one JSON file, prints markdown (or --json).
Part of capital-allocator-skills (Apache-2.0). Not investment advice.

Input:
  holdings: [{name, value, target, band, liquid}]
      target   policy weight (decimal); targets must sum to 1
      band     allowed absolute drift either side of target (default 0.05)
      liquid   false for assets that cannot be traded now (default true)
  cash_flow    contribution (+) or withdrawal (-) to invest now (default 0)
  mode         "bands" (default): trade only breached liquid assets back to
               "rebalance_to" ("target" default, or "edge" of the band) and
               spread the balance across the other liquid assets by target
               weight. "full": move every liquid asset to target, with the
               liquid targets rescaled around the illiquid holdings.
  rebalance_to "target" or "edge"

Rules and limits: illiquid holdings never trade, so an overweight illiquid
sleeve (the denominator effect) shows up as residual drift elsewhere and is
reported, never hidden. Trades ignore costs, taxes, minimum sizes and
settlement; round them in execution, not here.
"""
import argparse
import json
import sys


def plan(holdings, cash_flow=0.0, mode="bands", rebalance_to="target"):
    names = [h["name"] for h in holdings]
    v = {h["name"]: float(h["value"]) for h in holdings}
    t = {h["name"]: float(h["target"]) for h in holdings}
    band = {h["name"]: float(h.get("band", 0.05)) for h in holdings}
    liquid = {h["name"]: bool(h.get("liquid", True)) for h in holdings}
    if abs(sum(t.values()) - 1) > 1e-9:
        raise ValueError(f"targets sum to {sum(t.values()):.4f}, not 1")
    if mode not in ("bands", "full") or rebalance_to not in ("target", "edge"):
        raise ValueError("mode must be bands|full and rebalance_to target|edge")
    before_total = sum(v.values())
    total = before_total + cash_flow
    if total <= 0:
        raise ValueError("total after cash flow must be positive")
    w0 = {n: v[n] / before_total for n in names}
    breached = [n for n in names if abs(w0[n] - t[n]) > band[n] + 1e-12]
    trades = {n: 0.0 for n in names}
    liq = [n for n in names if liquid[n]]
    if not liq:
        raise ValueError("no liquid holdings to trade")
    illiquid_value = sum(v[n] for n in names if not liquid[n])
    if mode == "full":
        tl = sum(t[n] for n in liq)
        for n in liq:
            trades[n] = t[n] / tl * (total - illiquid_value) - v[n]
    else:
        fixed = [n for n in breached if liquid[n]]
        for n in fixed:
            if rebalance_to == "target":
                goal = t[n]
            else:
                goal = t[n] + band[n] if w0[n] > t[n] else t[n] - band[n]
            trades[n] = goal * total - v[n]
        rest = [n for n in liq if n not in fixed]
        balance = cash_flow - sum(trades[n] for n in fixed)
        if rest:
            tr = sum(t[n] for n in rest)
            for n in rest:
                trades[n] = balance * (t[n] / tr if tr else 1 / len(rest))
        elif abs(balance) > 1e-6:
            raise ValueError("no unbreached liquid asset can absorb the balance; use mode full")
    after = {n: v[n] + trades[n] for n in names}
    negative = [n for n in names if after[n] < -1e-6]
    w1 = {n: after[n] / total for n in names}
    residual = [n for n in names if abs(w1[n] - t[n]) > band[n] + 1e-12]
    return {"total_before": before_total, "total_after": total, "weights_before": w0, "breached_before": breached,
            "trades": trades, "values_after": after, "weights_after": w1, "residual_breaches": residual,
            "negative_positions": negative, "turnover": sum(abs(x) for x in trades.values()) / 2 / total}


def report(spec):
    hs = spec["holdings"]
    p = plan(hs, float(spec.get("cash_flow", 0)), spec.get("mode", "bands"), spec.get("rebalance_to", "target"))
    t = {h["name"]: float(h["target"]) for h in hs}
    b = {h["name"]: float(h.get("band", 0.05)) for h in hs}
    warn = []
    if p["residual_breaches"]:
        warn.append("still outside band after trades: " + ", ".join(p["residual_breaches"]) + " (check illiquid holdings or pacing)")
    if p["negative_positions"]:
        warn.append("plan implies negative positions: " + ", ".join(p["negative_positions"]))
    if abs(sum(p["trades"].values()) - float(spec.get("cash_flow", 0))) > 1e-6:
        warn.append("trades do not net to the cash flow")
    cur = spec.get("currency", "USD")
    L = ["# Rebalancing plan", "", "Deterministic output of rebalance.py. Not investment advice. Costs and taxes not modelled.", "",
         f"Total before: {cur} {p['total_before']:,.0f}. Cash flow: {cur} {float(spec.get('cash_flow', 0)):,.0f}. Total after: {cur} {p['total_after']:,.0f}.", "",
         "| Asset | Target | Band | Weight now | Status | Trade | Weight after |", "|---|---|---|---|---|---|---|"]
    for h in hs:
        n = h["name"]
        status = "BREACH" if n in p["breached_before"] else "ok"
        if not h.get("liquid", True):
            status += " (illiquid, held)"
        L.append(f"| {n} | {t[n]:.1%} | +/-{b[n]:.1%} | {p['weights_before'][n]:.1%} | {status} | {cur} {p['trades'][n]:+,.0f} | {p['weights_after'][n]:.1%} |")
    L += ["", f"One-way turnover: {p['turnover']:.1%} of assets.", "", "## Checks", ""]
    L += [f"- WARNING: {x}" for x in warn] or ["- Trades net to the cash flow and every asset ends inside its band."]
    p["warnings"] = warn
    return "\n".join(L) + "\n", p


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
