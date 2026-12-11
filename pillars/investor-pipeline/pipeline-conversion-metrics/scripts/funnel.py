#!/usr/bin/env python3
"""Fundraising funnel metrics from a CRM export. Deterministic, stdlib only.

Usage: python3 funnel.py pipeline.csv [--config config.json] [--json]
Part of capital-allocator-skills (Apache-2.0). Not investment advice.
Reads local files only. It never contacts anyone.

CSV columns (header row required):
  investor, stage, furthest_stage, last_touch (YYYY-MM-DD),
  expected_check, owner (optional)
  stage           current stage; "passed" for a lost investor
  furthest_stage  furthest stage reached; may be blank for active rows
Config JSON (all optional):
  stages          ordered list of stage names (default below)
  probability     {stage: probability that an investor at this stage commits}
  cadence_days    {stage: max days between touches before a row is stale}
  target_raise    round size, for coverage
  as_of           YYYY-MM-DD (default: latest last_touch in the file)
Metrics:
  reached(k)      investors whose furthest stage index >= k
  conversion k    reached(k) / reached(k-1)
  weighted        sum(probability[stage] x expected_check) over active rows
  coverage        weighted pipeline / target raise
"""
import argparse
import csv
import errno
import datetime as dt
import json
import sys

DEFAULT_STAGES = ["identified", "qualified", "intro_requested", "first_meeting",
                  "partner_meeting", "diligence", "term_sheet", "committed", "closed"]
DEFAULT_PROB = {"identified": 0.01, "qualified": 0.02, "intro_requested": 0.04, "first_meeting": 0.08,
                "partner_meeting": 0.20, "diligence": 0.35, "term_sheet": 0.70, "committed": 0.90, "closed": 1.0}
DEFAULT_CADENCE = {"identified": 30, "qualified": 21, "intro_requested": 7, "first_meeting": 7,
                   "partner_meeting": 5, "diligence": 3, "term_sheet": 2, "committed": 3, "closed": 90}


def parse_date(s):
    return dt.date.fromisoformat(s.strip())


def file_error(e, path):
    if e.errno == errno.ENOENT:
        return f"file not found: {path}"
    if e.errno == errno.EISDIR:
        return f"{path} is a directory"
    if e.errno in (errno.EACCES, errno.EPERM):
        return f"permission denied: {path}"
    return f"cannot read {path}: {e.strerror or e}"


def analyse(rows, cfg=None):
    cfg = cfg or {}
    stages = cfg.get("stages", DEFAULT_STAGES)
    prob = {**DEFAULT_PROB, **cfg.get("probability", {})} if "stages" not in cfg else cfg.get("probability", {})
    cad = {**DEFAULT_CADENCE, **cfg.get("cadence_days", {})} if "stages" not in cfg else cfg.get("cadence_days", {})
    idx = {s: i for i, s in enumerate(stages)}
    errors, recs = [], []
    for n, r in enumerate(rows, start=2):
        st = (r.get("stage") or "").strip()
        fs = (r.get("furthest_stage") or "").strip() or st
        if st != "passed" and st not in idx:
            errors.append(f"row {n}: unknown stage '{st}'")
            continue
        if fs not in idx:
            errors.append(f"row {n}: unknown or missing furthest_stage '{fs}'")
            continue
        if st != "passed" and idx[fs] < idx[st]:
            errors.append(f"row {n}: furthest_stage is before current stage")
            continue
        try:
            last = parse_date(r["last_touch"]) if (r.get("last_touch") or "").strip() else None
        except ValueError:
            errors.append(f"row {n}: bad date '{r.get('last_touch')}'")
            continue
        chk = float((r.get("expected_check") or "0").replace(",", "") or 0)
        recs.append({"investor": r.get("investor", "").strip(), "stage": st, "furthest": idx[fs], "last": last,
                     "check": chk, "owner": (r.get("owner") or "").strip()})
    as_of = parse_date(cfg["as_of"]) if cfg.get("as_of") else max((x["last"] for x in recs if x["last"]), default=dt.date.today())
    reached = [sum(1 for x in recs if x["furthest"] >= k) for k in range(len(stages))]
    conv = [None] + [reached[k] / reached[k - 1] if reached[k - 1] else None for k in range(1, len(stages))]
    current = {s: sum(1 for x in recs if x["stage"] == s) for s in stages + ["passed"]}
    active = [x for x in recs if x["stage"] != "passed"]
    weighted = sum(prob.get(x["stage"], 0) * x["check"] for x in active)
    committed = sum(x["check"] for x in active if x["stage"] in ("committed", "closed"))
    stale = []
    for x in active:
        limit = cad.get(x["stage"])
        if limit is None:
            continue
        days = (as_of - x["last"]).days if x["last"] else None
        if days is None or days > limit:
            stale.append({"investor": x["investor"], "stage": x["stage"], "days_since_touch": days, "limit": limit, "owner": x["owner"]})
    stale.sort(key=lambda s: (-(idx[s["stage"]]), -(s["days_since_touch"] or 10 ** 6)))
    target = cfg.get("target_raise")
    return {"as_of": as_of.isoformat(), "stages": stages, "reached": reached, "conversion": conv, "current": current,
            "active": len(active), "passed": current["passed"], "weighted_pipeline": weighted, "committed": committed,
            "coverage": weighted / float(target) if target else None, "target_raise": target,
            "stale": stale, "errors": errors}


