"""052 T002: the verdict (FR-006, clarify Q1: the ref team fails only on a supported loss) and the best pick (research R5)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "specs/052-revisit-h4-matchw/scripts/rev052.py"
spec = importlib.util.spec_from_file_location("rev052", SCRIPT)
RV = importlib.util.module_from_spec(spec)
spec.loader.exec_module(RV)

TEAMS = ("b2thr", "b2", "check", "stall", "heal", "rain", "ref", "bench")


def row(team: str, levels: float = 0.0, lo: float | None = None, hi: float | None = None, base: float = 0.8,
        cand: float = 0.8) -> dict:
    """A 050-style change() row; only the fields the verdict reads."""
    return {"team": team, "levels": levels, "levels_ci95": [levels - 0.3 if lo is None else lo, levels + 0.3 if hi is None else hi],
            "base": base, "cand": cand}


def panel_rows(**over) -> list[dict]:
    """Eight neutral teams with a narrowing stall gap (stall up 0.01), with per-team overrides."""
    rows = []
    for t in TEAMS:
        r = row(t, base=0.80, cand=0.81) if t == "stall" else row(t, base=0.93, cand=0.93) if t == "check" else row(t)
        if t in over:
            r.update(over[t])
        rows.append(r)
    return rows


def test_neutral_panel_passes():
    v = RV.verdict(panel_rows())
    assert v["passes"] and v["fails"] == [] and v["gap_narrows"] is True and v["complete"]


def test_non_ref_team_point_estimate_rule():
    assert RV.verdict(panel_rows(heal={"levels": -0.51}))["fails"] == ["heal"]
    assert RV.verdict(panel_rows(heal={"levels": -0.49}))["passes"]


def test_non_ref_team_fails_on_the_point_even_if_the_interval_reaches_zero():
    v = RV.verdict(panel_rows(b2thr={"levels": -0.6, "levels_ci95": [-1.0, 0.1]}))
    assert v["fails"] == ["b2thr"] and not v["passes"]


def test_ref_team_needs_a_supported_loss():
    # 051's case: -0.82 of a level on the point estimate, interval reaching above -0.5: not a supported loss.
    v = RV.verdict(panel_rows(ref={"levels": -0.82, "levels_ci95": [-1.5, -0.3]}))
    assert v["passes"] and v["worst_team"] == "ref"
    # the whole interval below -0.5: fails (positive control for the ref rule).
    v = RV.verdict(panel_rows(ref={"levels": -1.2, "levels_ci95": [-1.8, -0.6]}))
    assert v["fails"] == ["ref"] and not v["passes"]


def test_gap_must_narrow():
    v = RV.verdict(panel_rows(stall={"cand": 0.80}))  # stall unchanged: the gap stays the same
    assert v["gap_narrows"] is False and not v["passes"]
    v = RV.verdict(panel_rows(stall={"cand": 0.79}))
    assert v["gap_narrows"] is False and not v["passes"]


def test_overall_needs_both_comparisons():
    ok, bad = RV.verdict(panel_rows()), RV.verdict(panel_rows(heal={"levels": -0.7}))
    assert RV.overall({"v5": ok, "ref": ok})
    assert not RV.overall({"v5": ok, "ref": bad})
    assert not RV.overall({"v5": bad, "ref": ok})


def p(passes: bool, stall: float) -> dict:
    return {"passes": passes, "rows": [{"team": "stall", "vs_v5": {"levels": stall}}]}


def test_best_largest_stall_gain_among_passing():
    assert RV.best({"h4": p(False, 3.5), "mw0.1": p(True, 0.6), "mw0.25": p(True, 0.9), "mw0.5": p(True, 0.7)}) == "mw0.25"


def test_best_ties_go_to_the_faster_candidate():
    assert RV.best({"h4": p(True, 0.86), "mw0.1": p(True, 0.9), "mw0.25": p(False, 2.0), "mw0.5": p(True, 0.9)}) == "h4"
    assert RV.best({"h4": p(False, 3.0), "mw0.1": p(True, 0.80), "mw0.25": p(True, 0.84), "mw0.5": p(True, 0.95)}) == "mw0.5"


def test_best_none_when_nothing_passes():
    assert RV.best({c: p(False, 1.0) for c in RV.SPEED_ORDER}) is None
