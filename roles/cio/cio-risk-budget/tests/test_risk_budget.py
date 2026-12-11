import importlib.util
import json
import math
import pathlib

import pytest

HERE = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("risk_budget", HERE / "scripts" / "risk_budget.py")
rb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rb)


def test_two_uncorrelated_assets():
    cov = rb.cov_matrix([0.1, 0.2], [[1, 0], [0, 1]])
    d = rb.decompose([0.5, 0.5], cov)
    assert d["vol"] == pytest.approx(math.sqrt(0.25 * 0.01 + 0.25 * 0.04))
    assert sum(d["rc"]) == pytest.approx(d["vol"])
    assert d["pct"][0] == pytest.approx(0.0025 / 0.0125)


def test_perfect_correlation_vol_is_weighted_sum():
    cov = rb.cov_matrix([0.1, 0.3], [[1, 1], [1, 1]])
    assert rb.decompose([0.6, 0.4], cov)["vol"] == pytest.approx(0.06 + 0.12)


def test_equal_risk_contribution_inverse_vol_when_uncorrelated():
    cov = rb.cov_matrix([0.1, 0.2], [[1, 0], [0, 1]])
    w = rb.risk_budget_weights(cov, [0.5, 0.5])
    assert w == pytest.approx([2 / 3, 1 / 3], abs=1e-9)


def test_risk_budget_weights_hit_custom_budget():
    cov = rb.cov_matrix([0.15, 0.05, 0.2], [[1, 0.2, 0.7], [0.2, 1, 0.1], [0.7, 0.1, 1]])
    b = [0.5, 0.2, 0.3]
    w = rb.risk_budget_weights(cov, b)
    assert rb.decompose(w, cov)["pct"] == pytest.approx(b, abs=1e-8)


def test_tracking_error():
    cov = rb.cov_matrix([0.1, 0.2], [[1, 0], [0, 1]])
    assert rb.tracking_error([0.6, 0.4], [0.5, 0.5], cov) == pytest.approx(math.sqrt(0.01 * 0.01 + 0.01 * 0.04))


@pytest.mark.parametrize("corr", [[[1, 0.5], [0.4, 1]], [[0.9, 0], [0, 1]], [[1, 2], [2, 1]]])
def test_bad_correlation(corr):
    with pytest.raises(ValueError):
        rb.cov_matrix([0.1, 0.1], corr)


def test_example_report_flags_breaches():
    import json
    spec = json.loads((HERE / "examples" / "risk-budget-input.json").read_text())
    md, res = rb.report(spec)
    assert res["warnings"] == []
    assert sum(a["share"] for a in res["assets"].values()) == pytest.approx(1.0)
    assert any(a["breach"] for a in res["assets"].values())
    assert res["stress"]["Equity drawdown with rates down"] == pytest.approx(0.5 * -0.30 + 0.15 * -0.35 + 0.25 * 0.05 + 0.10 * -0.15)
    assert sum(res["risk_budget_weights"].values()) == pytest.approx(1.0)


def test_missing_file_exact_message(tmp_path, capsys):
    p = str(tmp_path / "gone.json")
    assert rb.main([p]) == 2
    assert capsys.readouterr().err == f"error: risk_budget.py: file not found: {p}\n"


def test_main_missing_file_exits_2(capsys):
    assert rb.main([str(HERE / "no-such-model.json")]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: risk_budget.py:")
    assert "Traceback" not in err


def test_main_invalid_json_exits_2(tmp_path, capsys):
    p = tmp_path / "bad.json"
    p.write_text("{bad")
    assert rb.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: risk_budget.py:")
    assert "line 1" in err
    assert "Traceback" not in err


def test_main_empty_object_names_missing_key(tmp_path, capsys):
    p = tmp_path / "m.json"
    p.write_text("{}")
    assert rb.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: risk_budget.py:")
    assert "assets" in err
    assert "Traceback" not in err


def test_main_string_where_list_expected_exits_2(tmp_path, capsys):
    p = tmp_path / "m.json"
    p.write_text(json.dumps({"assets": "growth", "correlation": [[1]]}))
    assert rb.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: risk_budget.py:")
    assert "assets" in err
    assert "Traceback" not in err


def test_main_missing_key_in_list_element_names_path(tmp_path, capsys):
    p = tmp_path / "m.json"
    p.write_text(json.dumps({"assets": [{"name": "equity", "weight": 1, "vol": 0.2}, {"name": "bonds", "weight": 0}],
                             "correlation": [[1, 0], [0, 1]]}))
    assert rb.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: risk_budget.py:")
    assert "assets[1].vol" in err
    assert "Traceback" not in err


def test_main_directory_instead_of_file_exits_2(tmp_path, capsys):
    assert rb.main([str(tmp_path)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: risk_budget.py:")
    assert "Traceback" not in err


def test_main_non_positive_vol_exits_2(tmp_path, capsys):
    p = tmp_path / "m.json"
    p.write_text(json.dumps({"assets": [{"name": "equity", "weight": 1, "vol": 0}], "correlation": [[1]]}))
    assert rb.main([str(p)]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: risk_budget.py:")
    assert "assets[0].vol" in err
    assert "Traceback" not in err


def test_main_example_keeps_clean_exit_code():
    assert rb.main([str(HERE / "examples" / "risk-budget-input.json")]) == 0
