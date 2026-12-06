import importlib.util
import json
import pathlib

import pytest

HERE = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("rebalance", HERE / "scripts" / "rebalance.py")
rb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rb)

H = [{"name": "Eq", "value": 70, "target": 0.6, "band": 0.05},
     {"name": "Bd", "value": 30, "target": 0.4, "band": 0.05}]


def test_breach_to_target_nets_to_zero():
    p = rb.plan(H)
    assert p["breached_before"] == ["Eq", "Bd"] or set(p["breached_before"]) == {"Eq", "Bd"}
    assert p["trades"]["Eq"] == pytest.approx(-10)
    assert p["trades"]["Bd"] == pytest.approx(10)
    assert sum(p["trades"].values()) == pytest.approx(0)


def test_no_breach_cash_flow_by_target():
    h = [dict(H[0], value=62), dict(H[1], value=38)]
    p = rb.plan(h, cash_flow=10)
    assert p["breached_before"] == []
    assert p["trades"]["Eq"] == pytest.approx(6)
    assert p["trades"]["Bd"] == pytest.approx(4)


def test_edge_mode():
    h = H + [{"name": "Cash", "value": 0, "target": 0.0, "band": 0.05}]
    h = [dict(h[0], target=0.6), dict(h[1], target=0.35, value=25), dict(h[2], target=0.05, value=5)]
    p = rb.plan(h, rebalance_to="edge")
    assert p["weights_after"]["Eq"] == pytest.approx(0.65)


def test_illiquid_overweight_reported_as_residual():
    h = [{"name": "Eq", "value": 50, "target": 0.6, "band": 0.05},
         {"name": "PE", "value": 50, "target": 0.4, "band": 0.05, "liquid": False}]
    p = rb.plan(h, mode="full")
    assert p["trades"]["PE"] == 0
    assert "PE" in p["residual_breaches"]


def test_full_mode_rescales_liquid_targets():
    h = [{"name": "A", "value": 40, "target": 0.5}, {"name": "B", "value": 30, "target": 0.3},
         {"name": "PE", "value": 30, "target": 0.2, "liquid": False}]
    p = rb.plan(h, mode="full")
    assert p["values_after"]["A"] == pytest.approx(0.5 / 0.8 * 70)
    assert sum(p["trades"].values()) == pytest.approx(0)


def test_targets_must_sum_to_one():
    with pytest.raises(ValueError):
        rb.plan([{"name": "A", "value": 1, "target": 0.5}])


def test_example():
    spec = json.loads((HERE / "examples" / "rebalance-input.json").read_text())
    md, res = rb.report(spec)
    assert sum(res["trades"].values()) == pytest.approx(-4_000_000)
    assert res["trades"]["Private equity and VC"] == 0
    assert "Global equity" in res["breached_before"]
