import csv
import importlib.util
import pathlib

import pytest

HERE = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("funnel", HERE / "scripts" / "funnel.py")
fn = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fn)


def rows():
    with open(HERE / "examples" / "pipeline.csv", newline="") as f:
        return list(csv.DictReader(f))


def test_reached_and_conversion():
    a = fn.analyse(rows(), {"as_of": "2026-11-30", "target_raise": 4_000_000})
    st = a["stages"]
    assert a["reached"][st.index("identified")] == 14
    assert a["reached"][st.index("first_meeting")] == 10
    assert a["reached"][st.index("partner_meeting")] == 6
    assert a["conversion"][st.index("partner_meeting")] == pytest.approx(6 / 10)
    assert a["passed"] == 5 and a["active"] == 9


def test_weighted_pipeline_and_coverage():
    a = fn.analyse(rows(), {"as_of": "2026-11-30", "target_raise": 4_000_000})
    expected = (0.7 * 1.5e6 + 0.35 * 1e6 + 0.2 * 0.75e6 + 0.08 * 0.5e6 * 2 + 0.9 * 0.1e6
                + 0.04 * 0.75e6 + 0.02 * 1e6 + 0.01 * 0.5e6)
    assert a["weighted_pipeline"] == pytest.approx(expected)
    assert a["coverage"] == pytest.approx(expected / 4e6)
    assert a["committed"] == pytest.approx(100_000)


def test_stale_ordering():
    a = fn.analyse(rows(), {"as_of": "2026-11-30"})
    names = [s["investor"] for s in a["stale"]]
    # latest stage first; Fund C (5 days, limit 5) and Fund E (4 days, limit 7) are on time
    assert names == ["Fictional Angel F", "Fictional Fund A", "Fictional Fund B",
                     "Fictional Fund D", "Fictional Fund G", "Fictional Fund H"]


def test_term_sheet_staleness_rule():
    r = [{"investor": "X", "stage": "term_sheet", "furthest_stage": "", "last_touch": "2026-11-27", "expected_check": "1"}]
    a = fn.analyse(r, {"as_of": "2026-11-30"})
    assert a["stale"][0]["days_since_touch"] == 3


def test_errors_reported():
    r = [{"investor": "X", "stage": "dating", "furthest_stage": "", "last_touch": "2026-11-27", "expected_check": "1"},
         {"investor": "Y", "stage": "passed", "furthest_stage": "", "last_touch": "2026-11-27", "expected_check": "1"},
         {"investor": "Z", "stage": "diligence", "furthest_stage": "qualified", "last_touch": "2026-11-27", "expected_check": "1"}]
    a = fn.analyse(r)
    assert len(a["errors"]) == 3


def test_cli(capsys):
    rc = fn.main([str(HERE / "examples" / "pipeline.csv"), "--config", str(HERE / "examples" / "config.json")])
    assert rc == 0
    assert "Coverage of target" in capsys.readouterr().out


def test_missing_file(capsys):
    missing = str(HERE / "examples" / "no_such_file.csv")
    rc = fn.main([missing])
    assert rc == 2
    assert capsys.readouterr().err == f"error: funnel.py: file not found: {missing}\n"
