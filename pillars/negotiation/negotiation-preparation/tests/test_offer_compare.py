import importlib.util
import json
import pathlib

import pytest

HERE = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("offer_compare", HERE / "scripts" / "offer_compare.py")
oc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(oc)


def test_pool_shuffle_effective_pre_money():
    e = oc.offer_economics(10_000_000, 0, {"name": "a", "pre_money": 8e6, "amount": 2e6, "pool_target_post": 0.10})
    assert e["investor_pct"] == pytest.approx(0.20)
    assert e["pool_pct"] == pytest.approx(0.10)
    assert e["common_pct"] == pytest.approx(0.70)
    # pool worth 10% of 10m post = 1m, so effective pre = 7m
    assert e["effective_pre_money"] == pytest.approx(7e6)


def test_post_money_pool_dilutes_investor_too():
    e = oc.offer_economics(10_000_000, 0, {"name": "a", "pre_money": 8e6, "amount": 2e6, "pool_target_post": 0.10, "pool_timing": "post"})
    assert e["investor_pct"] == pytest.approx(0.18)
    assert e["common_pct"] == pytest.approx(0.72)


def _e(participating, cap=None):
    return oc.offer_economics(8_000_000, 0, {"name": "a", "pre_money": 8e6, "amount": 2e6, "participating": participating,
                                             "participation_cap": cap})


def test_payout_non_participating():
    e = _e(False)
    assert oc.payout(e, 1e6, 8e6)["investor"] == pytest.approx(1e6)
    assert oc.payout(e, 5e6, 8e6)["investor"] == pytest.approx(2e6)
    assert oc.payout(e, 20e6, 8e6)["investor"] == pytest.approx(4e6)


def test_payout_participating_with_cap():
    e = _e(True, cap=2.0)
    assert oc.payout(e, 5e6, 8e6)["investor"] == pytest.approx(2e6 + 0.2 * 3e6)
    # uncapped would be 2m + 0.2*18m = 5.6m; cap 4m; converting gives 4m -> 4m
    assert oc.payout(e, 20e6, 8e6)["investor"] == pytest.approx(4e6)
    # large exit: conversion beats cap
    assert oc.payout(e, 50e6, 8e6)["investor"] == pytest.approx(10e6)


def test_zopa():
    assert oc.zopa({"our_walk_away": 18, "their_estimated_walk_away": 22})["exists"]
    z = oc.zopa({"our_walk_away": 25, "their_estimated_walk_away": 22})
    assert not z["exists"] and z["gap"] == pytest.approx(3)
    z = oc.zopa({"our_walk_away": 2.0, "their_estimated_walk_away": 1.5, "higher_is_better_for_us": False})
    assert z["exists"] and z["low"] == 1.5 and z["high"] == 2.0


def test_scorecard():
    s = oc.score({"issues": {"a": 1, "b": 3}, "packages": {"x": {"a": 10, "b": 0}, "y": {"a": 0, "b": 10}}})
    assert list(s) == ["y", "x"] and s["y"] == pytest.approx(7.5)
    with pytest.raises(ValueError):
        oc.score({"issues": {"a": 1}, "packages": {"x": {}}})


def _run(tmp_path, capsys, text, name="model.json"):
    p = tmp_path / name
    p.write_text(text)
    code = oc.main([str(p)])
    return code, capsys.readouterr().err


def test_missing_file_exits_2(tmp_path, capsys):
    path = str(tmp_path / "nope.json")
    code = oc.main([path])
    err = capsys.readouterr().err
    assert code == 2
    assert err == f"error: offer_compare.py: file not found: {path}\n"


def test_invalid_json_exits_2_with_position(tmp_path, capsys):
    code, err = _run(tmp_path, capsys, "{")
    assert code == 2
    assert err.startswith("error:") and "line" in err and "Traceback" not in err


def test_empty_object_exits_2_naming_key(tmp_path, capsys):
    code, err = _run(tmp_path, capsys, "{}")
    assert code == 2 and "offers" in err


def test_zopa_only_input_needs_no_company(tmp_path, capsys):
    spec = {"zopa": {"our_walk_away": 18, "their_estimated_walk_away": 22}}
    code, err = _run(tmp_path, capsys, json.dumps(spec))
    assert code == 0 and err == ""


def test_offers_not_a_list_exits_2(tmp_path, capsys):
    code, err = _run(tmp_path, capsys, json.dumps({"company": {"common_shares": 10}, "offers": "x"}))
    assert code == 2 and "offers" in err


def test_missing_offer_key_exits_2_naming_path(tmp_path, capsys):
    spec = {"company": {"common_shares": 10}, "offers": [{"name": "a", "amount": 2e6}]}
    code, err = _run(tmp_path, capsys, json.dumps(spec))
    assert code == 2 and "offers[0].pre_money" in err


def test_example_keeps_exit_code(capsys):
    assert oc.main([str(HERE / "examples" / "offers-input.json")]) == 0


def test_example_cleaner_terms_pay_common_more_in_middle_exit():
    spec = json.loads((HERE / "examples" / "offers-input.json").read_text())
    _, res = oc.report(spec)
    x, y = res["offers"]
    assert x["effective_pre_money"] < x["headline_pre_money"]
    assert y["exits"]["60000000.0"]["common"] > x["exits"]["60000000.0"]["common"]
    assert res["warnings"] == []
