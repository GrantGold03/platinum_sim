"""045: the drain, heal and sleep-set offers and the heal phase of the role check (specs/045-drain-heal-offers; research R1 to
R10; contracts/heal-check.md). No battle is run here."""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path
from types import SimpleNamespace

import pytest

from platsim.availability.ledger import build_ledger
from platsim.legality.models import LegalityOptions
from platsim.optimizer import candidates as C

REPO = Path(__file__).resolve().parents[2]
SUMMARIES = REPO / "tests" / "fixtures" / "heal_offers_off_summaries.json"
B2 = ("garchomp", "infernape", "staraptor", "rotom", "floatzel", "weavile")
CHECK = ("roserade", "blissey", "gliscor", "milotic", "gardevoir", "lucario")
HEAL_MOVES = ("MOVE_LEECH_SEED", "MOVE_INGRAIN", "MOVE_AQUA_RING", "MOVE_WISH")


@cache
def led():
    return build_ledger().with_options(LegalityOptions())


@cache
def team(*names):
    return tuple(C.resolve_species(list(names), led()))


@cache
def mc(name: str, level: int = 55, names=CHECK, heal_offers: bool = True):
    t = team(*names)
    const = next(c for c in t if c == "SPECIES_" + name.upper())
    return C.member_candidates(const, C.variants(const, led())[0], level, led(), team=t, heal_offers=heal_offers)


def spec(name, moves, item=None):
    from platsim.optimizer import resources as R

    return R.MemberSpec("SPECIES_" + name.upper(), "own", tuple(moves), item)


# ------------------------------------------------------------------------------------------------------- the switch-off

def test_switch_off_reproduces_todays_summaries():
    """Contract invariant 1: with heal_offers off the candidates are main's (044a, d1a7f5d) exactly."""
    data = json.loads(SUMMARIES.read_text())
    for key, tkey in (("summaries", "team"), ("check_summaries", "check_team")):
        t = tuple(data[tkey])
        for const, want in data[key].items():
            got = C.member_candidates(const, C.variants(const, led())[0], data["level"], led(), team=t,
                                      heal_offers=False).summary()
            assert json.loads(json.dumps(got, sort_keys=True)) == want, const


def test_switch_off_is_out_of_the_fingerprint():
    from platsim.optimizer.api import OptimizeRequest
    from platsim.optimizer.run import job_fingerprint

    on = job_fingerprint(["SPECIES_GARCHOMP"], OptimizeRequest(species=["garchomp"]))
    off = job_fingerprint(["SPECIES_GARCHOMP"], OptimizeRequest(species=["garchomp"], heal_offers=False))
    assert "heal_offers" not in on and off["heal_offers"] is False


def test_offers_on_leave_every_earlier_list_unchanged():
    """R1, R2: the offers are added after every existing list: with them on, the summary minus the new keys is main's."""
    data = json.loads(SUMMARIES.read_text())
    t = tuple(data["check_team"])
    for const, want in data["check_summaries"].items():
        got = C.member_candidates(const, C.variants(const, led())[0], data["level"], led(), team=t).summary()
        for k in ("heal_moves", "sleep_offer", "best_attacks"):
            got.pop(k)
        assert json.loads(json.dumps(got, sort_keys=True)) == want, const


# ----------------------------------------------------------------------------------------------- R1, R2, R4: the offers

def test_heal_moves_keep_out_of_043s_groups():
    for m in HEAL_MOVES:
        assert C.status_group(m) is None and C.heal_kind(m) == "heal"
    assert C.heal_kind("MOVE_RECOVER") is None and C.is_dream_eater("MOVE_DREAM_EATER")


