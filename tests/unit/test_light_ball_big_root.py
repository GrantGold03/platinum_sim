"""Feature 037: Light Ball (Pikachu, any set) and Big Root (a set with a move it boosts in the game) appended after Black Sludge; every other
list unchanged (spec FR-007, SC-004; research R4)."""

from __future__ import annotations

import importlib.util
import json
import sys

import pytest

from platsim import pins
from platsim.optimizer import candidates as C

SNAPSHOT = pins.REPO_ROOT / "specs" / "037-h5-light-ball-big-root" / "evidence" / "candidates-main.json"


def _helper():
    path = pins.REPO_ROOT / "specs" / "037-h5-light-ball-big-root" / "scripts" / "attribution.py"
    spec = importlib.util.spec_from_file_location("attribution_037", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["attribution_037"] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def led():
    from platsim.availability.ledger import build_ledger
    from platsim.legality.models import LegalityOptions

    return build_ledger().with_options(LegalityOptions())


def test_light_ball_only_for_pikachu_any_set(led):
    assert C.extra_item_candidates("SPECIES_PIKACHU", ("MOVE_THUNDERBOLT", "MOVE_IRON_TAIL"), led, 50)[-1] == "light_ball"
    assert C.extra_item_candidates("SPECIES_PIKACHU", ("MOVE_AGILITY",), led, 50)[-1] == "light_ball"
    for other in ("SPECIES_PICHU", "SPECIES_RAICHU"):
        assert "light_ball" not in C.extra_item_candidates(other, ("MOVE_THUNDERBOLT",), led, 50)


@pytest.mark.parametrize("move", ["MOVE_ABSORB", "MOVE_MEGA_DRAIN", "MOVE_GIGA_DRAIN", "MOVE_LEECH_LIFE", "MOVE_DRAIN_PUNCH",
                                  "MOVE_DREAM_EATER", "MOVE_LEECH_SEED", "MOVE_INGRAIN", "MOVE_AQUA_RING"])
def test_big_root_for_a_set_with_a_move_it_boosts(led, move):
    assert C.extra_item_candidates("SPECIES_ROSERADE", ("MOVE_SLUDGE_BOMB", move), led, 50)[-1] == "big_root"


def test_big_root_not_without_such_a_move_and_after_light_ball(led):
    out = C.extra_item_candidates("SPECIES_ROSERADE", ("MOVE_ENERGY_BALL", "MOVE_SLUDGE_BOMB"), led, 50)
    assert "big_root" not in out and out[-1] == "black_sludge"
    pika = C.extra_item_candidates("SPECIES_PIKACHU", ("MOVE_THUNDERBOLT", "MOVE_DRAIN_PUNCH"), led, 50)
    assert pika[-2:] == ["light_ball", "big_root"]


def test_the_snapshot_only_gains_the_trailing_items(led):
    A = _helper()
    snap = json.loads(SNAPSHOT.read_text())
    assert len(snap) == 36
    gained = {}
    for key, rec in snap.items():
        recs = A.attribute(rec, A.recompute(rec, led))
        assert all(r["cause"] == "appended" for r in recs), (key, recs)
        if recs:
            gained[key] = len(recs)
    print("037 members gaining the items:", gained)
