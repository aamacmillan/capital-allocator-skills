import importlib.util
import json
import pathlib

import pytest

HERE = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("model_check", HERE / "scripts" / "model_check.py")
mc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mc)


def m(month, rev, cogs, opex, cash, actual=True, fin=0, **kw):
    d = {"month": month, "actual": actual, "revenue": rev, "cogs": cogs, "opex": opex, "cash_end": cash, "financing": fin}
    d.update(kw)
    return d


def test_clean_model_has_no_flags():
    ms = [m("1", 100, 20, 180, 10000), m("2", 105, 21, 180, 10000 - 96), m("3", 110, 22, 180, 10000 - 96 - 92),
          m("4", 115, 23, 180, 10000 - 96 - 92 - 88)]
    o = mc.check({"months": ms, "thresholds": {"min_runway_months": 12}})
    assert o["flags"] == []
    assert o["avg_net_burn_last3"] == pytest.approx((96 + 92 + 88) / 3)
    assert o["burn_multiple"] == pytest.approx((96 + 92 + 88) / (12 * 15))


def test_cash_bridge_break_flagged():
    ms = [m("1", 100, 20, 180, 1000), m("2", 100, 20, 180, 1000)]
    o = mc.check({"months": ms})
    assert any("does not bridge" in f for f in o["flags"])


def test_growth_and_margin_jump_flags():
    ms = [m("1", 100, 50, 10, None), m("2", 130, 20, 10, None)]
    o = mc.check({"months": ms})
    assert any("growth" in f for f in o["flags"])
    assert any("gross margin" in f for f in o["flags"])


def test_cmgr():
    assert mc.cmgr([100, 110, 121]) == pytest.approx(0.10)
    assert mc.cmgr([0, 1]) is None


def test_cac_payback():
    ms = [m("1", 1000, 200, 0, None, customers=10, new_customers=2, sales_marketing=1600)]
    o = mc.check({"months": ms})
    # CAC 800; ARPA 100; GM 80% -> 10 months
    assert o["cac_payback_months"] == pytest.approx(10)


def test_example_flags_forecast_and_cash():
    spec = json.loads((HERE / "examples" / "model-input.json").read_text())
    o = mc.check(spec)
    text = " ".join(o["flags"])
    assert "forecast CMGR" in text
    assert "2027-03" in text and "bridge" in text
    assert "gross margin" in text


def test_missing_file_clean_error(tmp_path, capsys):
    assert mc.main([str(tmp_path / "nope.json")]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error:")
    assert "Traceback" not in err


def test_invalid_json_clean_error(tmp_path, capsys):
    p = tmp_path / "bad.json"
    p.write_text("{not json")
    assert mc.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error:")
    assert "Traceback" not in err


def test_empty_object_names_months(tmp_path, capsys):
    p = tmp_path / "empty.json"
    p.write_text("{}")
    assert mc.main([str(p)]) == 2
    assert "months" in capsys.readouterr().err


def test_missing_cogs_names_path(tmp_path, capsys):
    p = tmp_path / "nocogs.json"
    p.write_text(json.dumps({"months": [{"month": "1", "revenue": 1, "opex": 1}]}))
    assert mc.main([str(p)]) == 2
    assert "months[0].cogs" in capsys.readouterr().err


def test_missing_file_exact_message(tmp_path, capsys):
    p = str(tmp_path / "nope.json")
    assert mc.main([p]) == 2
    assert capsys.readouterr().err == f"error: model_check.py: file not found: {p}\n"


def test_example_exit_code_unchanged(capsys):
    example = str(HERE / "examples" / "model-input.json")
    assert mc.main([example]) == 1
