"""053 T013: the grid pick (clarify 2026-12-18): among values with heal above -0.5 of a level against v5, the largest stall
gain; if none clears -0.5, the best heal change; ties to the smaller k."""
import importlib.util
from pathlib import Path

_P = Path(__file__).resolve().parents[2] / "specs/053-h4-heal-fix/scripts/fix053.py"
_spec = importlib.util.spec_from_file_location("fix053", _P)
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def test_largest_stall_among_heal_ok():
    g = {0: {"stall": 1.0, "heal": -0.2}, 1: {"stall": 2.0, "heal": -0.45}, 2: {"stall": 2.7, "heal": -0.55}}
    assert M.pick(g) == 1  # k=2 has the most stall but heal fails


def test_heal_exactly_at_limit_does_not_clear():
    g = {0: {"stall": 1.0, "heal": -0.3}, 1: {"stall": 2.0, "heal": -0.5}}
    assert M.pick(g) == 0


def test_none_clears_takes_best_heal():
    g = {0: {"stall": 1.0, "heal": -0.6}, 1: {"stall": 2.0, "heal": -0.7}, 2: {"stall": 2.7, "heal": -0.9}}
    assert M.pick(g) == 0


def test_tie_goes_to_smaller_k():
    g = {0: {"stall": 2.0, "heal": -0.1}, 1: {"stall": 2.0, "heal": -0.2}}
    assert M.pick(g) == 0


def test_candidate_names():
    assert M.cand(1) == "expectimax2-v4?kPly2=2&hitClear=1&horizon=4&hzCap=1"
