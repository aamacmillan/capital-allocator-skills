#!/usr/bin/env python3
"""Sanity checks for a startup operating model. Deterministic, stdlib only.

Reads one JSON file, prints markdown (or --json).
Part of capital-allocator-skills (Apache-2.0). Not financial advice.

Input:
  currency
  months: [{month, actual, revenue, cogs, opex, financing, cash_end,
            customers, new_customers, sales_marketing}]
      revenue is monthly recurring revenue for subscription models
      opex excludes cogs; financing is equity or debt cash in that month
  thresholds (optional): {max_mom_growth: 0.15, max_gm_jump: 0.10,
            cash_tolerance: 0.01, min_runway_months: 18,
            max_forecast_vs_actual_growth: 1.5}
Checks:
  cash bridge   cash_end[t] = cash_end[t-1] + revenue - cogs - opex + financing
                (operating cash proxy; working capital and capex excluded)
  gross margin  (revenue - cogs) / revenue, and month-on-month jumps
  net burn      cogs + opex - revenue (positive means burning)
  runway        last cash / average net burn of the last 3 months
  burn multiple net burn / net new ARR over the last 3 months (ARR = 12 x MRR)
  CAC payback   (sales_marketing / new_customers) / (ARPA x gross margin), months
  growth        compounded monthly growth (CMGR) of actuals vs forecast
Exit codes: 0 = no flags; 1 = report contains flags; 2 = input error (message on stderr).
"""
import argparse
import json
import sys

DEFAULT_T = {"max_mom_growth": 0.15, "max_gm_jump": 0.10, "cash_tolerance": 0.01,
             "min_runway_months": 18, "max_forecast_vs_actual_growth": 1.5}


class InputError(Exception):
    pass


def _is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def validate(spec):
    if not isinstance(spec, dict):
        raise InputError("model must be a JSON object")
    months = spec.get("months")
    if months is None:
        raise InputError("missing key months")
    if not isinstance(months, list) or not months:
        raise InputError("months must be a non-empty list")
    for i, m in enumerate(months):
        if not isinstance(m, dict):
            raise InputError(f"months[{i}] must be an object")
        for k in ("revenue", "cogs", "opex"):
            if k not in m:
                raise InputError(f"missing key months[{i}].{k}")
            if not _is_number(m[k]):
                raise InputError(f"months[{i}].{k} must be a number")
    t = spec.get("thresholds")
    if t is not None:
        if not isinstance(t, dict):
            raise InputError("thresholds must be an object")
        for k, v in t.items():
            if not _is_number(v):
                raise InputError(f"thresholds.{k} must be a number")


def cmgr(series):
    s = [x for x in series if x is not None]
    if len(s) < 2 or s[0] <= 0:
        return None
    return (s[-1] / s[0]) ** (1 / (len(s) - 1)) - 1


