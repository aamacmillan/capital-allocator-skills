#!/usr/bin/env python3
"""Compare adviser fee proposals for a capital raise, for either side.

Deterministic, stdlib only. Reads one JSON file, prints markdown (or --json).
Part of capital-allocator-skills (Apache-2.0). Not legal or investment advice.

Input:
  currency
  side: "adviser" or "company" (wording only: fees received or fees paid)
  proposals: [{name, monthly_retainer (default 0), retainer_months (default 0),
               retainer_credited_against_success (bool, default false),
               success_fee_pct (fraction of qualifying capital, default 0)
               OR success_tiers [{up_to (cumulative, null for last), pct}],
               success_fee_fixed (default 0, paid on closing),
               minimum_success_fee (default 0, if any qualifying capital closes),
               success_fee_cap (optional),
               applies_to "introduced" (default) or "all",
               tail_months (default 0), tail_scope "introduced" (default) or "all",
               notice_months (default 0)}]
  scenarios: [{name, probability (0 to 1, must sum to 1), engagement_months,
               raised_introduced, raised_other,
               close_month_introduced, close_month_other}]
      close months are counted from the start and may be later than the
      engagement; success fees on late closings depend on the tail rules.

Retainer paid = monthly_retainer x min(engagement_months + notice_months,
retainer_months). Success fee is earned on introduced capital closing within
engagement_months + tail_months; on other capital only when applies_to is
"all" and the close is during the engagement, or within the tail when
tail_scope is "all". Percentage or tiers apply to qualifying capital, then
the fixed fee, the minimum, the retainer credit (never below zero), the cap.

Usage:
  fee_deal_compare.py model.json [--json]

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
    if unit and not 0 <= v <= 1:
        raise InputError(f"{where} must be between 0 and 1")
    return float(v)


def non_negative(v, where):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0:
        raise InputError(f"{where} must be a non-negative number")
    return float(v)


def validate(spec):
    if not isinstance(spec, dict):
        raise InputError("top level must be a JSON object")
    side = spec.get("side", "company")
    if side not in ("adviser", "company"):
        raise InputError("side must be 'adviser' or 'company'")
    proposals = require(spec, "proposals", "")
    if not isinstance(proposals, list) or not proposals:
        raise InputError("proposals must be a non-empty list")
    for i, p in enumerate(proposals):
        w = f"proposals[{i}]"
        if not isinstance(p, dict):
            raise InputError(f"{w} must be an object")
        if not isinstance(require(p, "name", w), str):
            raise InputError(f"{w}.name must be a string")
        non_negative(p.get("monthly_retainer", 0), f"{w}.monthly_retainer")
        non_negative(p.get("retainer_months", 0), f"{w}.retainer_months")
        if not isinstance(p.get("retainer_credited_against_success", False), bool):
            raise InputError(f"{w}.retainer_credited_against_success must be a boolean")
        non_negative(p.get("success_fee_pct", 0), f"{w}.success_fee_pct")
        tiers = p.get("success_tiers")
        if tiers is not None:
            if not isinstance(tiers, list) or not tiers:
                raise InputError(f"{w}.success_tiers must be a non-empty list")
            for j, t in enumerate(tiers):
                tw = f"{w}.success_tiers[{j}]"
                if not isinstance(t, dict):
                    raise InputError(f"{tw} must be an object")
                up = t.get("up_to")
                if up is not None:
                    non_negative(up, f"{tw}.up_to")
                number(require(t, "pct", tw), f"{tw}.pct")
        non_negative(p.get("success_fee_fixed", 0), f"{w}.success_fee_fixed")
        non_negative(p.get("minimum_success_fee", 0), f"{w}.minimum_success_fee")
        cap = p.get("success_fee_cap")
        if cap is not None:
            non_negative(cap, f"{w}.success_fee_cap")
        if p.get("applies_to", "introduced") not in ("introduced", "all"):
            raise InputError(f"{w}.applies_to must be 'introduced' or 'all'")
        non_negative(p.get("tail_months", 0), f"{w}.tail_months")
        if p.get("tail_scope", "introduced") not in ("introduced", "all"):
            raise InputError(f"{w}.tail_scope must be 'introduced' or 'all'")
        non_negative(p.get("notice_months", 0), f"{w}.notice_months")
    scenarios = require(spec, "scenarios", "")
    if not isinstance(scenarios, list) or not scenarios:
        raise InputError("scenarios must be a non-empty list")
    total = 0.0
    for i, s in enumerate(scenarios):
        w = f"scenarios[{i}]"
        if not isinstance(s, dict):
            raise InputError(f"{w} must be an object")
        if not isinstance(require(s, "name", w), str):
            raise InputError(f"{w}.name must be a string")
        total += number(require(s, "probability", w), f"{w}.probability", unit=True)
        non_negative(require(s, "engagement_months", w), f"{w}.engagement_months")
        non_negative(s.get("raised_introduced", 0), f"{w}.raised_introduced")
        non_negative(s.get("raised_other", 0), f"{w}.raised_other")
        non_negative(s.get("close_month_introduced", 0), f"{w}.close_month_introduced")
        non_negative(s.get("close_month_other", 0), f"{w}.close_month_other")
    if abs(total - 1) > 1e-9:
        raise InputError(f"scenario probabilities must sum to 1 (they sum to {total})")


def tiered_fee(tiers, amount):
    fee, prev = 0.0, 0.0
    for t in tiers:
        up = t.get("up_to")
        if up is None:
            fee += max(0.0, amount - prev) * float(t["pct"])
            break
        if amount > prev:
            fee += (min(amount, float(up)) - prev) * float(t["pct"])
        prev = float(up)
    return fee


def qualifying(p, s, in_engagement_only=False):
    """Capital that earns a success fee; optionally only closings during the engagement."""
    end = s["engagement_months"] + (0 if in_engagement_only else p.get("tail_months", 0))
    q = 0.0
    if s["raised_introduced"] and s["close_month_introduced"] <= end:
        q += s["raised_introduced"]
    if p.get("applies_to", "introduced") == "all" and s["raised_other"]:
        limit = s["engagement_months"]
        if not in_engagement_only and p.get("tail_scope", "introduced") == "all":
            limit = end
        if s["close_month_other"] <= limit:
            q += s["raised_other"]
    return q


def success_fee(p, amount):
    if amount <= 0:
        return 0.0
    tiers = p.get("success_tiers")
    fee = tiered_fee(tiers, amount) if tiers else amount * float(p.get("success_fee_pct", 0))
    fee += float(p.get("success_fee_fixed", 0))
    fee = max(fee, float(p.get("minimum_success_fee", 0)))
    if p.get("retainer_credited_against_success"):
        fee = max(0.0, fee - p["_retainer_paid"])
    cap = p.get("success_fee_cap")
    if cap is not None:
        fee = min(fee, float(cap))
    return fee


def scenario_result(p, s):
    months = float(p.get("retainer_months", 0))
    retainer = float(p.get("monthly_retainer", 0)) * min(
        float(s["engagement_months"]) + float(p.get("notice_months", 0)), months) if months else 0.0
    p["_retainer_paid"] = retainer
    fee = success_fee(p, qualifying(p, s))
    tail_fee = fee - success_fee(p, qualifying(p, s, in_engagement_only=True))
    raised = s["raised_introduced"] + s["raised_other"]
    return {"scenario": s["name"], "probability": s["probability"], "retainer_paid": retainer,
            "success_fee": fee, "tail_fee": tail_fee, "total": retainer + fee,
            "effective_pct": (retainer + fee) / raised if raised else None}


def proposal_warnings(p):
    w = []
    name = p["name"]
    if p.get("tail_months", 0) > 0 and (p.get("tail_scope", "introduced") == "all" or p.get("applies_to", "introduced") == "all"):
        w.append(f"{name}: paid on capital not introduced by the adviser after the engagement ends (tail with scope or applies_to 'all')")
    if p.get("retainer_months", 0) > 0 and p.get("minimum_success_fee", 0) > 0 and not p.get("retainer_credited_against_success", False):
        w.append(f"{name}: retainer is not credited against the success fee while a minimum success fee also applies (double payment)")
    if p.get("success_fee_cap") is None and (p.get("success_fee_pct", 0) > 0 or p.get("success_tiers")):
        w.append(f"{name}: percentage success fee with no cap")
    if p.get("tail_months", 0) > 12:
        w.append(f"{name}: tail of {p['tail_months']} months is longer than 12")
    if p.get("retainer_months", 0) > 0 and p.get("notice_months", 0) == 0:
        w.append(f"{name}: retainer term with no notice rule")
    return w


def report(spec):
    cur = spec.get("currency", "USD")
    verb = "received" if spec.get("side", "company") == "adviser" else "paid"
    res, warnings = {"proposals": [], "warnings": []}, []
    L = ["# Adviser fee comparison", "",
         f"Deterministic output of fee_deal_compare.py. Fees are {verb} by the "
         + ("adviser" if verb == "received" else "company") + ". Not legal or investment advice.", ""]
    for p in spec["proposals"]:
        rows = [scenario_result(p, s) for s in spec["scenarios"]]
        expected = sum(r["probability"] * r["total"] for r in rows)
        no_close = float(p.get("monthly_retainer", 0)) * float(p.get("retainer_months", 0))
        max_tail = max(r["tail_fee"] for r in rows)
        warnings += proposal_warnings(p)
        res["proposals"].append({"name": p["name"], "scenarios": rows, "expected_total": expected,
                                 "no_close_retainer": no_close, "max_tail_fee": max_tail})
        L += [f"## {p['name']}", "",
              "| Scenario | Retainer | Success fee | Of which tail | Total | Effective % of capital raised |",
              "|---|---|---|---|---|---|"]
        for r in rows:
            eff = f"{r['effective_pct']:.2%}" if r["effective_pct"] is not None else "n/a"
            L.append(f"| {r['scenario']} | {cur} {r['retainer_paid']:,.0f} | {cur} {r['success_fee']:,.0f} | "
                     f"{cur} {r['tail_fee']:,.0f} | {cur} {r['total']:,.0f} | {eff} |")
        L += ["", f"- Expected total (probability weighted): {cur} {expected:,.0f}",
              f"- With no close (retainer only): {cur} {no_close:,.0f}",
              f"- Maximum tail exposure: {cur} {max_tail:,.0f}", ""]
    L += ["## Checks", ""]
    L += [f"- WARNING: {w}" for w in warnings] or ["- No warnings."]
    L += ["", "Regulatory check: being paid per introduced investor can be a regulated activity in the UAE and elsewhere; "
          "see gulf-regulatory-routes (finder and introducer rules; definitions verified against primary sources, "
          "application to a given deal to be verified with the regulator or counsel). This script does arithmetic only."]
    res["warnings"] = warnings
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
        print(f"error: fee_deal_compare.py: {exc}", file=sys.stderr)
        return 2
    except FileNotFoundError:
        print(f"error: fee_deal_compare.py: file not found: {a.model}", file=sys.stderr)
        return 2
    except IsADirectoryError:
        print(f"error: fee_deal_compare.py: {a.model} is a directory", file=sys.stderr)
        return 2
    except PermissionError:
        print(f"error: fee_deal_compare.py: permission denied: {a.model}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"error: fee_deal_compare.py: cannot read {a.model}: {exc.strerror or exc}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"error: fee_deal_compare.py: invalid JSON in {a.model} at line {exc.lineno}, column {exc.colno}: {exc.msg}",
              file=sys.stderr)
        return 2
    md, res = report(spec)
    print(json.dumps(res, indent=2) if a.json else md)
    return 1 if res["warnings"] else 0


if __name__ == "__main__":
    sys.exit(main())
