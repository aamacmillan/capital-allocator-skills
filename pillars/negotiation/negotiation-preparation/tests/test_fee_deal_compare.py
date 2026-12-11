import importlib.util
import json
import pathlib

import pytest

HERE = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("fee_deal_compare", HERE / "scripts" / "fee_deal_compare.py")
fc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fc)


def _run(tmp_path, capsys, text, name="model.json"):
    p = tmp_path / name
    p.write_text(text)
    code = fc.main([str(p)])
    return code, capsys.readouterr().err


def _spec(proposal, scenario):
    return {"proposals": [proposal], "scenarios": [scenario]}


def _scenario(**kw):
    s = {"name": "base", "probability": 1.0, "engagement_months": 3,
         "raised_introduced": 2_000_000, "raised_other": 0,
         "close_month_introduced": 2, "close_month_other": 0}
    s.update(kw)
    return s


def _result(proposal, scenario):
    _, res = fc.report(_spec(proposal, scenario))
    return res["proposals"][0]["scenarios"][0]


def test_retainer_only():
    r = _result({"name": "a", "monthly_retainer": 10_000, "retainer_months": 3}, _scenario(raised_introduced=0))
    assert r["retainer_paid"] == pytest.approx(30_000)
    assert r["success_fee"] == 0
    assert r["total"] == pytest.approx(30_000)
    assert r["effective_pct"] is None


def test_retainer_stops_at_retainer_months():
    r = _result({"name": "a", "monthly_retainer": 10_000, "retainer_months": 2}, _scenario(engagement_months=5))
    assert r["retainer_paid"] == pytest.approx(20_000)


def test_notice_months_extend_retainer():
    r = _result({"name": "a", "monthly_retainer": 10_000, "retainer_months": 6, "notice_months": 1},
                _scenario(engagement_months=3))
    assert r["retainer_paid"] == pytest.approx(40_000)


def test_success_fee_percentage():
    r = _result({"name": "a", "success_fee_pct": 0.05}, _scenario())
    assert r["success_fee"] == pytest.approx(100_000)
    assert r["effective_pct"] == pytest.approx(0.05)


def test_success_tiers():
    p = {"name": "a", "success_tiers": [{"up_to": 1_000_000, "pct": 0.05}, {"up_to": None, "pct": 0.03}]}
    r = _result(p, _scenario())
    assert r["success_fee"] == pytest.approx(50_000 + 30_000)


def test_minimum_and_cap():
    r = _result({"name": "a", "success_fee_pct": 0.05, "minimum_success_fee": 50_000},
                _scenario(raised_introduced=100_000))
    assert r["success_fee"] == pytest.approx(50_000)
    r = _result({"name": "a", "success_fee_pct": 0.05, "success_fee_cap": 60_000}, _scenario())
    assert r["success_fee"] == pytest.approx(60_000)


def test_retainer_credit_never_below_zero():
    r = _result({"name": "a", "monthly_retainer": 10_000, "retainer_months": 3,
                 "retainer_credited_against_success": True, "success_fee_pct": 0.05}, _scenario())
    assert r["retainer_paid"] == pytest.approx(30_000)
    assert r["success_fee"] == pytest.approx(70_000)
    assert r["total"] == pytest.approx(100_000)
    r = _result({"name": "a", "monthly_retainer": 10_000, "retainer_months": 3,
                 "retainer_credited_against_success": True, "success_fee_pct": 0.05},
                _scenario(raised_introduced=100_000))
    assert r["success_fee"] == 0


def test_tail_picks_up_late_close_and_excludes_later_one():
    p = {"name": "a", "success_fee_pct": 0.05, "tail_months": 6}
    r = _result(p, _scenario(close_month_introduced=8))
    assert r["success_fee"] == pytest.approx(100_000)
    assert r["tail_fee"] == pytest.approx(100_000)
    r = _result(p, _scenario(close_month_introduced=10))
    assert r["success_fee"] == 0 and r["tail_fee"] == 0


