#!/usr/bin/env python3
"""Deterministic multi-round cap table, dilution and exit waterfall model.

Stdlib only. Reads one JSON file, prints a markdown report (or JSON with --json).
No network access, no file writes except the optional --out path.
Part of capital-allocator-skills (Apache-2.0). Not legal, tax or investment advice.

Usage:
  python3 dilution.py model.json            # markdown report to stdout
  python3 dilution.py model.json --json     # machine-readable result
  python3 dilution.py model.json --out r.md # also write the report to a file

Exit codes: 1 if the report has warnings (a check failed) else 0; 2 = input error (message on stderr).

Event types (applied in order):
  issue     : issue common shares to a holder, by "shares" or by "pct_post"
              (holder ends with that % of fully diluted shares after issue).
  pool      : top up the unissued option pool to "target_pct" of fully diluted.
  safe      : record a SAFE ("kind": "post" default, or "pre"), with "amount",
              optional "cap", optional "discount" (0.2 = 20%), optional
              "liq_pref" (preference multiple on the amount converted for this
              instrument; default 1.0). Converts at the next priced round.
  note      : like a SAFE, plus "rate" (simple annual interest) and "years"
              accrued at conversion. Converts at the next priced round.
  priced    : priced equity round: "pre_money", "investors" [{name, amount}],
              optional "pool_target_post" (unissued pool as % of post-money FD),
              "pool_timing" "pre" (default, the pool shuffle) or "post",
              "liq_pref" multiple for new money (default 1.0), "safe_liq_pref"
              multiple for SAFEs/notes converting in the round (default 1.0; an
              instrument's own "liq_pref" wins), "participating" (default false).
Top level: "holders" [{name, shares, class}] with class "common" or "pool"
(unissued options), "currency", "exits" [exit equity values].

Conventions and limits (state them in any report):
  * Post-money SAFE follows the YC post-money SAFE: Company Capitalization
    includes all existing shares, the existing unissued pool and all converting
    SAFEs/notes, and excludes the pool increase made in the priced round.
  * Pre-money SAFE cap price = cap / (existing FD shares + new pool shares).
    Pre-money SAFE wording varies; check the document.
  * SAFE/note holders convert into the round's preferred series (shadow
    preferred) with a liquidation preference of 1.0x the amount converted
    (principal plus accrued interest for notes), whatever the round's
    "liq_pref". Override with "safe_liq_pref" on the priced event for all
    converting instruments, or "liq_pref" on the individual safe/note event
    (instrument level wins). New money keeps the round's "liq_pref".
  * Waterfall: all preferred series pari passu, non-participating series
    convert when converting pays more; participating series take preference
    plus pro rata share (no participation cap). Unissued pool is excluded
    from the waterfall. No dividends, no seniority stacks, no ratchets.
"""
import argparse, json, sys

class InputError(ValueError):
    "Bad model input; the message names the offending key path."

def require(obj, key, where):
    "Return obj[key] or raise InputError naming the key path."
    if not isinstance(obj, dict):
        raise InputError(f"{where}: expected an object, got {type(obj).__name__}")
    if key not in obj:
        raise InputError(f"{where}.{key}: missing required key")
    return obj[key]

def num(v, where, positive=False, nonneg=False):
    "Validate that v is a number (bool excluded) and optionally its sign."
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise InputError(f"{where}: expected a number, got {type(v).__name__}")
    if positive and not v > 0:
        raise InputError(f"{where}: must be greater than zero")
    if nonneg and v < 0:
        raise InputError(f"{where}: must be zero or more")
    return float(v)

def _pct(v, where):
    p = num(v, where)
    if not 0 < p < 1:
        raise InputError(f"{where}: must be between 0 and 1")
    return p