def test_named_offers():
    """SC-001: Milotic Aqua Ring; Gardevoir Wish (never raised by Big Root); Roserade Leech Seed and Ingrain; Blissey's sleep
    offer (Sing with Dream Eater); Garchomp none; Dream Eater in no pool."""
    br = C.big_root_factor()
    assert br == pytest.approx(1.3)
    assert [m for m, _ in mc("milotic").heal_moves] == ["MOVE_AQUA_RING"]
    assert mc("milotic").heal_moves[0][1] == pytest.approx(4 * br / 16)
    assert mc("gardevoir").heal_moves == [("MOVE_WISH", 0.5)] and not C.big_root_raises("MOVE_WISH")
    assert [m for m, _ in mc("roserade").heal_moves] == ["MOVE_LEECH_SEED", "MOVE_INGRAIN"]
    assert mc("blissey").sleep_offer[0] == "MOVE_SING" and mc("blissey").heal_moves == []
    g = mc("garchomp", names=B2)
    assert g.heal_offers and g.heal_moves == [] and g.sleep_offer is None
    for name in CHECK:
        assert "MOVE_DREAM_EATER" not in mc(name).pool
        assert all(len(mc(name).best_attacks[n]) == n for n in (1, 2, 3))


def test_dream_eater_without_a_sleep_move_is_not_offered():
    """Gardevoir learns Dream Eater by TM85 but Hypnosis only at Lv 60: at Lv 55 no sleep offer; at Lv 100 one."""
    assert "MOVE_DREAM_EATER" in C.legal_moves(C.variants("SPECIES_GARDEVOIR", led())[0], 55, led())
    assert mc("gardevoir").sleep_offer is None
    assert mc("gardevoir", 100).sleep_offer[0] == "MOVE_HYPNOSIS"


def test_leech_seed_is_worth_nothing_against_grass():
    grass = [SimpleNamespace(types=("TYPE_GRASS",), weight=1.0)] * 3
    mixed = grass + [SimpleNamespace(types=("TYPE_WATER",), weight=1.0)]
    assert C.heal_value("MOVE_LEECH_SEED", 1.3, mons=grass) == 0.0
    assert C.heal_value("MOVE_LEECH_SEED", 1.3, mons=mixed) == pytest.approx(0.9 * 4 * (1 / 8 + 1.3 / 8) / 4)


def test_offers_off_with_status_offers_off():
    const = "SPECIES_MILOTIC"
    m = C.member_candidates(const, C.variants(const, led())[0], 55, led(), team=team(*CHECK), status_offers=False)
    assert not m.heal_offers and "heal_moves" not in m.summary()


# ------------------------------------------------------------------------------------------------------ R3: the set rule

def test_set_on_a_member_with_no_status_moves():
    from platsim.optimizer.run import heal_set

    m = mc("milotic")
    hs = heal_set(spec("milotic", m.movesets[0]), m, None, True, 55)
    assert hs["kind"] == "heal" and hs["moves"] == m.best_attacks[3] + ("MOVE_AQUA_RING",)
    b = mc("blissey")
    hs = heal_set(spec("blissey", b.movesets[0]), b, None, True, 55)
    assert hs["kind"] == "sleep" and hs["moves"] == b.best_attacks[2] + ("MOVE_DREAM_EATER", "MOVE_SING")


def test_set_on_top_of_status_moves():
    """Clarify Q1, Q2: status moves kept, the added move exempt from the role bound, at least two attacks."""
    from platsim.optimizer.run import heal_set

    m = mc("milotic")
    hs = heal_set(spec("milotic", ("MOVE_SURF", "MOVE_ICE_BEAM", "MOVE_HYDRO_PUMP", "MOVE_RECOVER")), m, None, True, 55)
    assert hs["moves"] == m.best_attacks[2] + ("MOVE_RECOVER", "MOVE_AQUA_RING")
    hs = heal_set(spec("milotic", ("MOVE_SURF", "MOVE_ICE_BEAM", "MOVE_RECOVER", "MOVE_TOXIC")), m, None, True, 55)
    assert hs == {"result": "skipped: fewer than two attacks"}
    b = mc("blissey")
    hs = heal_set(spec("blissey", ("MOVE_ICE_BEAM", "MOVE_FIRE_BLAST", "MOVE_SING", "MOVE_SOFTBOILED")), b, None, True, 55)
    assert hs["kind"] == "sleep" and hs["added"] == ["MOVE_DREAM_EATER"]
    assert hs["moves"] == b.best_attacks[1] + ("MOVE_DREAM_EATER", "MOVE_SING", "MOVE_SOFTBOILED")


