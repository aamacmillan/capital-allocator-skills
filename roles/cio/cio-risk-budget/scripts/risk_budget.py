#!/usr/bin/env python3
"""Ex-ante risk decomposition, risk-budget check, risk parity and stress losses.

Deterministic, stdlib only. Reads one JSON file, prints markdown (or --json).
Part of capital-allocator-skills (Apache-2.0). Not investment advice.

Usage:
  python3 risk_budget.py MODEL [--json]
  Exit codes: 0 = no warnings; 1 = report with warnings; 2 = input error (message on stderr)

Input:
  assets: [{name, weight, vol}]        weights as decimals, vol annualised
  correlation: [[...]]                 symmetric, ones on the diagonal
  budget: {name: share_of_total_risk}  optional, shares sum to 1
  tolerance: 0.05                      allowed absolute gap vs budget share
  benchmark: {name: weight}            optional, for tracking error
  stress: [{name, shocks: {asset: return}}]  optional scenario losses
  risk_parity: true                    optional, solve budget-matched weights

Maths:
  Sigma = D C D;  sigma_p = sqrt(w' Sigma w)
  marginal contribution MCR_i = (Sigma w)_i / sigma_p
  risk contribution RC_i = w_i * MCR_i, and sum(RC) = sigma_p (Euler)
  tracking error = sqrt(a' Sigma a) with a = w - b
  risk budgeting weights solve RC_i / sigma_p = b_i by cyclical coordinate
  descent on y (Griveau-Billion, Richard and Roncalli, 2013), then w = y / sum(y).
Limits: a normal, linear, single-period view. Correlations rise in stress,
so read the stress table alongside the volatility numbers.
"""
import argparse
import json
import math
import sys


class InputError(Exception):
    "Bad input: the message says what is wrong and where (key path)."


def is_number(x):
    "True for a finite JSON number; bool does not count."
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def key_path(where, key):
    return f"{where}.{key}" if where else key


def require(obj, key, where):
    "Return obj[key], or raise InputError naming the full key path."
    if not isinstance(obj, dict):
        raise InputError(f"{where or 'top level'} must be an object, got {type(obj).__name__}")
    if key not in obj:
        raise InputError(f"missing key {key_path(where, key)}")
    return obj[key]


def require_number(obj, key, where, positive=False):
    v = require(obj, key, where)
    if not is_number(v):
        raise InputError(f"{key_path(where, key)} must be a number, got {type(v).__name__}")
    if positive and v <= 0:
        raise InputError(f"{key_path(where, key)} must be positive, got {v}")
    return v


def validate(spec):
    "Check the parsed model up front; raise InputError naming the first problem."
    if not isinstance(spec, dict):
        raise InputError(f"top level must be a JSON object, got {type(spec).__name__}")
    assets = require(spec, "assets", "")
    if not isinstance(assets, list) or not assets:
        raise InputError("assets must be a non-empty list")
    names = []
    for i, a in enumerate(assets):
        where = f"assets[{i}]"
        name = require(a, "name", where)
        if not isinstance(name, str) or not name:
            raise InputError(f"{where}.name must be a non-empty string")
        names.append(name)
        require_number(a, "weight", where)
        require_number(a, "vol", where, positive=True)
    if len(set(names)) != len(names):
        raise InputError("asset names must be unique")
    n = len(assets)
    corr = require(spec, "correlation", "")
    if not isinstance(corr, list) or len(corr) != n:
        raise InputError(f"correlation must be a list of {n} rows, one per asset")
    for i, row in enumerate(corr):
        if not isinstance(row, list) or len(row) != n:
            raise InputError(f"correlation[{i}] must be a list of {n} numbers")
        for j, x in enumerate(row):
            if not is_number(x):
                raise InputError(f"correlation[{i}][{j}] must be a number")
            if not -1 <= x <= 1:
                raise InputError(f"correlation[{i}][{j}] must be in [-1, 1]")
    for i in range(n):
        if abs(corr[i][i] - 1) > 1e-9:
            raise InputError(f"correlation[{i}][{i}] must be 1")
        for j in range(n):
            if abs(corr[i][j] - corr[j][i]) > 1e-9:
                raise InputError(f"correlation[{i}][{j}] must equal correlation[{j}][{i}]")
    if "tolerance" in spec:
        if not is_number(spec["tolerance"]):
            raise InputError("tolerance must be a number")
        if spec["tolerance"] < 0:
            raise InputError("tolerance must not be negative")
    budget = spec.get("budget")
    if budget is not None:
        if not isinstance(budget, dict):
            raise InputError("budget must be an object")
        for k, v in budget.items():
            if not is_number(v):
                raise InputError(f"budget.{k} must be a number")
        if budget and abs(sum(budget.values()) - 1) > 1e-6:
            raise InputError("budget shares must sum to 1")
    bench = spec.get("benchmark")
    if bench is not None:
        if not isinstance(bench, dict):
            raise InputError("benchmark must be an object")
        for k, v in bench.items():
            if not is_number(v):
                raise InputError(f"benchmark.{k} must be a number")
    stress = spec.get("stress")
    if stress is not None:
        if not isinstance(stress, list):
            raise InputError("stress must be a list")
        for i, s in enumerate(stress):
            where = f"stress[{i}]"
            name = require(s, "name", where)
            if not isinstance(name, str) or not name:
                raise InputError(f"{where}.name must be a non-empty string")
            shocks = require(s, "shocks", where)
            if not isinstance(shocks, dict):
                raise InputError(f"{where}.shocks must be an object")
            for k, v in shocks.items():
                if not is_number(v):
                    raise InputError(f"{where}.shocks.{k} must be a number")
    if "risk_parity" in spec and not isinstance(spec["risk_parity"], bool):
        raise InputError("risk_parity must be true or false")