def validate_event(e, w):
    t = require(e, "type", w)
    if t == "issue":
        require(e, "holder", w)
        if "shares" in e:
            num(e["shares"], w + ".shares", positive=True)
        else:
            _pct(require(e, "pct_post", w), w + ".pct_post")
    elif t == "pool":
        _pct(require(e, "target_pct", w), w + ".target_pct")
    elif t in ("safe", "note"):
        require(e, "name", w)
        num(require(e, "amount", w), w + ".amount", positive=True)
        if e.get("cap") is not None:
            num(e["cap"], w + ".cap", positive=True)
        if e.get("discount") is not None:
            d = num(e["discount"], w + ".discount", nonneg=True)
            if d >= 1:
                raise InputError(f"{w}.discount: must be less than 1")
        if e.get("liq_pref") is not None:
            num(e["liq_pref"], w + ".liq_pref", positive=True)
        if e.get("kind", "post") not in ("pre", "post"):
            raise InputError(f"{w}.kind: expected 'pre' or 'post'")
        if t == "note":
            if e.get("rate") is not None:
                num(e["rate"], w + ".rate", nonneg=True)
            if e.get("years") is not None:
                num(e["years"], w + ".years", nonneg=True)
    elif t == "priced":
        num(require(e, "pre_money", w), w + ".pre_money", positive=True)
        inv = require(e, "investors", w)
        if not isinstance(inv, list) or not inv:
            raise InputError(f"{w}.investors: expected a non-empty list")
        for j, iv in enumerate(inv):
            iw = f"{w}.investors[{j}]"
            require(iv, "name", iw)
            num(require(iv, "amount", iw), iw + ".amount", positive=True)
        if e.get("pool_target_post") is not None:
            _pct(e["pool_target_post"], w + ".pool_target_post")
        if e.get("pool_timing", "pre") not in ("pre", "post"):
            raise InputError(f"{w}.pool_timing: expected 'pre' or 'post'")
        if e.get("liq_pref") is not None:
            num(e["liq_pref"], w + ".liq_pref", positive=True)
        if e.get("safe_liq_pref") is not None:
            num(e["safe_liq_pref"], w + ".safe_liq_pref", positive=True)
    else:
        raise InputError(f"{w}.type: unknown event type {t!r}")

def validate_spec(spec):
    "Validate the whole model up front so bad input never reaches the arithmetic."
    if not isinstance(spec, dict):
        raise InputError(f"model: expected a JSON object at the top level, got {type(spec).__name__}")
    holders = require(spec, "holders", "model")
    if not isinstance(holders, list) or not holders:
        raise InputError("model.holders: expected a non-empty list")
    total = 0.0
    for i, h in enumerate(holders):
        w = f"holders[{i}]"
        require(h, "name", w)
        total += num(require(h, "shares", w), w + ".shares", nonneg=True)
        if h.get("class", "common") not in ("common", "pool"):
            raise InputError(f"{w}.class: expected 'common' or 'pool'")
    if total <= 0:
        raise InputError("model.holders: total shares must be greater than zero")
    events = require(spec, "events", "model")
    if not isinstance(events, list):
        raise InputError("model.events: expected a list")
    for i, e in enumerate(events):
        validate_event(e, f"events[{i}]")
    if "exits" in spec:
        ex = spec["exits"]
        if not isinstance(ex, list):
            raise InputError("model.exits: expected a list")
        for i, x in enumerate(ex):
            num(x, f"exits[{i}]", positive=True)
    if "currency" in spec and not isinstance(spec["currency"], str):
        raise InputError("model.currency: expected a string")

def money(x, cur):
    return f"{cur} {x:,.0f}"

