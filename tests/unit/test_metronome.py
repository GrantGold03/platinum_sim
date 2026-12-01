"""Feature 035: Metronome appended last for every set with an attack; every other list unchanged (spec FR-008, SC-004; research R6)."""

from __future__ import annotations

import importlib.util
import json
import sys

import pytest

from platsim import pins
from platsim.optimizer import candidates as C

SNAPSHOT = pins.REPO_ROOT / "specs" / "035-h4-metronome" / "evidence" / "candidates-main.json"


def _helper():
    path = pins.REPO_ROOT / "specs" / "035-h4-metronome" / "scripts" / "attribution.py"
    spec = importlib.util.spec_from_file_location("attribution_035", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["attribution_035"] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def led():
    from platsim.availability.ledger import build_ledger
    from platsim.legality.models import LegalityOptions

    return build_ledger().with_options(LegalityOptions())


def test_metronome_last_for_a_set_with_an_attack_only(led):
    chomp = C.extra_item_candidates("SPECIES_GARCHOMP", ("MOVE_EARTHQUAKE", "MOVE_DRAGON_CLAW"), led, 50)
    assert chomp[-1] == "metronome" and chomp.count("metronome") == 1
    rotom = C.extra_item_candidates("SPECIES_ROTOM", ("MOVE_THUNDERBOLT", "MOVE_SHADOW_BALL"), led, 50)
    assert rotom[-2:] == ["choice_specs", "metronome"]
    assert "metronome" not in C.extra_item_candidates("SPECIES_GARCHOMP", ("MOVE_SWORDS_DANCE",), led, 50)


def test_the_snapshot_only_gains_a_trailing_metronome(led):
    A = _helper()
    snap = json.loads(SNAPSHOT.read_text())
    assert len(snap) == 36
    appended = 0
    for key, rec in snap.items():
        recs = A.attribute(rec, A.recompute(rec, led))
        assert all(r["cause"] == "appended" for r in recs), (key, recs)
        appended += len(recs)
    assert appended > 0
