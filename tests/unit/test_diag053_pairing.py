"""053 T005: first_divergence, the pairing behind the diagnosis (positive and negative controls)."""
import importlib.util
from pathlib import Path

_P = Path(__file__).resolve().parents[2] / "specs/053-h4-heal-fix/scripts/diag053.py"
_spec = importlib.util.spec_from_file_location("diag053", _P)
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)


def test_identical_lists_have_no_divergence():
    a = [("cynthia", 1, "move 1"), ("cynthia", 2, "move 2")]
    assert D.first_divergence(a, list(a)) is None
    assert D.first_divergence([], []) is None


def test_planted_change_is_found_at_its_index():
    a = [("aaron", t, "move 1") for t in range(10)]
    for k in (0, 4, 9):
        b = list(a)
        b[k] = ("aaron", k, "switch 2")
        assert D.first_divergence(a, b) == k


def test_shorter_list_diverges_at_its_end():
    a = [("flint", t, "move 1") for t in range(5)]
    assert D.first_divergence(a, a[:3]) == 3
    assert D.first_divergence(a[:3], a) == 3