def test_set_under_the_adopted_weather():
    from platsim.optimizer.run import heal_set

    m = mc("milotic")
    hs = heal_set(spec("milotic", m.movesets[0]), m, "rain", True, 55)
    assert hs["moves"] == m.weather_attacks["rain"][3] + ("MOVE_AQUA_RING",)


def test_big_root_value_and_item():
    """R5: Big Root's factor only while it is free; Wish never gets it; the fallback is never Big Root."""
    from platsim.optimizer.run import BIG_ROOT, heal_item, heal_set

    m = mc("milotic")
    s = spec("milotic", m.movesets[0])
    free, taken = heal_set(s, m, None, True, 55), heal_set(s, m, None, False, 55)
    assert free["value"] == pytest.approx(4 * 1.3 / 16) and taken["value"] == pytest.approx(4 / 16)
    t = team(*CHECK)
    assert heal_item(s, free["moves"], True, True, led(), t, 55) == BIG_ROOT
    assert heal_item(s, free["moves"], True, False, led(), t, 55) not in (BIG_ROOT, None)
    g = mc("gardevoir")
    hs = heal_set(spec("gardevoir", g.movesets[0]), g, None, True, 55)
    assert hs["raised"] is False and heal_item(spec("gardevoir", g.movesets[0]), hs["moves"], False, True, led(), t, 55) != BIG_ROOT


# --------------------------------------------------------------------------------------- R6: the heal phase (fake pool)

class _Pool:
    """Clears exactly the teams that carry `token` in their JSON (deterministic, no battle)."""

    def __init__(self, token):
        self.token = token

    @staticmethod
    def norm(x):
        return json.dumps(x).lower().replace(" ", "").replace("_", "")

    def map(self, reqs):
        return [{"ok": True, "cleared": self.token in self.norm(r["team"]), "player_policy": r["player_policy"],
                 "opponent_policy": r["opponent_policy"], "battle_style": r["battle_style"]} for r in reqs]


@cache
def _setup(names=CHECK):
    from platsim.evaluate import worker_team
    from platsim.optimizer import resources as R
    from platsim.optimizer import run as RUN

    L = led()
    t = team(*names)
    levels = [55] * 6

    def wteam(specs, lv):
        r = R.realize(specs, lv, L)
        return None if isinstance(r, R.Refusal) else worker_team(r.team, L)

    built, _ = RUN._build_cands(t, L, 55)
    b0 = RUN._baseline(built, t)
    winner = R.repair(b0, levels, L, RUN._ranked(built, b0))[0]
    return L, t, levels, wteam, built, winner


REQ = SimpleNamespace(player_policy="expectimax2-v4", battle_style="shift")


def _run(winner, field=True, heal=True, token="bigroot"):
    from platsim.optimizer import run as RUN

    L, t, levels, wteam, built, _ = _setup()
    entries, secs = [], []
    out = RUN._role_check(_Pool(token), REQ, "t", winner, levels, built, wteam, wteam(winner, levels), 10, L, t,
                          lambda *a, **k: None, entries, secs, field=field, heal=heal)
    return out, entries, secs


def test_heal_phase_order_big_root_and_records():
    """Contract: members by score, each once; the first Big Root set adopted (the fake pool clears teams holding Big Root);
    later raised sets fall back to another item; phases 1 and 2 first; no wall time in an entry."""
    L, t, levels, wteam, built, winner = _setup()
    out, entries, secs = _run(winner)
    heal = [e for e in entries if e.get("kind") in ("heal", "sleep")]
    assert entries[:len(entries) - len(heal)] == [e for e in entries if e.get("kind") not in ("heal", "sleep")]
    played = [e for e in heal if "result" not in e]
    # the plan's order (scores with Big Root free): Roserade's Leech Seed first; later entries are re-scored without Big Root
    assert winner[played[0]["slot"] - 1].species == "SPECIES_ROSERADE" and "MOVE_LEECH_SEED" in played[0]["moves"]
    assert len({e["slot"] for e in heal}) == len(heal)  # each member once
    first = played[0]
    assert first["big_root"] and first["item"] == "big_root" and first["adopted"] is True
    assert out[first["slot"] - 1].item == "big_root" and tuple(first["moves"]) == out[first["slot"] - 1].moves
    for e in played[1:]:
        assert not e["big_root"] and e["item"] != "big_root"
    assert sum(1 for x in out if x.item == "big_root") == 1
    assert len(secs) == sum("n_paired" in e for e in entries)
    for e in heal:
        assert "seconds" not in e
        if "result" not in e:
            assert {"kind", "moves", "moves_before", "item", "value", "loss", "score", "batches", "looks", "p_value",
                    "verdict", "adopted"} <= set(e)


