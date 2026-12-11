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


def _safe_round(liq_pref, participating):
    return {"holders": [{"name": "F", "shares": 8_000_000}],
            "events": [{"type": "safe", "name": "S", "amount": 1_000_000, "cap": 8_000_000},
                       {"type": "priced", "name": "A", "pre_money": 8_000_000,
                        "investors": [{"name": "VC", "amount": 2_000_000}],
                        "liq_pref": liq_pref, "participating": participating}],
            "exits": [6_000_000]}


def test_safe_gets_one_x_preference_not_round_multiple():
    # Regression: converted SAFEs used to inherit the round's liq_pref (2x here).
    # Shadow preferred carries a 1.0x preference on the amount converted.
    _, res = dil.report(_safe_round(2.0, False))
    col = res["exits"]["6000000.0"]
    assert col["S [A]"] == pytest.approx(1_000_000)
    assert col["VC [A]"] == pytest.approx(4_000_000)
    assert col["F"] == pytest.approx(1_000_000)


def test_safe_gets_one_x_plus_pro_rata_in_participating_round():
    _, res = dil.report(_safe_round(2.0, True))
    col = res["exits"]["6000000.0"]
    assert col["S [A]"] == pytest.approx(1_100_000)  # 1x preference + 10% of the 1m remainder
    assert col["VC [A]"] == pytest.approx(4_200_000)  # 2x preference + 20% of the remainder
    assert col["F"] == pytest.approx(700_000)


def test_note_gets_one_x_principal_plus_interest():
    spec = {"holders": [{"name": "F", "shares": 1_000_000}],
            "events": [{"type": "note", "name": "N", "amount": 100_000, "rate": 0.08, "years": 1.5},
                       {"type": "priced", "name": "S", "pre_money": 5_000_000,
                        "investors": [{"name": "VC", "amount": 1_000_000}], "liq_pref": 2.0}],
            "exits": [3_000_000]}
    _, res = dil.report(spec)
    col = res["exits"]["3000000.0"]
    assert col["N [S]"] == pytest.approx(112_000)  # 1x principal + interest, not 2x
    assert col["VC [S]"] == pytest.approx(2_000_000)
    assert col["F"] == pytest.approx(888_000)


def test_safe_liq_pref_round_and_instrument_overrides():
    spec = {"holders": [{"name": "F", "shares": 8_000_000}],
            "events": [{"type": "safe", "name": "S1", "amount": 1_000_000, "cap": 8_000_000},
                       {"type": "safe", "name": "S2", "amount": 1_000_000, "cap": 8_000_000, "liq_pref": 3.0},
                       {"type": "priced", "name": "A", "pre_money": 8_000_000,
                        "investors": [{"name": "VC", "amount": 2_000_000}],
                        "liq_pref": 1.5, "safe_liq_pref": 2.0}],
            "exits": [10_000_000]}
    _, res = dil.report(spec)
    col = res["exits"]["10000000.0"]
    assert col["S1 [A]"] == pytest.approx(2_000_000)  # round-level safe_liq_pref
    assert col["S2 [A]"] == pytest.approx(3_000_000)  # instrument-level liq_pref wins
    assert col["VC [A]"] == pytest.approx(3_000_000)  # new money keeps the round's liq_pref
    assert col["F"] == pytest.approx(2_000_000)


def test_waterfall_sums_to_exit_with_mixed_preference_multiples():
    spec = {"holders": [{"name": "F", "shares": 8_000_000}],
            "events": [{"type": "safe", "name": "S1", "amount": 1_000_000, "cap": 8_000_000},
                       {"type": "safe", "name": "S2", "amount": 1_000_000, "cap": 8_000_000, "liq_pref": 3.0},
                       {"type": "priced", "name": "A", "pre_money": 8_000_000,
                        "investors": [{"name": "VC", "amount": 2_000_000}],
                        "liq_pref": 1.5, "safe_liq_pref": 2.0, "participating": True}],
            "exits": [1_000_000, 12_000_000, 40_000_000]}
    _, res = dil.report(spec)
    for x, col in res["exits"].items():
        assert sum(col.values()) == pytest.approx(float(x))
    assert res["warnings"] == []


