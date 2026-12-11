import importlib.util
import json
import math
import pathlib

import pytest

HERE = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("manager_stats", HERE / "scripts" / "manager_stats.py")
ms = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ms)


def test_ann_return_and_drawdown():
    r = [0.10, -0.20, 0.25]
    assert ms.ann_return(r, 3) == pytest.approx(1.1 * 0.8 * 1.25 - 1)
    assert ms.max_drawdown(r) == pytest.approx(-0.20)


def test_beta_one_and_zero_te_when_identical():
    b = [0.01, -0.02, 0.03, 0.005, -0.01]
    s = ms.stats(b, b)
    assert s["beta"] == pytest.approx(1.0)
    assert s["tracking_error"] == pytest.approx(0.0)
    assert s["alpha_ann"] == pytest.approx(0.0, abs=1e-12)
    assert s["up_capture"] == pytest.approx(1.0)


def test_half_leverage():
    b = [0.02, -0.04, 0.06, 0.01, -0.02]
    m = [x / 2 for x in b]
    s = ms.stats(m, b)
    assert s["beta"] == pytest.approx(0.5)
    assert s["ann_vol"] == pytest.approx(ms.stdev(b) * math.sqrt(12) / 2)


def test_fee_drag():
    d = ms.fee_drag(0.14, 0.02, 0.20, 0.06)
    assert d["performance_fee"] == pytest.approx(0.2 * 0.06)
    assert d["net"] == pytest.approx(0.14 - 0.02 - 0.012)
    assert d["share_of_gross_to_manager"] == pytest.approx(0.032 / 0.14)


def test_length_mismatch():
    with pytest.raises(ValueError):
        ms.stats([0.1, 0.2, 0.3], [0.1, 0.2])


def test_example_runs():
    spec = json.loads((HERE / "examples" / "manager-stats-input.json").read_text())
    md, res = ms.report(spec)
    assert res["warnings"] == []
    assert "Information ratio" in md


def _write(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text)
    return str(p)


def test_main_missing_file(tmp_path, capsys):
    assert ms.main([str(tmp_path / "does-not-exist.json")]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: manager_stats.py:")
    assert "Traceback" not in err


def test_main_invalid_json(tmp_path, capsys):
    p = _write(tmp_path, "bad.json", "{oops")
    assert ms.main([p]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: manager_stats.py:")
    assert "line 1" in err
    assert "Traceback" not in err


def test_main_empty_object(tmp_path, capsys):
    p = _write(tmp_path, "empty.json", "{}")
    assert ms.main([p]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: manager_stats.py:")
    assert "manager" in err


def test_main_string_instead_of_list(tmp_path, capsys):
    p = _write(tmp_path, "str.json", json.dumps({"manager": "abc", "benchmark": [0.1, 0.2, 0.3]}))
    assert ms.main([p]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: manager_stats.py:")
    assert "manager" in err


def test_missing_file_exact_message(tmp_path, capsys):
    p = str(tmp_path / "nope.json")
    assert ms.main([p]) == 2
    assert capsys.readouterr().err == f"error: manager_stats.py: file not found: {p}\n"


def test_main_example_exit_code(capsys):
    assert ms.main([str(HERE / "examples" / "manager-stats-input.json")]) == 0
