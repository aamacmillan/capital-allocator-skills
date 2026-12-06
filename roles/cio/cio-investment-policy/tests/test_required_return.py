import importlib.util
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