def check(spec):
    t = {**DEFAULT_T, **spec.get("thresholds", {})}
    ms = spec["months"]
    flags, rows = [], []
    prev = None
    for m in ms:
        rev, cogs, opex = float(m.get("revenue", 0)), float(m.get("cogs", 0)), float(m.get("opex", 0))
        gm = (rev - cogs) / rev if rev else None
        burn = cogs + opex - rev
        row = {"month": m["month"], "actual": bool(m.get("actual", False)), "revenue": rev, "gross_margin": gm, "net_burn": burn,
               "cash_end": float(m["cash_end"]) if m.get("cash_end") is not None else None}
        if prev is not None:
            if prev["revenue"] and rev / prev["revenue"] - 1 > t["max_mom_growth"]:
                flags.append(f"{m['month']}: revenue growth {rev / prev['revenue'] - 1:.0%} month on month exceeds {t['max_mom_growth']:.0%}")
            if gm is not None and prev["gross_margin"] is not None and abs(gm - prev["gross_margin"]) > t["max_gm_jump"]:
                flags.append(f"{m['month']}: gross margin moves {gm - prev['gross_margin']:+.0%} in one month")
            if row["cash_end"] is not None and prev["cash_end"] is not None:
                implied = prev["cash_end"] - burn + float(m.get("financing", 0))
                tol = max(1.0, t["cash_tolerance"] * max(abs(implied), 1.0))
                if abs(implied - row["cash_end"]) > tol:
                    flags.append(f"{m['month']}: cash does not bridge (model {row['cash_end']:,.0f} vs implied {implied:,.0f})")
        rows.append(row)
        prev = row
    out = {"rows": rows, "flags": flags}
    last3 = rows[-3:]
    avg_burn = sum(r["net_burn"] for r in last3) / len(last3)
    out["avg_net_burn_last3"] = avg_burn
    last_cash = rows[-1]["cash_end"]
    out["runway_months"] = (last_cash / avg_burn) if (avg_burn > 0 and last_cash is not None) else None
    if out["runway_months"] is not None and out["runway_months"] < t["min_runway_months"]:
        flags.append(f"runway {out['runway_months']:.1f} months is below {t['min_runway_months']} at the last three months' burn")
    if len(rows) >= 4:
        nn_arr = 12 * (rows[-1]["revenue"] - rows[-4]["revenue"])
        burn3 = sum(r["net_burn"] for r in last3)
        out["burn_multiple"] = burn3 / nn_arr if nn_arr > 0 else None
        if nn_arr <= 0:
            flags.append("no net new ARR over the last three months; burn multiple undefined")
    last = ms[-1]
    if last.get("new_customers") and last.get("customers") and last.get("sales_marketing") is not None:
        cac = float(last["sales_marketing"]) / float(last["new_customers"])
        arpa = rows[-1]["revenue"] / float(last["customers"])
        gm = rows[-1]["gross_margin"] or 0
        out["cac"] = cac
        out["cac_payback_months"] = cac / (arpa * gm) if arpa * gm > 0 else None
    act = [r["revenue"] for r in rows if r["actual"]]
    fc = [r["revenue"] for r in rows if not r["actual"]]
    ga, gf = cmgr(act), cmgr(([act[-1]] if act else []) + fc)
    out["cmgr_actual"], out["cmgr_forecast"] = ga, gf
    if ga is not None and gf is not None and ga > 0 and gf > t["max_forecast_vs_actual_growth"] * ga:
        flags.append(f"forecast CMGR {gf:.1%} is more than {t['max_forecast_vs_actual_growth']}x the actual CMGR {ga:.1%}")
    return out


def report(spec):
    o = check(spec)
    cur = spec.get("currency", "USD")
    f = lambda x, p=True: "n/a" if x is None else (f"{x:.1%}" if p else f"{x:,.1f}")
    L = ["# Financial model sanity check", "", "Deterministic output of model_check.py. Not financial advice. Operating cash proxy only.", "",
         "| Month | A/F | Revenue | Gross margin | Net burn | Cash end |", "|---|---|---|---|---|---|"]
    for r in o["rows"]:
        L.append(f"| {r['month']} | {'A' if r['actual'] else 'F'} | {cur} {r['revenue']:,.0f} | {f(r['gross_margin'])} | {cur} {r['net_burn']:,.0f} | "
                 + (f"{cur} {r['cash_end']:,.0f}" if r["cash_end"] is not None else "") + " |")
    L += ["", f"- Runway at last three months' average burn: {f(o['runway_months'], False)} months",
          f"- Burn multiple (last three months): {f(o.get('burn_multiple'), False)}",
          f"- CAC: {cur} {o['cac']:,.0f}; payback {f(o.get('cac_payback_months'), False)} months" if o.get("cac") else "- CAC: not enough inputs",
          f"- CMGR actual {f(o['cmgr_actual'])}, forecast {f(o['cmgr_forecast'])}", "", "## Flags", ""]
    L += [f"- {x}" for x in o["flags"]] or ["- None."]
    o["warnings"] = o["flags"]
    return "\n".join(L) + "\n", o


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("model")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        with open(a.model) as fh:
            spec = json.load(fh)
    except FileNotFoundError:
        print(f"error: model_check.py: file not found: {a.model}", file=sys.stderr)
        return 2
    except IsADirectoryError:
        print(f"error: model_check.py: {a.model} is a directory", file=sys.stderr)
        return 2
    except PermissionError:
        print(f"error: model_check.py: permission denied: {a.model}", file=sys.stderr)
        return 2
    except OSError as e:
        print(f"error: model_check.py: cannot read {a.model}: {e.strerror or e}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as e:
        print(f"error: model_check.py: invalid JSON in {a.model} at line {e.lineno}, column {e.colno}: {e.msg}", file=sys.stderr)
        return 2
    try:
        validate(spec)
    except InputError as e:
        print(f"error: model_check.py: {e}", file=sys.stderr)
        return 2
    md, res = report(spec)
    print(json.dumps(res, indent=2) if a.json else md)
    return 1 if res["flags"] else 0


if __name__ == "__main__":
    sys.exit(main())