def report(rows, cfg=None):
    a = analyse(rows, cfg)
    L = ["# Fundraising funnel", "", f"As of {a['as_of']}. Deterministic output of funnel.py. Drafts and metrics only; nothing is sent.", "",
         "| Stage | Now at stage | Ever reached | Conversion from previous |", "|---|---|---|---|"]
    for i, s in enumerate(a["stages"]):
        c = a["conversion"][i]
        L.append(f"| {s} | {a['current'][s]} | {a['reached'][i]} | {'' if c is None else f'{c:.0%}'} |")
    L += [f"| passed | {a['passed']} | | |", "",
          f"- Active investors: {a['active']}",
          f"- Weighted pipeline: {a['weighted_pipeline']:,.0f}",
          f"- Committed or closed: {a['committed']:,.0f}"]
    if a["coverage"] is not None:
        L.append(f"- Coverage of target {float(a['target_raise']):,.0f}: {a['coverage']:.2f}x weighted")
    L += ["", "## Stale follow-ups (latest stage first)", ""]
    if a["stale"]:
        L += ["| Investor | Stage | Days since touch | Cadence limit | Owner |", "|---|---|---|---|---|"]
        L += [f"| {s['investor']} | {s['stage']} | {s['days_since_touch'] if s['days_since_touch'] is not None else 'never'} | {s['limit']} | {s['owner']} |" for s in a["stale"]]
    else:
        L.append("None.")
    L += ["", "## Checks", ""] + ([f"- ERROR: {e}" for e in a["errors"]] or ["- Every row parsed."])
    a["warnings"] = a["errors"]
    return "\n".join(L) + "\n", a


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("csv")
    ap.add_argument("--config")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        with open(a.csv, newline="") as f:
            rows = list(csv.DictReader(f))
    except OSError as e:
        print(f"error: funnel.py: {file_error(e, a.csv)}", file=sys.stderr)
        return 2
    cfg = {}
    if a.config:
        try:
            with open(a.config) as f:
                cfg = json.load(f)
        except OSError as e:
            print(f"error: funnel.py: {file_error(e, a.config)}", file=sys.stderr)
            return 2
        except json.JSONDecodeError as e:
            print(f"error: funnel.py: invalid JSON in {a.config} at line {e.lineno}, column {e.colno}: {e.msg}", file=sys.stderr)
            return 2
    md, res = report(rows, cfg)
    print(json.dumps(res, indent=2) if a.json else md)
    return 1 if res["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
