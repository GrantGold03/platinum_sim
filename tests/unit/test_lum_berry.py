"""Feature 033: Lum Berry offered last to every member a League status move the battle player models can affect; no
single-status berry offered; every other list unchanged (spec FR-007, SC-004; research R4, R5)."""

from __future__ import annotations

import dataclasses
import importlib.util
import json
import sys

import pytest

from platsim import pins
from platsim.legality import movesources as MS
from platsim.optimizer import candidates as C

SNAPSHOT = pins.REPO_ROOT / "specs" / "033-h4-lum-berry" / "evidence" / "candidates-main.json"
SINGLE_STATUS = {"cheri_berry", "chesto_berry", "pecha_berry", "rawst_berry", "aspear_berry", "persim_berry"}


def _helper():
    path = pins.REPO_ROOT / "specs" / "033-h4-lum-berry" / "scripts" / "attribution.py"
    spec = importlib.util.spec_from_file_location("attribution_033", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["attribution_033"] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def led():
    from platsim.availability.ledger import build_ledger
    from platsim.legality.models import LegalityOptions

    return build_ledger().with_options(LegalityOptions())


def test_league_status_moves_reader():
    # positive control on the reader: the three League status moves counted on 2026-11-30 from the stored parties
    assert C.league_status_moves() == (("MOVE_TOXIC", "tox"), ("MOVE_WILL_O_WISP", "brn"), ("MOVE_YAWN", "slp"))


def test_lum_appended_last_whatever_the_set(led):
    with_attack = C.extra_item_candidates("SPECIES_GARCHOMP", ("MOVE_EARTHQUAKE", "MOVE_DRAGON_CLAW"), led)
    no_attack = C.extra_item_candidates("SPECIES_GARCHOMP", ("MOVE_SWORDS_DANCE", "MOVE_PROTECT"), led)
    assert [i for i in with_attack if i not in ("metronome", "zoom_lens", "quick_claw", "black_sludge", "light_ball", "big_root")][-1] == "lum_berry" and with_attack.count("lum_berry") == 1  # 035 Metronome after it
    assert no_attack == ["lum_berry"]


def test_not_offered_to_a_member_immune_to_every_league_status(monkeypatch):
    real = MS.by_constant()
    me = real["SPECIES_INFERNAPE"]
    # a constructed Fire/Steel member whose only ability is Insomnia: immune to burn, bad poison and Yawn's sleep
    fake = dataclasses.replace(me, types=["TYPE_FIRE", "TYPE_STEEL"], abilities=["ABILITY_INSOMNIA", None])
    monkeypatch.setattr(MS, "by_constant", lambda: {**real, "SPECIES_INFERNAPE": fake})
    assert not C.lum_offered("SPECIES_INFERNAPE")
    # one ability that is not immune is enough to offer it
    fake2 = dataclasses.replace(fake, abilities=["ABILITY_INSOMNIA", "ABILITY_BLAZE"])
    monkeypatch.setattr(MS, "by_constant", lambda: {**real, "SPECIES_INFERNAPE": fake2})
    assert C.lum_offered("SPECIES_INFERNAPE")


def test_type_immunities_per_status():
    real = MS.by_constant()
    assert C.lum_offered("SPECIES_INFERNAPE")  # Fire: no burn, but Toxic and Yawn land
    assert C.lum_offered("SPECIES_BRONZONG")   # Steel: no poison, but burn and sleep land
    assert all(C.lum_offered(c) for c in ("SPECIES_GARCHOMP", "SPECIES_ROTOM", "SPECIES_WEAVILE"))
    assert real["SPECIES_GARCHOMP"]  # the table is the real one


def _without_034(mc):
    """034 appends Choice Specs and adds choice_item extra sets; this feature's snapshot check ignores them."""
    keep = [ms for ms in mc.movesets if mc.extra_kind.get(ms) != "choice_item"]
    dropped = len(mc.movesets) - len(keep)
    return dataclasses.replace(
        mc, movesets=keep, extras=mc.extras - dropped,
        item_extras={k: v for k, v in mc.item_extras.items() if k in keep},
        extra_kind={k: v for k, v in mc.extra_kind.items() if k in keep},
        extras_by_kind={k: v for k, v in mc.extras_by_kind.items() if k != "choice_item"},
        items_extra={k: [i for i in v if i not in ("choice_specs", "metronome", "zoom_lens", "quick_claw", "black_sludge", "light_ball", "big_root")] for k, v in mc.items_extra.items()})  # 034, 035


def test_snapshot_only_gains_a_trailing_lum_and_no_single_status_berry(led):
    A = _helper()
    snap = json.loads(SNAPSHOT.read_text())
    assert len(snap) == 36
    diff = {k: A.attribute(rec, _without_034(A.recompute(rec, led))) for k, rec in snap.items()}  # 034 checked in its own test
    defects = {k: [r for r in v if r["cause"] == "defect"] for k, v in diff.items()}
    assert all(not v for v in defects.values()), {k: v for k, v in defects.items() if v}
    appended = sum(1 for v in diff.values() for r in v if r["cause"] == "appended")
    assert appended > 0
    for rec in snap.values():
        mc = A.recompute(rec, led)
        for items in list(mc.items_extra.values()) + list(mc.items.values()):
            assert not SINGLE_STATUS & set(i for i in items if i)
