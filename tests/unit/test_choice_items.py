"""Feature 034: Choice Specs appended last for sets whose strongest attack is special; one choice_item extra set per special
attacker; Choice Band and Choice Scarf only under the post-game items option; every other list unchanged (spec FR-009, FR-014,
FR-015, SC-004, SC-007; research R6, R7)."""

from __future__ import annotations

import dataclasses
import importlib.util
import json
import sys

import pytest

from platsim import pins
from platsim.optimizer import candidates as C

SNAPSHOT = pins.REPO_ROOT / "specs" / "034-h4-choice-items" / "evidence" / "candidates-main.json"
B2 = ["garchomp", "infernape", "staraptor", "rotom", "floatzel", "weavile"]
CHOICE = {"choice_specs", "choice_band", "choice_scarf"}
ROTOM_SET = ("MOVE_THUNDERBOLT", "MOVE_SHADOW_BALL", "MOVE_CHARGE_BEAM", "MOVE_THUNDER_SHOCK")
CHOMP_SET = ("MOVE_EARTHQUAKE", "MOVE_DRAGON_CLAW", "MOVE_STONE_EDGE", "MOVE_AERIAL_ACE")


def _helper():
    path = pins.REPO_ROOT / "specs" / "034-h4-choice-items" / "scripts" / "attribution.py"
    spec = importlib.util.spec_from_file_location("attribution_034", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["attribution_034"] = mod
    spec.loader.exec_module(mod)
    return mod


def _ledger(post_game: bool):
    from platsim.availability.ledger import build_ledger
    from platsim.legality.models import LegalityOptions

    return build_ledger().with_options(LegalityOptions(allow_post_game_items=post_game))


@pytest.fixture(scope="module")
def led():
    return _ledger(False)


@pytest.fixture(scope="module")
def led_post():
    return _ledger(True)


def _no_035(items):
    """035 appends Metronome after the Choice items; these checks ignore it (checked in test_metronome.py)."""
    return [i for i in items if i not in ("metronome", "zoom_lens", "quick_claw", "black_sludge", "light_ball", "big_root")]  # 035, 036


def test_specs_last_for_a_special_set_only(led):
    rotom = _no_035(C.extra_item_candidates("SPECIES_ROTOM", ROTOM_SET, led, 50))
    assert rotom[-1] == "choice_specs" and rotom.count("choice_specs") == 1
    chomp = C.extra_item_candidates("SPECIES_GARCHOMP", CHOMP_SET, led, 50)
    assert not CHOICE & set(chomp)
    assert not CHOICE & set(C.extra_item_candidates("SPECIES_GARCHOMP", ("MOVE_SWORDS_DANCE",), led, 50))


def test_band_and_scarf_only_under_the_post_game_option(led, led_post):
    # positive control on the option: the ledger has copies of Band and Scarf only with it on
    assert C._item_copies(led, "ITEM_CHOICE_BAND") == 0 and C._item_copies(led_post, "ITEM_CHOICE_BAND") != 0
    chomp = _no_035(C.extra_item_candidates("SPECIES_GARCHOMP", CHOMP_SET, led_post, 50))
    assert chomp[-2:] == ["choice_band", "choice_scarf"]
    rotom = _no_035(C.extra_item_candidates("SPECIES_ROTOM", ROTOM_SET, led_post, 50))
    assert rotom[-2:] == ["choice_specs", "choice_scarf"] and "choice_band" not in rotom
    assert not CHOICE & set(C.extra_item_candidates("SPECIES_GARCHOMP", ("MOVE_SWORDS_DANCE",), led_post, 50))


def test_the_specs_extra_set_for_rotom_and_none_for_a_physical_attacker(led):
    consts = C.resolve_species(B2, led)
    by = {c: C.member_candidates(c, C.variants(c, led)[0], 48, led, team=tuple(consts)) for c in consts}
    rotom = by["SPECIES_ROTOM"]
    sets = [ms for ms, kind in rotom.extra_kind.items() if kind == "choice_item"]
    reason = (getattr(rotom, "dropped_extras", None) or {}).get("choice_item")
    assert len(sets) == 1 or reason, (sets, reason)
    for ms in sets:
        assert all(C.load_moves()[m].category == "CLASS_SPECIAL" for m in ms)
        assert rotom.item_extras[ms] == "choice_specs" and rotom.items[ms][0] == "choice_specs"
    chomp = by["SPECIES_GARCHOMP"]
    assert not [ms for ms, kind in chomp.extra_kind.items() if kind == "choice_item"]


def test_no_choice_band_or_scarf_by_default_and_the_snapshot_only_gains_specs(led):
    A = _helper()
    snap = json.loads(SNAPSHOT.read_text())
    assert len(snap) == 36
    appended = 0
    for key, rec in snap.items():
        mc = A.recompute(rec, led)
        for items in list(mc.items_extra.values()) + list(mc.items.values()):
            assert not {"choice_band", "choice_scarf"} & set(i for i in items if i), key
        mc = dataclasses.replace(mc, items_extra={k: _no_035(v) for k, v in mc.items_extra.items()})  # 035 checked in its own test
        recs = A.attribute(rec, mc)
        assert all(r["cause"] in ("appended", "appended_extra") for r in recs), (key, recs)
        appended += sum(1 for r in recs if r["cause"] == "appended")
    assert appended > 0