def test_applies_to_introduced_versus_all():
    s = _scenario(raised_other=1_000_000, close_month_other=2)
    r = _result({"name": "a", "success_fee_pct": 0.05}, s)
    assert r["success_fee"] == pytest.approx(100_000)
    r = _result({"name": "a", "success_fee_pct": 0.05, "applies_to": "all"}, s)
    assert r["success_fee"] == pytest.approx(150_000)
    # other capital closing after the engagement: only tail_scope "all" pays
    s2 = _scenario(raised_other=1_000_000, close_month_other=5)
    p2 = {"name": "a", "success_fee_pct": 0.05, "applies_to": "all", "tail_months": 6}
    assert _result(p2, s2)["success_fee"] == pytest.approx(100_000)
    p2["tail_scope"] = "all"
    assert _result(p2, s2)["success_fee"] == pytest.approx(150_000)


def test_expected_value_weighting():
    spec = {"proposals": [{"name": "a", "success_fee_pct": 0.05}],
            "scenarios": [{"name": "up", "probability": 0.25, "engagement_months": 3,
                           "raised_introduced": 2_000_000, "raised_other": 0,
                           "close_month_introduced": 2, "close_month_other": 0},
                          {"name": "down", "probability": 0.75, "engagement_months": 3,
                           "raised_introduced": 0, "raised_other": 0,
                           "close_month_introduced": 0, "close_month_other": 0}]}
    _, res = fc.report(spec)
    assert res["proposals"][0]["expected_total"] == pytest.approx(0.25 * 100_000)


def test_warnings_exit_1(tmp_path, capsys):
    spec = {"proposals": [{"name": "a", "success_fee_pct": 0.05, "tail_months": 18,
                           "applies_to": "all", "tail_scope": "all"}],
            "scenarios": [_scenario()]}
    code, err = _run(tmp_path, capsys, json.dumps(spec))
    assert code == 1 and err == ""


def test_clean_input_exit_0(tmp_path, capsys):
    spec = {"proposals": [{"name": "a", "success_fee_pct": 0.05, "success_fee_cap": 200_000}],
            "scenarios": [_scenario()]}
    code, err = _run(tmp_path, capsys, json.dumps(spec))
    assert code == 0 and err == ""


def test_missing_file_exits_2(tmp_path, capsys):
    code = fc.main([str(tmp_path / "nope.json")])
    err = capsys.readouterr().err
    assert code == 2
    assert err.startswith("error: fee_deal_compare.py:")
    assert "Traceback" not in err


def test_invalid_json_exits_2(tmp_path, capsys):
    code, err = _run(tmp_path, capsys, "{")
    assert code == 2 and err.startswith("error:") and "Traceback" not in err


def test_empty_object_exits_2(tmp_path, capsys):
    code, err = _run(tmp_path, capsys, "{}")
    assert code == 2 and "proposals" in err


def test_negative_amount_exits_2(tmp_path, capsys):
    code, err = _run(tmp_path, capsys, json.dumps(_spec({"name": "a", "monthly_retainer": -1}, _scenario())))
    assert code == 2 and "monthly_retainer" in err


def test_probabilities_must_sum_to_one(tmp_path, capsys):
    spec = {"proposals": [{"name": "a"}],
            "scenarios": [_scenario(probability=0.5)]}
    code, err = _run(tmp_path, capsys, json.dumps(spec))
    assert code == 2 and "sum to 1" in err


def test_worked_example():
    # retainer 10,000 per month for 3 months, 5% on introduced capital, 6 month tail
    p = {"name": "a", "monthly_retainer": 10_000, "retainer_months": 3,
         "success_fee_pct": 0.05, "tail_months": 6}
    r = _result(p, _scenario(close_month_introduced=8))
    assert r["retainer_paid"] == pytest.approx(30_000)
    assert r["success_fee"] == pytest.approx(100_000)
    assert r["total"] == pytest.approx(130_000)
    assert r["effective_pct"] == pytest.approx(0.065)


def test_example_input_runs(capsys):
    assert fc.main([str(HERE / "examples" / "fee-deals-input.json")]) in (0, 1)
