import importlib.util
import json
import pathlib

import pytest

HERE = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("fees_for_equity", HERE / "scripts" / "fees_for_equity.py")
ff = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ff)


def test_forgone():
    assert ff.forgone(30000, 12000, 18) == pytest.approx(324000)
    with pytest.raises(ValueError):
        ff.forgone(10, 20, 1)


@pytest.mark.parametrize("m,expected", [(0, 0), (11, 0), (12, 250), (24, 500), (48, 1000), (60, 1000)])
def test_vesting(m, expected):
    assert ff.vested(1000, 48, 12, m) == pytest.approx(expected)


def test_bad_leaver_lower_of_cost_and_fmv_wipes_value():
    lv = {"type": "bad", "fmv_per_share": 1.10, "cost_per_share": 0.0001, "bad_unvested": "forfeit", "bad_vested": "lower"}
    r = ff.leaver_value(600000, 36, 6, 14, lv)
    assert r["vested"] == pytest.approx(600000 * 14 / 36)
    assert r["shares_kept"] == 0
    assert r["total_value"] == pytest.approx(r["vested"] * 0.0001)


def test_good_leaver_keeps_vested():
    lv = {"type": "good", "fmv_per_share": 2.0, "cost_per_share": 0.01, "good_unvested": "cost", "good_vested": "keep"}
    r = ff.leaver_value(1000, 48, 12, 24, lv)
    assert r["shares_kept"] == pytest.approx(500)
    assert r["total_value"] == pytest.approx(500 * 2.0 + 500 * 0.01)


def test_missing_file_exact_message(tmp_path, capsys):
    p = str(tmp_path / "gone.json")
    assert ff.main([p]) == 2
    assert capsys.readouterr().err == f"error: fees_for_equity.py: file not found: {p}\n"


def test_missing_file_exits_2(capsys):
    assert ff.main(["no_such_file.json"]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error:")
    assert "Traceback" not in err


def test_invalid_json_exits_2(tmp_path, capsys):
    p = tmp_path / "bad.json"
    p.write_text("{")
    assert ff.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error:")
    assert "line 1" in err
    assert "Traceback" not in err


def test_empty_object_names_key(tmp_path, capsys):
    p = tmp_path / "empty.json"
    p.write_text("{}")
    assert ff.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error:")
    assert "fees" in err


def test_string_where_object_expected(tmp_path, capsys):
    p = tmp_path / "str.json"
    p.write_text(json.dumps({"fees": "cheap"}))
    assert ff.main([str(p)]) == 2
    assert "fees" in capsys.readouterr().err


def test_missing_nested_key_names_path(tmp_path, capsys):
    p = tmp_path / "nested.json"
    p.write_text(json.dumps({"fees": {"standard_monthly_fee": 30000, "months": 18}}))
    assert ff.main([str(p)]) == 2
    assert "fees.cash_monthly_fee" in capsys.readouterr().err


def test_zero_post_money_exits_2(tmp_path, capsys):
    p = tmp_path / "zero.json"
    p.write_text(json.dumps({"fees": {"standard_monthly_fee": 30000, "cash_monthly_fee": 12000, "months": 18},
                             "valuation": {"post_money": 0}}))
    assert ff.main([str(p)]) == 2
    assert "valuation.post_money" in capsys.readouterr().err


def test_cash_above_standard_exits_2(tmp_path, capsys):
    p = tmp_path / "swap.json"
    p.write_text(json.dumps({"fees": {"standard_monthly_fee": 10, "cash_monthly_fee": 20, "months": 1}}))
    assert ff.main([str(p)]) == 2
    assert "error:" in capsys.readouterr().err


def test_example_exit_code(capsys):
    assert ff.main([str(HERE / "examples" / "fees-for-equity-input.json")]) == 0


def test_example():
    spec = json.loads((HERE / "examples" / "fees-for-equity-input.json").read_text())
    _, res = ff.report(spec)
    assert res["cash_equivalent_pct"] == pytest.approx(324000 / 12e6)
    assert res["proposed_pct"] == pytest.approx(2 * 0.027)
    assert res["pct_after_dilution"] == pytest.approx(0.054 * 0.65)
    assert res["convertible_pct"] == pytest.approx(0.027)
