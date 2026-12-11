#!/usr/bin/env python3
"""Manager performance statistics from periodic returns, plus fee drag.

Deterministic, stdlib only. Reads one JSON file, prints markdown (or --json).
Part of capital-allocator-skills (Apache-2.0). Not investment advice.
Past performance does not predict future results; these numbers describe a
track record, they do not rank skill on their own.

Input:
  periods_per_year   12 for monthly (default), 4 for quarterly
  manager            list of periodic returns (decimals), net or gross as labelled
  benchmark          list of the same length
  risk_free          annual risk-free rate (default 0)
  fees: {gross_annual_return, management_fee, performance_fee, hurdle}
        simple one-year fee drag: perf fee charged on return above hurdle
        after the management fee; no high-water mark, no catch-up
Outputs: annualised return (geometric), volatility, Sharpe, Sortino, max
drawdown, beta, annualised alpha (Jensen, arithmetic), tracking error,
information ratio, up and down capture, hit rate vs benchmark.

Exit codes: 1 when the report has warnings, 0 otherwise; 2 = input error
(message on stderr).
"""
import argparse
import json
import math
import sys


def ann_return(r, ppy):
    g = 1.0
    for x in r:
        g *= 1 + x
    return g ** (ppy / len(r)) - 1


def mean(x):
    return sum(x) / len(x)


def stdev(x):
    m = mean(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))


def max_drawdown(r):
    peak, level, mdd = 1.0, 1.0, 0.0
    for x in r:
        level *= 1 + x
        peak = max(peak, level)
        mdd = min(mdd, level / peak - 1)
    return mdd


def capture(m, b, up=True):
    pairs = [(x, y) for x, y in zip(m, b) if (y > 0 if up else y < 0)]
    if not pairs:
        return None
    gm = math.prod(1 + x for x, _ in pairs) ** (1 / len(pairs)) - 1
    gb = math.prod(1 + y for _, y in pairs) ** (1 / len(pairs)) - 1
    return gm / gb if gb else None


def stats(m, b, ppy=12, rf=0.0):
    if len(m) != len(b) or len(m) < 3:
        raise ValueError("manager and benchmark need equal length, at least 3 periods")
    rfp = (1 + rf) ** (1 / ppy) - 1
    ex = [x - rfp for x in m]
    vol = stdev(m) * math.sqrt(ppy)
    downside = [min(0.0, x) for x in ex]
    dd = math.sqrt(sum(v * v for v in downside) / len(downside)) * math.sqrt(ppy)
    mb, mm = mean(b), mean(m)
    cov = sum((x - mm) * (y - mb) for x, y in zip(m, b)) / (len(m) - 1)
    varb = stdev(b) ** 2
    beta = cov / varb if varb else None
    alpha = ((mm - rfp) - beta * (mb - rfp)) * ppy if beta is not None else None
    active = [x - y for x, y in zip(m, b)]
    te = stdev(active) * math.sqrt(ppy)
    ann_m, ann_b = ann_return(m, ppy), ann_return(b, ppy)
    return {
        "periods": len(m), "ann_return": ann_m, "bench_ann_return": ann_b, "ann_vol": vol,
        "sharpe": (mean(ex) * ppy) / vol if vol else None,
        "sortino": (mean(ex) * ppy) / dd if dd else None,
        "max_drawdown": max_drawdown(m), "bench_max_drawdown": max_drawdown(b),
        "beta": beta, "alpha_ann": alpha, "tracking_error": te,
        "information_ratio": (mean(active) * ppy) / te if te else None,
        "up_capture": capture(m, b, True), "down_capture": capture(m, b, False),
        "hit_rate": sum(1 for a in active if a > 0) / len(active),
    }


def fee_drag(gross, mgmt, perf, hurdle=0.0):
    after_mgmt = gross - mgmt
    perf_fee = perf * max(0.0, after_mgmt - hurdle)
    net = after_mgmt - perf_fee
    return {"gross": gross, "management_fee": mgmt, "performance_fee": perf_fee, "net": net, "drag": gross - net,
            "share_of_gross_to_manager": (gross - net) / gross if gross > 0 else None}


class InputError(Exception):
    "Bad input: the message says what is wrong and where."


def require(obj, key, where=""):
    if not isinstance(obj, dict) or key not in obj:
        raise InputError(f"missing key {where}{key}")
    return obj[key]


def num(v, where, positive=False):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise InputError(f"{where} must be a number, got {type(v).__name__}")
    if positive and v <= 0:
        raise InputError(f"{where} must be positive, got {v}")
    return v


def returns_list(v, where):
    if not isinstance(v, list):
        raise InputError(f"{where} must be a list of returns, got {type(v).__name__}")
    return [num(x, f"{where}[{i}]") for i, x in enumerate(v)]


