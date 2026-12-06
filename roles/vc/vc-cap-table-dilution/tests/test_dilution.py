import importlib.util
import json
import pathlib

import pytest

HERE = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("dilution", HERE / "scripts" / "dilution.py")
dil = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dil)


def own(res, event):
    for r in res["rounds"]:
        if r["event"] == event:
            return r["ownership"]
    raise KeyError(event)


def load(name):
    return json.loads((HERE / "examples" / name).read_text())


def test_post_money_safe_is_ten_percent_of_company_capitalization():
    m = dil.Model(load("yc-post-money-safe-check.json"))
    m.run(load("yc-post-money-safe-check.json")["events"])
    safe = m.h["SAFE A [Series Seed]"]["shares"]
    # Company Capitalization excludes the pool increase made in the round.
    assert safe / (10_000_000 + safe) == pytest.approx(0.10, abs=1e-9)


def test_lead_owns_amount_over_post_and_pool_hits_target():
    md, res = dil.report(load("yc-post-money-safe-check.json"))
    o = own(res, "Series Seed")
    assert o["Lead [Series Seed]"] == pytest.approx(5 / 25, abs=1e-9)
    assert o["Unissued option pool"] == pytest.approx(0.10, abs=1e-9)
    assert sum(o.values()) == pytest.approx(1.0, abs=1e-12)
    assert res["warnings"] == []


@pytest.mark.parametrize("timing,founders,investor", [("pre", 0.70, 0.20), ("post", 0.72, 0.18)])
def test_option_pool_shuffle(timing, founders, investor):
    spec = {"holders": [{"name": "F", "shares": 10_000_000}],
            "events": [{"type": "priced", "name": "A", "pre_money": 8_000_000,
                        "investors": [{"name": "VC", "amount": 2_000_000}],
                        "pool_target_post": 0.10, "pool_timing": timing}]}
    _, res = dil.report(spec)
    o = own(res, "A")
    assert o["F"] == pytest.approx(founders, abs=1e-9)
    assert o["VC [A]"] == pytest.approx(investor, abs=1e-9)
    assert o["Unissued option pool"] == pytest.approx(0.10, abs=1e-9)


def test_note_accrues_simple_interest():
    spec = {"holders": [{"name": "F", "shares": 1_000_000}],
            "events": [{"type": "note", "name": "N", "amount": 100_000, "rate": 0.08, "years": 1.5},
                       {"type": "priced", "name": "S", "pre_money": 5_000_000,
                        "investors": [{"name": "VC", "amount": 1_000_000}]}]}
    m = dil.Model(spec)
    m.run(spec["events"])
    assert m.series[0]["invested"]["N [S]"] == pytest.approx(112_000)


def test_issue_by_pct_post():
    spec = {"holders": [{"name": "F", "shares": 8_000_000}],
            "events": [{"type": "issue", "name": "g", "holder": "C", "pct_post": 0.10}]}
    _, res = dil.report(spec)
    assert own(res, "g")["C"] == pytest.approx(0.10)


def test_issue_rejects_bad_pct():
    spec = {"holders": [{"name": "F", "shares": 1}],
            "events": [{"type": "issue", "name": "g", "holder": "C", "pct_post": 1.2}]}
    with pytest.raises(ValueError):
        dil.report(spec)


def _one_round(participating):
    return {"holders": [{"name": "F", "shares": 8_000_000}],
            "events": [{"type": "priced", "name": "A", "pre_money": 8_000_000,
                        "investors": [{"name": "VC", "amount": 2_000_000}],
                        "participating": participating}],
            "exits": [1_000_000, 5_000_000, 20_000_000]}


def test_waterfall_non_participating():
    _, res = dil.report(_one_round(False))
    assert res["exits"]["1000000.0"]["VC [A]"] == pytest.approx(1_000_000)
    assert res["exits"]["5000000.0"]["VC [A]"] == pytest.approx(2_000_000)
    assert res["exits"]["20000000.0"]["VC [A]"] == pytest.approx(4_000_000)
    for x, col in res["exits"].items():
        assert sum(col.values()) == pytest.approx(float(x))


def test_waterfall_participating():
    _, res = dil.report(_one_round(True))
    assert res["exits"]["5000000.0"]["VC [A]"] == pytest.approx(2_000_000 + 0.2 * 3_000_000)
    assert res["exits"]["5000000.0"]["F"] == pytest.approx(0.8 * 3_000_000)


def test_unconverted_safe_warns_and_exit_code(tmp_path, capsys):
    spec = {"holders": [{"name": "F", "shares": 1_000_000}],
            "events": [{"type": "safe", "name": "S", "amount": 100_000, "cap": 5_000_000}]}
    p = tmp_path / "m.json"
    p.write_text(json.dumps(spec))
    assert dil.main([str(p)]) == 1
    assert "Unconverted" in capsys.readouterr().out


def test_multi_round_example_is_clean():
    md, res = dil.report(load("multi-round.json"))
    assert res["warnings"] == []
    for r in res["rounds"]:
        assert sum(r["ownership"].values()) == pytest.approx(1.0, abs=1e-9)


def test_pre_money_safe_uses_pre_money_capitalization():
    spec = {"holders": [{"name": "F", "shares": 9_000_000}, {"name": "Pool", "shares": 1_000_000, "class": "pool"}],
            "events": [{"type": "safe", "name": "S", "amount": 1_000_000, "cap": 10_000_000, "kind": "pre"},
                       {"type": "priced", "name": "A", "pre_money": 30_000_000,
                        "investors": [{"name": "VC", "amount": 5_000_000}]}]}
    m = dil.Model(spec)
    m.run(spec["events"])
    # cap price = 10m / 10m existing FD shares = 1.00, so 1,000,000 shares
    assert m.h["S [A]"]["shares"] == pytest.approx(1_000_000)