def test_heal_phase_runs_without_the_field_phase_and_not_when_off():
    L, t, levels, wteam, built, winner = _setup()
    _, entries, _ = _run(winner, field=False)
    assert any(e.get("kind") in ("heal", "sleep") for e in entries)
    assert not any(e.get("kind") in ("weather", "screen") for e in entries)
    out, entries, _ = _run(winner, heal=False)
    assert not any(e.get("kind") in ("heal", "sleep") for e in entries)


def test_member_with_status_moves_is_still_tested_and_tm85_is_one_copy():
    """Clarify Q1: a member holding a status move is tested on top of it; FR-004: a second Dream Eater (TM85) is not
    buildable and is recorded."""
    from platsim.optimizer import resources as R

    L, t, levels, wteam, built, winner = _setup()
    w = list(winner)
    mi = [i for i, s in enumerate(w) if s.species == "SPECIES_MILOTIC"][0]
    ga = [i for i, s in enumerate(w) if s.species == "SPECIES_GARDEVOIR"][0]
    s = w[mi]
    w[mi] = R.MemberSpec(s.species, s.variant, ("MOVE_SURF", "MOVE_ICE_BEAM", "MOVE_HYDRO_PUMP", "MOVE_RECOVER"), s.item,
                         s.ability, s.ability_reason)
    s = w[ga]
    w[ga] = R.MemberSpec(s.species, s.variant, s.moves[:3] + ("MOVE_DREAM_EATER",), s.item, s.ability, s.ability_reason)
    assert wteam(tuple(w), levels) is not None
    _, entries, _ = _run(tuple(w), token="no-such-token")
    heal = {e["slot"]: e for e in entries if e.get("kind") in ("heal", "sleep")}
    assert "MOVE_RECOVER" in heal[mi + 1]["moves"] and "MOVE_AQUA_RING" in heal[mi + 1]["moves"]
    bl = [i for i, s in enumerate(w) if s.species == "SPECIES_BLISSEY"][0]
    assert heal[bl + 1]["kind"] == "sleep" and heal[bl + 1]["result"].startswith("not buildable")


@pytest.mark.parametrize("level", [55, 100])
def test_every_heal_and_sleep_set_is_legal(level):
    """SC-002: each member's best heal or sleep set, with its item, passes realize and the independent validator in its team
    (B2 and the check team)."""
    from platsim.legality.validator import validate
    from platsim.optimizer import resources as R
    from platsim.optimizer import run as RUN

    L = led()
    checked = 0
    for names in (B2, CHECK):
        t = team(*names)
        built, _ = RUN._build_cands(t, L, level)
        b0 = RUN._baseline(built, t)
        winner = R.repair(b0, [level] * 6, L, RUN._ranked(built, b0))[0]
        for slot, s in enumerate(winner):
            hs = RUN.heal_set(s, built[slot][s.variant], None, True, level)
            if "result" in hs:
                continue
            item = RUN.heal_item(s, hs["moves"], hs["raised"], True, L, t, level)
            alt = list(winner)
            alt[slot] = R.MemberSpec(s.species, s.variant, tuple(hs["moves"]), item, s.ability, s.ability_reason)
            r = R.realize(tuple(alt), [level] * 6, L)
            if isinstance(r, R.Refusal):  # a single-copy TM the baseline already holds: the phase records the skip
                continue
            assert validate(r.team, L) == [], (s.species, hs["moves"])
            checked += 1
    assert checked >= 3
