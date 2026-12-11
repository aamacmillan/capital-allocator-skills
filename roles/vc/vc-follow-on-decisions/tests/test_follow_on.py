import importlib.util
import json
import pathlib

import pytest

HERE = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("follow_on", HERE / "scripts" / "follow_on.py")
fo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fo)


def test_pro_rata_without_pool_holds_ownership():
    r = fo.pro_rata(0.10, 40e6, 10e6)
    assert r["ownership_if_pass"] == pytest.approx(0.08)
    assert r["contractual_pro_rata_check"] == pytest.approx(1e6)
    assert r["ownership_if_invest"] == pytest.approx(0.10)
    assert r["check_to_fully_maintain"] == pytest.approx(1e6)


def test_pool_increase_means_pro_rata_does_not_fully_maintain():
    r = fo.pro_rata(0.10, 40e6, 10e6, pool_increase_post=0.05)
    assert r["ownership_if_pass"] == pytest.approx(0.10 * 0.75)
    assert r["ownership_if_invest"] == pytest.approx(0.075 + 1e6 / 50e6)
    assert r["check_to_fully_maintain"] == pytest.approx((0.10 - 0.075) * 50e6)


def test_partial_participation():
    r = fo.pro_rata(0.10, 40e6, 10e6, participation=0.5)
    assert r["check"] == pytest.approx(0.5e6)


@pytest.mark.parametrize("bad", [dict(ownership=1.2, pre_money=1, amount=1), dict(ownership=0.1, pre_money=0, amount=1)])
def test_pro_rata_validation(bad):
    with pytest.raises(ValueError):
        fo.pro_rata(**bad)


def test_scenarios_expected_multiple():
    sc = [{"name": "zero", "prob": 0.5, "exit_equity_value": 0},
          {"name": "win", "prob": 0.5, "exit_equity_value": 100e6}]
    v = fo.scenario_value(sc, ownership_from_check=0.02, check=1e6, retention=0.5)
    assert v["expected_proceeds"] == pytest.approx(0.5 * 0.02 * 0.5 * 100e6)
    assert v["expected_multiple"] == pytest.approx(0.5)
    assert v["prob_below_1x"] == pytest.approx(0.5)


def test_scenarios_must_sum_to_one():
    with pytest.raises(ValueError):
        fo.scenario_value([{"name": "a", "prob": 0.4, "exit_equity_value": 1}], 0.1, 1)


def test_reserves():
    r = fo.reserves(1e6, [{"name": "A", "graduation_prob": 0.5, "check": 1.2e6},
                          {"name": "B", "graduation_prob": 0.5, "check": 1.5e6}], companies=25)
    assert r["expected_follow_on_per_company"] == pytest.approx(0.6e6 + 0.375e6)
    assert r["reserve_ratio"] == pytest.approx(0.975)
    assert r["reserves_total"] == pytest.approx(25 * 0.975e6)
    assert r["max_follow_on_per_company"] == pytest.approx(2.7e6)


def test_example_report_runs(capsys):
    assert fo.main([str(HERE / "examples" / "follow-on-input.json")]) == 0
    out = capsys.readouterr().out
    assert "Reserve ratio" in out and "Hurdle" in out


def test_missing_file_exact_message(tmp_path, capsys):
    p = str(tmp_path / "gone.json")
    assert fo.main([p]) == 2
    assert capsys.readouterr().err == f"error: follow_on.py: file not found: {p}\n"


def test_missing_file_exits_2(capsys):
    assert fo.main([str(HERE / "no-such-file.json")]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error:") and "Traceback" not in err


def test_invalid_json_exits_2(capsys, tmp_path):
    p = tmp_path / "bad.json"
    p.write_text("{oops")
    assert fo.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error:") and "line" in err and "Traceback" not in err


def test_empty_object_names_key(capsys, tmp_path):
    p = tmp_path / "empty.json"
    p.write_text("{}")
    assert fo.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error:") and "position" in err


def test_string_where_list_expected(capsys, tmp_path):
    p = tmp_path / "notalist.json"
    p.write_text(json.dumps({"scenarios": "win"}))
    assert fo.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error:") and "scenarios" in err


def test_missing_key_in_list_element(capsys, tmp_path):
    p = tmp_path / "missing.json"
    p.write_text(json.dumps({"reserves": {"initial_check": 1e6,
                                          "rounds": [{"name": "A", "graduation_prob": 0.5}]}}))
    assert fo.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error:") and "reserves.rounds[0].check" in err


def test_example_numbers():
    spec = json.loads((HERE / "examples" / "follow-on-input.json").read_text())
    _, res = fo.report(spec)
    pr = res["pro_rata"]
    assert pr["contractual_pro_rata_check"] == pytest.approx(1.2e6)
    assert pr["ownership_if_pass"] == pytest.approx(0.08 * (1 - 0.25 - 0.04))
    assert pr["round_price_step_up"] == pytest.approx(3.6)