class Model:
    def __init__(self, spec):
        self.cur = spec.get("currency", "USD")
        self.h = {}      # name -> dict(shares, cls, series)
        self.order = []
        for x in spec.get("holders", []):
            self._add(x["name"], float(x["shares"]), x.get("class", "common"), None)
        self.pending = []   # SAFEs/notes awaiting conversion
        self.series = []    # dict(name, pref_mult, participating, invested{holder:amt})
        self.log = []
        self.warn = []

    def _add(self, name, shares, cls, series):
        key = name if series is None else f"{name} [{series}]"
        if key not in self.h:
            self.h[key] = {"shares": 0.0, "cls": cls, "series": series}
            self.order.append(key)
        self.h[key]["shares"] += shares
        return key

    def fd(self):
        return sum(v["shares"] for v in self.h.values())

    def unissued_pool(self):
        return sum(v["shares"] for v in self.h.values() if v["cls"] == "pool")

    def pool_key(self):
        for k in self.order:
            if self.h[k]["cls"] == "pool":
                return k
        return self._add("Unissued option pool", 0.0, "pool", None)

    def snapshot(self):
        t = self.fd()
        return [(k, self.h[k]["shares"], self.h[k]["shares"] / t if t else 0) for k in self.order if self.h[k]["shares"] > 0]

    # ---- events ----
    def ev_issue(self, e):
        S = self.fd()
        if "shares" in e:
            n = float(e["shares"])
        else:
            p = float(e["pct_post"])
            if not 0 < p < 1:
                raise ValueError("pct_post must be between 0 and 1")
            cur = self.h.get(e["holder"], {"shares": 0.0})["shares"]
            n = (p * S - cur) / (1 - p)
            if n < 0:
                raise ValueError(f"{e['holder']} already holds more than {p:.2%}")
        self._add(e["holder"], n, e.get("class", "common"), None)
        self.log.append(f"Issue: {n:,.0f} shares to {e['holder']}" + (f" (target {e['pct_post']:.2%} of FD)" if "pct_post" in e else ""))

    def ev_pool(self, e):
        tgt = float(e["target_pct"]); S = self.fd(); U = self.unissued_pool()
        n = max(0.0, (tgt * S - U) / (1 - tgt))
        self.h[self.pool_key()]["shares"] += n
        self.log.append(f"Pool top-up: {n:,.0f} new shares so unissued pool is {tgt:.2%} of FD")

    def ev_convertible(self, e, is_note):
        amt = float(e["amount"])
        if is_note:
            amt = amt * (1 + float(e.get("rate", 0)) * float(e.get("years", 0)))
        self.pending.append({"name": e["name"], "holder": e.get("holder", e["name"]), "amount": amt,
                             "cap": e.get("cap"), "discount": float(e.get("discount", 0) or 0),
                             "kind": e.get("kind", "post"), "note": is_note,
                             "liq_pref": e.get("liq_pref")})
        self.log.append(f"{'Note' if is_note else 'SAFE'} recorded: {e['name']} {money(amt, self.cur)}"
                        + (f", cap {money(float(e['cap']), self.cur)} {e.get('kind','post')}-money" if e.get("cap") else ", uncapped")
                        + (f", discount {float(e['discount']):.0%}" if e.get("discount") else ""))

    def ev_priced(self, e):
        pre = float(e["pre_money"]); inv = e["investors"]
        amount = sum(float(i["amount"]) for i in inv)
        tgt = e.get("pool_target_post"); timing = e.get("pool_timing", "pre")
        S0 = self.fd(); U0 = self.unissued_pool()
        p = pre / S0
        safes = self.pending
        for _ in range(500):
            # converting shares at price p (fixed point on capitalization C)
            C = S0 + sum(s.get("_sh", 0) for s in safes)
            P_new = 0.0
            sh = []
            for s in safes:
                prices = [p]  # uncapped, no discount -> round price
                if s["cap"]:
                    if s["kind"] == "post":
                        prices.append(float(s["cap"]) / C)
                    else:
                        prices.append(float(s["cap"]) / (S0 + s.get("_pnew", 0)))
                if s["discount"]:
                    prices.append((1 - s["discount"]) * p)
                cp = min(prices)
                sh.append(s["amount"] / cp)
            X = sum(sh)
            if tgt is not None:
                tgt_f = float(tgt)
                if timing == "pre":
                    # T = S0+X+P+N, N = amount/p, p = pre/(S0+X+P) -> N = amount*(S0+X+P)/pre
                    # U0+P = tgt*T ; T = (S0+X+P)*(1+amount/pre)
                    k = 1 + amount / pre
                    P_new = max(0.0, (tgt_f * k * (S0 + X) - U0) / (1 - tgt_f * k))
                else:
                    P_new = None  # computed after
            base = S0 + X + (P_new or 0.0)
            p_new = pre / base
            for s, n in zip(safes, sh):
                s["_sh"] = n; s["_pnew"] = P_new or 0.0
            if abs(p_new - p) / p < 1e-12:
                p = p_new; break
            p = p_new
        else:
            self.warn.append(f"{e['name']}: price did not converge")
        N = amount / p
        # apply
        safe_pref = float(e.get("safe_liq_pref", 1.0))
        series = {"name": e["name"], "pref": float(e.get("liq_pref", 1.0)),
                  "participating": bool(e.get("participating", False)), "invested": {},
                  "pref_amount_by_holder": {}, "price": p}
        if tgt is not None and timing == "pre" and P_new:
            self.h[self.pool_key()]["shares"] += P_new
        for s, n in zip(safes, sh):
            k = self._add(s["holder"], n, "preferred", e["name"])
            series["invested"][k] = series["invested"].get(k, 0) + s["amount"]
            # instrument-level liq_pref wins over the round's safe_liq_pref, then the 1.0x default
            mult = float(s["liq_pref"]) if s.get("liq_pref") is not None else safe_pref
            series["pref_amount_by_holder"][k] = series["pref_amount_by_holder"].get(k, 0) + mult * s["amount"]
            eff = s["amount"] / n
            self.log.append(f"  converts: {s['name']} {money(s['amount'], self.cur)} -> {n:,.0f} shares at {eff:,.4f} per share")
        for i in inv:
            n = float(i["amount"]) / p
            k = self._add(i["name"], n, "preferred", e["name"])
            series["invested"][k] = series["invested"].get(k, 0) + float(i["amount"])
            series["pref_amount_by_holder"][k] = series["pref_amount_by_holder"].get(k, 0) + series["pref"] * float(i["amount"])
        if tgt is not None and timing == "post":
            S = self.fd(); U = self.unissued_pool(); tg = float(tgt)
            P_new = max(0.0, (tg * S - U) / (1 - tg))
            self.h[self.pool_key()]["shares"] += P_new
        self.series.append(series)
        self.pending = []
        self.log.append(f"Priced round {e['name']}: pre-money {money(pre, self.cur)}, new money {money(amount, self.cur)}, "
                        f"price {p:,.4f} per share, new investor shares {N:,.0f}"
                        + (f", pool shares added {P_new:,.0f} ({timing}-money)" if tgt is not None else "")
                        + f", post-money on FD shares at round price {money(p * self.fd(), self.cur)}")

    def run(self, events):
        rounds = [("Start", self.snapshot())]
        for e in events:
            t = e["type"]
            if t == "issue": self.ev_issue(e)
            elif t == "pool": self.ev_pool(e)
            elif t == "safe": self.ev_convertible(e, False)
            elif t == "note": self.ev_convertible(e, True)
            elif t == "priced": self.ev_priced(e)
            else: raise ValueError(f"unknown event type {t}")
            rounds.append((e.get("name", t), self.snapshot()))
        if self.pending:
            self.warn.append("Unconverted SAFEs/notes remain: " + ", ".join(s["name"] for s in self.pending)
                             + ". They are not in the share counts above.")
        return rounds

    def series_pref(self, s):
        "Total liquidation preference of a series: the sum of each holder's preference amount."
        if "pref_amount_by_holder" in s:
            return sum(s["pref_amount_by_holder"].values())
        return s["pref"] * sum(s["invested"].values())

    def waterfall(self, exit_value):
        out = {k: 0.0 for k in self.order}
        outstanding = {k: v["shares"] for k, v in self.h.items() if v["cls"] != "pool"}
        tot = sum(outstanding.values())
        convert = {s["name"]: False for s in self.series}
        for _ in range(len(self.series) + 2):
            prefs = {s["name"]: (0 if convert[s["name"]] else self.series_pref(s)) for s in self.series}
            total_pref = sum(prefs.values())
            scale = min(1.0, exit_value / total_pref) if total_pref else 1.0
            # who shares in the remainder: common, converted series, participating series
            def shares_in(k):
                v = self.h[k]
                if v["cls"] == "common": return True
                s = next(x for x in self.series if x["name"] == v["series"])
                return convert[s["name"]] or s["participating"]
            part = {k: n for k, n in outstanding.items() if shares_in(k)}
            ptot = sum(part.values())
            changed = False
            for s in self.series:
                if convert[s["name"]] or s["participating"]:
                    continue
                keys = [k for k in outstanding if self.h[k]["series"] == s["name"]]
                sh = sum(outstanding[k] for k in keys)
                as_conv = (exit_value - (total_pref - prefs[s["name"]]) * 1) * sh / (ptot + sh) if ptot + sh else 0
                if as_conv > prefs[s["name"]] * scale:
                    convert[s["name"]] = True; changed = True
            if not changed:
                break
        prefs = {s["name"]: (0 if convert[s["name"]] else self.series_pref(s)) for s in self.series}
        total_pref = sum(prefs.values())
        scale = min(1.0, exit_value / total_pref) if total_pref else 1.0
        for s in self.series:
            if prefs[s["name"]]:
                for k, a in s["invested"].items():
                    out[k] += s.get("pref_amount_by_holder", {}).get(k, s["pref"] * a) * scale
        remainder = max(0.0, exit_value - total_pref)
        part = {}
        for k, n in outstanding.items():
            v = self.h[k]
            if v["cls"] == "common":
                part[k] = n
            else:
                s = next(x for x in self.series if x["name"] == v["series"])
                if convert[s["name"]] or s["participating"]:
                    part[k] = n
        ptot = sum(part.values())
        for k, n in part.items():
            out[k] += remainder * n / ptot if ptot else 0
        return out, convert