def cov_matrix(vols, corr):
    n = len(vols)
    if len(corr) != n or any(len(r) != n for r in corr):
        raise ValueError("correlation matrix must be n x n")
    for i in range(n):
        if abs(corr[i][i] - 1) > 1e-9:
            raise ValueError("correlation diagonal must be 1")
        for j in range(n):
            if abs(corr[i][j] - corr[j][i]) > 1e-9:
                raise ValueError("correlation matrix must be symmetric")
            if not -1 <= corr[i][j] <= 1:
                raise ValueError("correlations must be in [-1, 1]")
    return [[vols[i] * vols[j] * corr[i][j] for j in range(n)] for i in range(n)]


def matvec(m, v):
    return [sum(m[i][j] * v[j] for j in range(len(v))) for i in range(len(m))]


def decompose(weights, cov):
    sw = matvec(cov, weights)
    var = sum(w * x for w, x in zip(weights, sw))
    vol = math.sqrt(max(var, 0.0))
    mcr = [x / vol if vol else 0.0 for x in sw]
    rc = [w * m for w, m in zip(weights, mcr)]
    pct = [r / vol if vol else 0.0 for r in rc]
    return {"vol": vol, "mcr": mcr, "rc": rc, "pct": pct}


def tracking_error(weights, bench, cov):
    a = [w - b for w, b in zip(weights, bench)]
    return math.sqrt(max(sum(x * y for x, y in zip(a, matvec(cov, a))), 0.0))


def risk_budget_weights(cov, budgets, tol=1e-12, max_iter=10000):
    n = len(cov)
    if abs(sum(budgets) - 1) > 1e-9 or any(b <= 0 for b in budgets):
        raise InputError("budgets must be positive and sum to 1")
    y = [1.0 / math.sqrt(cov[i][i]) for i in range(n)]
    for _ in range(max_iter):
        prev = y[:]
        for i in range(n):
            c = sum(cov[i][j] * y[j] for j in range(n) if j != i)
            a = cov[i][i]
            y[i] = (-c + math.sqrt(c * c + 4 * a * budgets[i])) / (2 * a)
        if max(abs(p - q) for p, q in zip(prev, y)) < tol:
            break
    s = sum(y)
    return [v / s for v in y]


