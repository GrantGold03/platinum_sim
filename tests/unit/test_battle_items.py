"""Feature 036: Zoom Lens, Quick Claw and Black Sludge appended after Metronome by their rules; every other list unchanged (spec FR-008,
SC-004; research R5)."""

from __future__ import annotations

import dataclasses
import importlib.util
import json
import sys

import pytest

from platsim import pins
from platsim.optimizer import candidates as C

SNAPSHOT = pins.REPO_ROOT / "specs" / "036-h5-battle-items" / "evidence" / "candidates-main.json"


def _helper():
    path = pins.REPO_ROOT / "specs" / "036-h5-battle-items" / "scripts" / "attribution.py"
    spec = importlib.util.spec_from_file_location("attribution_036", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["attribution_036"] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def led():
    from platsim.availability.ledger import build_ledger
    from platsim.legality.models import LegalityOptions

    return build_ledger().with_options(LegalityOptions())


def test_zoom_lens_only_with_a_missable_attack_quick_claw_with_any_attack(led):
    miss = C.extra_item_candidates("SPECIES_GARCHOMP", ("MOVE_EARTHQUAKE", "MOVE_STONE_EDGE"), led, 50)
    assert miss[-2:] == ["zoom_lens", "quick_claw"]
    sure = C.extra_item_candidates("SPECIES_GARCHOMP", ("MOVE_EARTHQUAKE", "MOVE_DRAGON_CLAW"), led, 50)
    assert sure[-1] == "quick_claw" and "zoom_lens" not in sure
    none = C.extra_item_candidates("SPECIES_GARCHOMP", ("MOVE_SWORDS_DANCE",), led, 50)
    assert not {"zoom_lens", "quick_claw", "black_sludge"} & set(none)


def test_black_sludge_only_for_a_poison_type_any_set(led):
    rose = C.extra_item_candidates("SPECIES_ROSERADE", ("MOVE_ENERGY_BALL", "MOVE_SLUDGE_BOMB"), led, 50)
    assert rose[-1] == "black_sludge"
    assert C.extra_item_candidates("SPECIES_ROSERADE", ("MOVE_SWORDS_DANCE",), led, 50)[-1] == "black_sludge"
    assert "black_sludge" not in C.extra_item_candidates("SPECIES_GARCHOMP", ("MOVE_EARTHQUAKE",), led, 50)


def test_the_snapshot_only_gains_the_trailing_h5_items(led):
    A = _helper()
    snap = json.loads(SNAPSHOT.read_text())
    assert len(snap) == 36
    appended = 0
    for key, rec in snap.items():
        mc = A.recompute(rec, led)
        mc = dataclasses.replace(mc, items_extra={k: [i for i in v if i not in ("light_ball", "big_root")]
                                                  for k, v in mc.items_extra.items()})  # 037, checked in its own test
        recs = A.attribute(rec, mc)
        assert all(r["cause"] == "appended" for r in recs), (key, recs)
        appended += len(recs)
    assert appended > 0