def report(spec):
    validate_spec(spec)
    m = Model(spec)
    rounds = m.run(spec.get("events", []))
    cur = m.cur
    L = [f"# Cap table model: {spec.get('company', 'company')}", "",
         "Deterministic output of dilution.py. Conventions and limits are in the script header. Not legal, tax or investment advice.", ""]
    L += ["## Events", ""] + [f"- {x}" for x in m.log] + [""]
    # ownership by round
    names = m.order
    L += ["## Fully diluted ownership after each event", ""]
    hdr = "| Holder | " + " | ".join(r[0] for r in rounds) + " |"
    L += [hdr, "|" + "---|" * (len(rounds) + 1)]
    for k in names:
        row = []
        for _, snap in rounds:
            d = {a: c for a, b, c in snap}
            row.append(f"{d[k]:.2%}" if k in d else "")
        L.append(f"| {k} | " + " | ".join(row) + " |")
    L.append("| **Total** | " + " | ".join(f"{sum(c for _,_,c in s):.2%}" for _, s in rounds) + " |")
    L += ["", "## Final cap table", "", "| Holder | Class | Series | Shares | FD % |", "|---|---|---|---|---|"]
    for k, n, pct in rounds[-1][1]:
        v = m.h[k]
        L.append(f"| {k} | {v['cls']} | {v['series'] or ''} | {n:,.0f} | {pct:.2%} |")
    L.append(f"| **Total** | | | {m.fd():,.0f} | 100.00% |")
    res = {"rounds": [{"event": r[0], "ownership": {a: c for a, b, c in r[1]}} for r in rounds],
           "final_shares": {k: m.h[k]["shares"] for k in names}, "exits": {}}
    if spec.get("exits") and m.series:
        L += ["", "## Exit waterfall (pari passu preferred, unissued pool excluded)", ""]
        ex = [float(x) for x in spec["exits"]]
        L += ["| Holder | " + " | ".join(money(x, cur) for x in ex) + " |", "|" + "---|" * (len(ex) + 1)]
        cols = [m.waterfall(x) for x in ex]
        for k in names:
            if m.h[k]["cls"] == "pool": continue
            L.append(f"| {k} | " + " | ".join(f"{money(c[0][k], cur)} ({c[0][k]/x:.1%})" for c, x in zip(cols, ex)) + " |")
        L.append("| Series converting to common | " + " | ".join(", ".join(n for n, v in c[1].items() if v) or "none" for c in cols) + " |")
        for c, x in zip(cols, ex):
            res["exits"][str(x)] = c[0]
            s = sum(c[0].values())
            if abs(s - x) > max(1.0, 1e-9 * x):
                m.warn.append(f"Waterfall at {x:,.0f} sums to {s:,.0f}")
    # checks
    for name, snap in rounds:
        t = sum(c for _, _, c in snap)
        if abs(t - 1) > 1e-9 and snap:
            m.warn.append(f"Ownership after {name} sums to {t:.6f}")
    L += ["", "## Checks", ""] + ([f"- WARNING: {w}" for w in m.warn] or ["- Every ownership column sums to 100%. Every waterfall column sums to the exit value."])
    res["warnings"] = m.warn
    return "\n".join(L) + "\n", res

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("model"); ap.add_argument("--json", action="store_true"); ap.add_argument("--out")
    a = ap.parse_args(argv)
    try:
        with open(a.model) as f:
            spec = json.load(f)
        md, res = report(spec)
    except InputError as e:
        print(f"error: dilution.py: {e}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as e:
        print(f"error: dilution.py: invalid JSON in {a.model} at line {e.lineno}, column {e.colno}: {e.msg}", file=sys.stderr)
        return 2
    except FileNotFoundError:
        print(f"error: dilution.py: file not found: {a.model}", file=sys.stderr)
        return 2
    except IsADirectoryError:
        print(f"error: dilution.py: {a.model} is a directory", file=sys.stderr)
        return 2
    except PermissionError:
        print(f"error: dilution.py: permission denied: {a.model}", file=sys.stderr)
        return 2
    except OSError as e:
        print(f"error: dilution.py: cannot read {a.model}: {e.strerror or e}", file=sys.stderr)
        return 2
    if a.out:
        with open(a.out, "w") as f:
            f.write(md)
    print(json.dumps(res, indent=2) if a.json else md)
    return 1 if res["warnings"] else 0

if __name__ == "__main__":
    sys.exit(main())