def report(spec):
    assets = spec["assets"]
    names = [a["name"] for a in assets]
    w = [float(a["weight"]) for a in assets]
    vols = [float(a["vol"]) for a in assets]
    cov = cov_matrix(vols, spec["correlation"])
    warn = []
    if abs(sum(w) - 1) > 1e-6:
        warn.append(f"weights sum to {sum(w):.4f}, not 1 (leverage or cash not modelled)")
    d = decompose(w, cov)
    res = {"portfolio_vol": d["vol"], "assets": {}, "warnings": warn}
    L = ["# Risk budget report", "", "Deterministic output of risk_budget.py. Not investment advice.", "",
         f"Portfolio volatility (ex ante, annualised): {d['vol']:.2%}", "",
         "| Asset | Weight | Vol | Marginal contribution | Risk contribution | Share of risk | Budget | Gap |",
         "|---|---|---|---|---|---|---|---|"]
    budget = spec.get("budget") or {}
    tol = float(spec.get("tolerance", 0.05))
    if budget and abs(sum(budget.values()) - 1) > 1e-6:
        raise InputError("budget shares must sum to 1")
    for i, n in enumerate(names):
        b = budget.get(n)
        gap = d["pct"][i] - b if b is not None else None
        flag = " BREACH" if gap is not None and abs(gap) > tol else ""
        res["assets"][n] = {"weight": w[i], "mcr": d["mcr"][i], "rc": d["rc"][i], "share": d["pct"][i],
                            "budget": b, "gap": gap, "breach": bool(flag)}
        L.append(f"| {n} | {w[i]:.1%} | {vols[i]:.1%} | {d['mcr'][i]:.2%} | {d['rc'][i]:.2%} | {d['pct'][i]:.1%} | "
                 + (f"{b:.1%} | {gap:+.1%}{flag} |" if b is not None else "  |  |"))
    L.append(f"| **Total** | {sum(w):.1%} | | | {sum(d['rc']):.2%} | {sum(d['pct']):.1%} | | |")
    if abs(sum(d["rc"]) - d["vol"]) > 1e-9:
        warn.append("risk contributions do not sum to portfolio volatility")
    if spec.get("benchmark"):
        bw = [float(spec["benchmark"].get(n, 0)) for n in names]
        te = tracking_error(w, bw, cov)
        res["tracking_error"] = te
        L += ["", f"Tracking error vs benchmark: {te:.2%}"]
    if spec.get("risk_parity"):
        bud = [float(budget.get(n, 1 / len(names))) for n in names] if budget else [1 / len(names)] * len(names)
        rp = risk_budget_weights(cov, bud)
        dr = decompose(rp, cov)
        res["risk_budget_weights"] = dict(zip(names, rp))
        L += ["", "## Weights that match the risk budget", "", "| Asset | Weight | Share of risk |", "|---|---|---|"]
        L += [f"| {n} | {rp[i]:.2%} | {dr['pct'][i]:.1%} |" for i, n in enumerate(names)]
        L.append(f"\nVolatility at these weights: {dr['vol']:.2%} (unlevered; scale exposure separately).")
    if spec.get("stress"):
        L += ["", "## Stress scenarios (instantaneous, weights held)", "", "| Scenario | Portfolio return |", "|---|---|"]
        res["stress"] = {}
        for s in spec["stress"]:
            r = sum(w[i] * float(s["shocks"].get(n, 0)) for i, n in enumerate(names))
            missing = [n for n in names if n not in s["shocks"]]
            if missing:
                warn.append(f"stress '{s['name']}' has no shock for {', '.join(missing)} (treated as 0)")
            res["stress"][s["name"]] = r
            L.append(f"| {s['name']} | {r:+.1%} |")
    L += ["", "## Checks", ""] + ([f"- WARNING: {x}" for x in warn] or ["- Risk contributions sum to portfolio volatility."])
    return "\n".join(L) + "\n", res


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
    except InputError as e:
        print(f"error: risk_budget.py: {e}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as e:
        print(f"error: risk_budget.py: invalid JSON in {a.model} at line {e.lineno}, column {e.colno}: {e.msg}", file=sys.stderr)
        return 2
    except FileNotFoundError:
        print(f"error: risk_budget.py: file not found: {a.model}", file=sys.stderr)
        return 2
    except IsADirectoryError:
        print(f"error: risk_budget.py: {a.model} is a directory", file=sys.stderr)
        return 2
    except PermissionError:
        print(f"error: risk_budget.py: permission denied: {a.model}", file=sys.stderr)
        return 2
    except OSError as e:
        print(f"error: risk_budget.py: cannot read {a.model}: {e.strerror or e}", file=sys.stderr)
        return 2
    print(json.dumps(res, indent=2) if a.json else md)
    return 1 if res["warnings"] else 0


if __name__ == "__main__":
    sys.exit(main())