def test_waterfall_unchanged_when_round_liq_pref_is_one():
    # With liq_pref 1.0 every holder's multiple is 1.0, matching the pre-fix arithmetic.
    _, res = dil.report(_safe_round(1.0, False))
    col = res["exits"]["6000000.0"]
    assert col["S [A]"] == pytest.approx(1_000_000)
    assert col["VC [A]"] == pytest.approx(2_000_000)
    assert col["F"] == pytest.approx(3_000_000)


def test_same_holder_safe_and_new_money_preferences_add():
    # A SAFE holder that also invests new money in the same round keeps both
    # preferences: 1.0x on the SAFE amount plus the round's 2.0x on the new money.
    spec = {"holders": [{"name": "F", "shares": 8_000_000}],
            "events": [{"type": "safe", "name": "S", "holder": "Seed Fund", "amount": 1_000_000, "cap": 8_000_000},
                       {"type": "priced", "name": "A", "pre_money": 8_000_000,
                        "investors": [{"name": "Seed Fund", "amount": 1_000_000}], "liq_pref": 2.0}],
            "exits": [4_000_000]}
    _, res = dil.report(spec)
    col = res["exits"]["4000000.0"]
    assert col["Seed Fund [A]"] == pytest.approx(3_000_000)
    assert sum(col.values()) == pytest.approx(4_000_000)
    assert res["warnings"] == []


def test_same_holder_two_safes_weight_preferences():
    # Two SAFEs into the same holder key with different instrument-level
    # multiples: 1.0x and 3.0x on equal amounts.
    spec = {"holders": [{"name": "F", "shares": 8_000_000}],
            "events": [{"type": "safe", "name": "S1", "holder": "Seed Fund", "amount": 1_000_000, "cap": 8_000_000, "liq_pref": 1.0},
                       {"type": "safe", "name": "S2", "holder": "Seed Fund", "amount": 1_000_000, "cap": 8_000_000, "liq_pref": 3.0},
                       {"type": "priced", "name": "A", "pre_money": 8_000_000,
                        "investors": [{"name": "VC", "amount": 2_000_000}]}],
            "exits": [10_000_000]}
    _, res = dil.report(spec)
    col = res["exits"]["10000000.0"]
    assert col["Seed Fund [A]"] == pytest.approx(4_000_000)
    assert col["VC [A]"] == pytest.approx(2_000_000)
    assert sum(col.values()) == pytest.approx(10_000_000)


def _write(tmp_path, spec):
    p = tmp_path / "m.json"
    p.write_text(spec if isinstance(spec, str) else json.dumps(spec))
    return str(p)


def test_missing_file_exact_message(tmp_path, capsys):
    p = str(tmp_path / "gone.json")
    assert dil.main([p]) == 2
    assert capsys.readouterr().err == f"error: dilution.py: file not found: {p}\n"


def test_missing_file_is_clean_error(tmp_path, capsys):
    assert dil.main([str(tmp_path / "nope.json")]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error:")
    assert "Traceback" not in err


def test_invalid_json_is_clean_error(tmp_path, capsys):
    assert dil.main([_write(tmp_path, "{oops")]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error:")
    assert "line" in err and "column" in err


def test_empty_model_names_missing_key(tmp_path, capsys):
    assert dil.main([_write(tmp_path, {})]) == 2
    assert "holders" in capsys.readouterr().err


def test_string_where_list_expected_is_clean_error(tmp_path, capsys):
    assert dil.main([_write(tmp_path, {"holders": "F"})]) == 2
    assert "holders" in capsys.readouterr().err


def test_missing_key_in_list_element_names_path(tmp_path, capsys):
    spec = {"holders": [{"name": "F", "shares": 1_000_000}],
            "events": [{"type": "priced", "name": "A", "investors": [{"name": "VC", "amount": 1}]}]}
    assert dil.main([_write(tmp_path, spec)]) == 2
    assert "events[0].pre_money" in capsys.readouterr().err


def test_shipped_example_keeps_clean_exit_code(capsys):
    assert dil.main([str(HERE / "examples" / "multi-round.json")]) == 0
    capsys.readouterr()


def test_safe_preference_example_2x_round():
    spec = load("safe-preference-2x-round.json")
    _, res = dil.report(spec)
    col = res["exits"]["6000000.0"]
    assert col["Seed Fund [A]"] == pytest.approx(1_000_000)
    assert col["Series A Lead [A]"] == pytest.approx(4_000_000)
    assert res["warnings"] == []
