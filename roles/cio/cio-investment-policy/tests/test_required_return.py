import importlib.util
import json
import pathlib

import pytest

HERE = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("required_return", HERE / "scripts" / "required_return.py")
rr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rr)


def test_geometric_exceeds_additive():
    r = rr.required_return(0.04, 0.03, 0.01)
    assert r["geometric"] == pytest.approx(1.04 * 1.03 * 1.01 - 1)
    assert r["geometric"] > r["additive_shortcut"]


def test_volatility_drag():
    r = rr.required_return(0.04, 0.02, 0.0, expected_vol=0.12)
    assert r["arithmetic_needed"] == pytest.approx(r["geometric"] + 0.0072)


def test_liquidity_coverage():
    q = rr.liquidity(52e6, 9e6, 14e6, 24, 0.25)
    assert q["need"] == pytest.approx(32e6)
    assert q["have_after_haircut"] == pytest.approx(39e6)
    assert q["coverage"] == pytest.approx(39 / 32)


def test_report_warns_on_shortfall():
    _, res = rr.report({"spending_rate": 0.05, "inflation": 0.02, "costs": 0.01,
                        "liquidity": {"assets_liquid_30d": 10, "annual_outflows": 10, "unfunded_commitments_24m": 5}})
    assert res["warnings"]


def test_main_missing_file_exits_2(capsys):
    assert rr.main([str(HERE / "no-such-model.json")]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: required_return.py:")
    assert "Traceback" not in err


def test_main_invalid_json_exits_2(tmp_path, capsys):
    p = tmp_path / "bad.json"
    p.write_text("{bad")
    assert rr.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: required_return.py:")
    assert "line 1" in err
    assert "Traceback" not in err


def test_main_empty_object_names_missing_key(tmp_path, capsys):
    p = tmp_path / "m.json"
    p.write_text("{}")
    assert rr.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: required_return.py:")
    assert "spending_rate" in err
    assert "Traceback" not in err


def test_main_valid_input_keeps_clean_exit_code(tmp_path):
    p = tmp_path / "m.json"
    p.write_text(json.dumps({"spending_rate": 0.04, "inflation": 0.025, "costs": 0.008}))
    assert rr.main([str(p)]) == 0


def test_main_directory_exits_2(tmp_path, capsys):
    assert rr.main([str(tmp_path)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: required_return.py:")
    assert "Traceback" not in err


def test_main_wrong_type_exits_2(tmp_path, capsys):
    p = tmp_path / "m.json"
    p.write_text(json.dumps({"spending_rate": "many", "inflation": 0.02, "costs": 0.01}))
    assert rr.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: required_return.py:")
    assert "spending_rate" in err
    assert "Traceback" not in err


def test_main_missing_key_in_nested_object_exits_2(tmp_path, capsys):
    p = tmp_path / "m.json"
    p.write_text(json.dumps({"spending_rate": 0.04, "inflation": 0.02, "costs": 0.01,
                             "liquidity": {"assets_liquid_30d": 10, "annual_outflows": 10}}))
    assert rr.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: required_return.py:")
    assert "liquidity.unfunded_commitments_24m" in err
    assert "Traceback" not in err


def test_main_negative_value_exits_2(tmp_path, capsys):
    p = tmp_path / "m.json"
    p.write_text(json.dumps({"spending_rate": 0.04, "inflation": 0.02, "costs": 0.01,
                             "liquidity": {"assets_liquid_30d": 10, "annual_outflows": -1,
                                           "unfunded_commitments_24m": 0}}))
    assert rr.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert "annual_outflows" in err
    assert "Traceback" not in err


def test_missing_file_exact_message(tmp_path, capsys):
    p = str(tmp_path / "nope.json")
    assert rr.main([p]) == 2
    assert capsys.readouterr().err == f"error: required_return.py: file not found: {p}\n"


def test_shipped_example_keeps_exit_code():
    example = HERE / "examples" / "required-return-input.json"
    assert rr.main([str(example)]) == 0
