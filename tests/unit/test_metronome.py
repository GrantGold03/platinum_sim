"""Feature 035: Metronome appended last for every set with an attack; every other list unchanged (spec FR-008, SC-004; research R6)."""

from __future__ import annotations

import dataclasses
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


def _no_036(items):
    """036 appends Zoom Lens, Quick Claw and Black Sludge after Metronome; these checks ignore them (checked in test_battle_items.py)."""
    return [i for i in items if i not in ("zoom_lens", "quick_claw", "black_sludge", "light_ball", "big_root")]


def test_metronome_last_for_a_set_with_an_attack_only(led):
    chomp = _no_036(C.extra_item_candidates("SPECIES_GARCHOMP", ("MOVE_EARTHQUAKE", "MOVE_DRAGON_CLAW"), led, 50))
    assert chomp[-1] == "metronome" and chomp.count("metronome") == 1
    rotom = _no_036(C.extra_item_candidates("SPECIES_ROTOM", ("MOVE_THUNDERBOLT", "MOVE_SHADOW_BALL"), led, 50))
    assert rotom[-2:] == ["choice_specs", "metronome"]
    assert "metronome" not in C.extra_item_candidates("SPECIES_GARCHOMP", ("MOVE_SWORDS_DANCE",), led, 50)


def test_the_snapshot_only_gains_a_trailing_metronome(led):
    A = _helper()
    snap = json.loads(SNAPSHOT.read_text())
    assert len(snap) == 36
    appended = 0
    for key, rec in snap.items():
        mc = A.recompute(rec, led)
        mc = dataclasses.replace(mc, items_extra={k: _no_036(v) for k, v in mc.items_extra.items()})  # 036 checked in its own test
        recs = A.attribute(rec, mc)
        assert all(r["cause"] == "appended" for r in recs), (key, recs)
        appended += len(recs)
    assert appended > 0