def validate(spec):
    "Validate the whole spec up front so report() can assume clean input."
    if not isinstance(spec, dict):
        raise InputError(f"input must be a JSON object, got {type(spec).__name__}")
    if "manager" not in spec and "fees" not in spec:
        raise InputError("missing key manager (or fees); nothing to analyse")
    ppy = spec.get("periods_per_year", 12)
    if isinstance(ppy, bool) or not isinstance(ppy, int) or ppy <= 0:
        raise InputError(f"periods_per_year must be a positive integer, got {ppy!r}")
    if "risk_free" in spec:
        num(spec["risk_free"], "risk_free")
    if "manager" in spec:
        m = returns_list(spec["manager"], "manager")
        b = returns_list(require(spec, "benchmark"), "benchmark")
        if len(m) != len(b):
            raise InputError(f"manager and benchmark must have the same length, got {len(m)} and {len(b)}")
        if len(m) < 3:
            raise InputError(f"manager needs at least 3 periods, got {len(m)}")
    if "fees" in spec:
        f = spec["fees"]
        if not isinstance(f, dict):
            raise InputError(f"fees must be an object, got {type(f).__name__}")
        for k in ("gross_annual_return", "management_fee", "performance_fee"):
            num(require(f, k, "fees."), f"fees.{k}")
        if "hurdle" in f:
            num(f["hurdle"], "fees.hurdle")


def fmt(x, pct=True):
    if x is None:
        return "n/a"
    return f"{x:.2%}" if pct else f"{x:.2f}"


def report(spec):
    ppy = int(spec.get("periods_per_year", 12))
    res = {"warnings": []}
    L = ["# Manager statistics", "", "Deterministic output of manager_stats.py. Not investment advice. Describes the record, does not predict it.", ""]
    if spec.get("manager"):
        s = stats([float(x) for x in spec["manager"]], [float(x) for x in spec["benchmark"]], ppy, float(spec.get("risk_free", 0)))
        res["stats"] = s
        if s["periods"] < 36 and ppy == 12:
            res["warnings"].append(f"only {s['periods']} monthly periods; statistics are noisy below 36")
        rows = [("Annualised return", fmt(s["ann_return"]), fmt(s["bench_ann_return"])),
                ("Annualised volatility", fmt(s["ann_vol"]), ""),
                ("Sharpe", fmt(s["sharpe"], False), ""), ("Sortino", fmt(s["sortino"], False), ""),
                ("Max drawdown", fmt(s["max_drawdown"]), fmt(s["bench_max_drawdown"])),
                ("Beta", fmt(s["beta"], False), ""), ("Alpha (annualised)", fmt(s["alpha_ann"]), ""),
                ("Tracking error", fmt(s["tracking_error"]), ""), ("Information ratio", fmt(s["information_ratio"], False), ""),
                ("Up capture", fmt(s["up_capture"], False), ""), ("Down capture", fmt(s["down_capture"], False), ""),
                ("Hit rate vs benchmark", fmt(s["hit_rate"]), "")]
        L += [f"Periods: {s['periods']} ({ppy} per year)", "", "| Measure | Manager | Benchmark |", "|---|---|---|"]
        L += [f"| {a} | {b} | {c} |" for a, b, c in rows]
    if spec.get("fees"):
        f = spec["fees"]
        d = fee_drag(float(f["gross_annual_return"]), float(f["management_fee"]), float(f["performance_fee"]), float(f.get("hurdle", 0)))
        res["fees"] = d
        L += ["", "## Fee drag (one year, simplified)", "",
              f"- Gross {d['gross']:.2%}, management fee {d['management_fee']:.2%}, performance fee {d['performance_fee']:.2%}, net {d['net']:.2%}",
              f"- Share of gross return paid to the manager: {fmt(d['share_of_gross_to_manager'])}"]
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
        validate(spec)
    except InputError as e:
        print(f"error: manager_stats.py: {e}", file=sys.stderr)
        return 2
    except FileNotFoundError:
        print(f"error: manager_stats.py: file not found: {a.model}", file=sys.stderr)
        return 2
    except IsADirectoryError:
        print(f"error: manager_stats.py: {a.model} is a directory", file=sys.stderr)
        return 2
    except PermissionError:
        print(f"error: manager_stats.py: permission denied: {a.model}", file=sys.stderr)
        return 2
    except OSError as e:
        print(f"error: manager_stats.py: cannot read {a.model}: {e.strerror or e}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as e:
        print(f"error: manager_stats.py: invalid JSON in {a.model} at line {e.lineno}, column {e.colno}: {e.msg}", file=sys.stderr)
        return 2
    md, res = report(spec)
    print(json.dumps(res, indent=2) if a.json else md)
    return 1 if res["warnings"] else 0


if __name__ == "__main__":
    sys.exit(main())
