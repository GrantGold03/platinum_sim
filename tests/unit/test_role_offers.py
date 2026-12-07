"""043: roles, role-based status-move offers and the role check (specs/043-role-status-offers; research R1 to R8;
contracts/role-check.md). No battle is run here."""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path

import pytest

from platsim.availability.ledger import build_ledger
from platsim.decomp.moves import load_moves
from platsim.legality import movesources as MS
from platsim.legality.models import LegalityOptions
from platsim.optimizer import candidates as C

REPO = Path(__file__).resolve().parents[2]
FIXTURE = REPO / "tests" / "fixtures" / "role_offers_off_summaries.json"


@cache
def led():
    return build_ledger().with_options(LegalityOptions())


@cache
def team(*names):
    return tuple(C.resolve_species(list(names), led()))


CHECK = ("garchomp", "blissey", "gliscor", "milotic", "gardevoir", "lucario")


@cache
def mc(name: str, level: int = 55, names=CHECK, status_offers: bool = True):
    t = team(*names)
    const = next(c for c in t if c == "SPECIES_" + name.upper())
    v = C.variants(const, led())[0]
    return C.member_candidates(const, v, level, led(), team=t, status_offers=status_offers)


def status_moves(moves):
    return [m for m in moves if C.status_group(m) is not None]


def attacks(moves):
    return [m for m in moves if C.status_group(m) is None]


# ---------------------------------------------------------------------------------------------------------------- R2 roles

@pytest.mark.parametrize("name,role", [
    ("GARCHOMP", "attacker"), ("INFERNAPE", "attacker"), ("WEAVILE", "attacker"), ("ROTOM", "attacker"),
    ("GLISCOR", "bulky"), ("MILOTIC", "bulky"), ("SNORLAX", "bulky"),
    ("BLISSEY", "support"), ("UMBREON", "support"),
])
def test_role_rule(name, role):
    assert C.role_of("SPECIES_" + name)["role"] == role


@pytest.mark.parametrize("name,ability", [("AZUMARILL", "ABILITY_HUGE_POWER"), ("MEDICHAM", "ABILITY_PURE_POWER")])
def test_doubled_attack_makes_an_attacker(name, ability):
    r = C.role_of("SPECIES_" + name)
    assert r["role"] == "attacker" and r["doubled_by"] == ability


def test_role_split_over_final_stage_legal_species():
    """Research R2 / the spec Overview: 51 / 23 / 14 over the 88 final-stage species legal before the Champion."""
    bc = MS.by_constant()
    allowed = [c for c in bc if c.startswith("SPECIES_") and c != "SPECIES_NONE" and C.unavailable_reason(c, led()) is None]
    has_evo = {p for _, lst in MS._preds().items() for p, _ in lst}
    final = [c for c in allowed if c not in has_evo]
    counts = {}
    for c in final:
        r = C.role_of(c)["role"]
        counts[r] = counts.get(r, 0) + 1
    assert len(final) == 88
    assert counts == {"attacker": 51, "bulky": 23, "support": 14}


# ---------------------------------------------------------------------------------------------------------------- R1 groups

def test_groups_of_known_moves():
    g = C.status_group
    assert g("MOVE_SWORDS_DANCE") == "setup" and g("MOVE_DRAGON_DANCE") == "setup" and g("MOVE_BELLY_DRUM") == "setup"
    assert g("MOVE_TOXIC") == "inflict" and g("MOVE_YAWN") == "inflict" and g("MOVE_THUNDER_WAVE") == "inflict"
    assert g("MOVE_SOFTBOILED") == "heal" and g("MOVE_ROOST") == "heal" and g("MOVE_REST") == "heal" and g("MOVE_MOONLIGHT") == "heal"
    assert g("MOVE_PROTECT") == "protect" and g("MOVE_DETECT") == "protect"
    assert g("MOVE_STEALTH_ROCK") == "rocks" and g("MOVE_TOXIC_SPIKES") == "tspikes"
    assert g("MOVE_SCREECH") == "drop2" and g("MOVE_CHARM") == "drop2" and g("MOVE_SCARY_FACE") == "drop2"


@pytest.mark.parametrize("move", [
    "MOVE_ROAR", "MOVE_WHIRLWIND",  # the 042 condition
    "MOVE_GROWL", "MOVE_LEER", "MOVE_TAIL_WHIP", "MOVE_STRING_SHOT", "MOVE_SAND_ATTACK",  # one-stage drops (owner)
    "MOVE_LEECH_SEED", "MOVE_INGRAIN", "MOVE_AQUA_RING", "MOVE_WISH", "MOVE_DREAM_EATER",  # 044
    "MOVE_RAIN_DANCE", "MOVE_SUNNY_DAY", "MOVE_SANDSTORM", "MOVE_HAIL", "MOVE_REFLECT", "MOVE_LIGHT_SCREEN",  # 044
    "MOVE_SPIKES", "MOVE_TAUNT", "MOVE_SUBSTITUTE", "MOVE_BATON_PASS", "MOVE_CONFUSE_RAY", "MOVE_ATTRACT",  # no effect in the player
    "MOVE_EARTHQUAKE",  # an attack
])
def test_not_offered(move):
    assert C.status_group(move) is None


def test_post_game_tms_with_a_positive_control():
    """TM73 (Thunder Wave) and TM04 (Calm Mind) are Battle Frontier items: Luxray and Espeon cannot learn them before the
    Champion, while Raichu (through Pichu) and Gardevoir (through Kirlia) can by level-up: the lookup is not broken."""
    assert MS.sources("SPECIES_RAICHU", "MOVE_THUNDER_WAVE", 100, led())
    assert MS.sources("SPECIES_GARDEVOIR", "MOVE_CALM_MIND", 100, led())
    assert not MS.sources("SPECIES_LUXRAY", "MOVE_THUNDER_WAVE", 100, led())
    assert not MS.sources("SPECIES_ESPEON", "MOVE_CALM_MIND", 100, led())


# ---------------------------------------------------------------------------------------------------------------- R3 values

def test_no_league_mon_has_magic_guard_and_the_clearers_are_found():
    mons = C._league_mons()
    assert len(mons) == 26
    assert not any(o.ability == "ABILITY_MAGIC_GUARD" for o in mons)
    clearers = {(o.trainer, o.species) for o in mons if C._grounded(o) and "TYPE_POISON" in o.types}
    assert clearers == {("elite_four_aaron", "SPECIES_DRAPION"), ("champion_cynthia", "SPECIES_ROSERADE")}


def test_stealth_rock_value_is_the_hand_sum():
    want = sum(o.weight * min(0.5, C.type_mult("TYPE_ROCK", o.types) / 8) for o in C._league_mons())
    assert C.status_value("SPECIES_BLISSEY", "MOVE_STEALTH_ROCK") == pytest.approx(want)
    yanmega = next(o for o in C._league_mons() if o.species == "SPECIES_YANMEGA")
    assert min(0.5, C.type_mult("TYPE_ROCK", yanmega.types) / 8) == 0.5


def test_toxic_beats_sing_for_blissey_and_immunities_score_zero():
    assert C.status_value("SPECIES_BLISSEY", "MOVE_TOXIC") > C.status_value("SPECIES_BLISSEY", "MOVE_SING")
    scizor = next(o for o in C._league_mons() if o.species == "SPECIES_SCIZOR")
    bronzong = next(o for o in C._league_mons() if o.species == "SPECIES_BRONZONG")
    gliscor = next(o for o in C._league_mons() if o.species == "SPECIES_GLISCOR")
    assert not C._can_inflict(scizor, "MOVE_TOXIC", "tox") and not C._can_inflict(bronzong, "MOVE_TOXIC", "tox")
    assert not C._can_inflict(gliscor, "MOVE_THUNDER_WAVE", "par")


def test_toxic_spikes_halved_where_a_poison_type_clears_them():
    v = C.status_value("SPECIES_ROSERADE", "MOVE_TOXIC_SPIKES")
    assert v > 0
    full = 0.0
    for o in C._league_mons():
        if C._grounded(o) and not set(o.types) & {"TYPE_POISON", "TYPE_STEEL"} and o.ability != "ABILITY_IMMUNITY":
            full += o.weight * (0.08 + C.STATUS_RESIDUAL["psn"])
    assert v < full


# ---------------------------------------------------------------------------------------------------------------- R4 role sets

def test_garchomp_sets_have_at_most_one_status_move_and_the_first_is_the_setup_set():
    m = mc("garchomp")
    assert m.role["role"] == "attacker"
    assert m.role_sets and m.role_sets[0].moves == m.setup_moveset
    for rs in m.role_sets:
        assert len(status_moves(rs.moves)) <= 1 and len(attacks(rs.moves)) >= 3


def test_blissey_first_support_set_is_the_owners_example():
    m = mc("blissey")
    assert m.role["role"] == "support"
    assert set(m.role_sets[0].moves) == {"MOVE_SOFTBOILED", "MOVE_TOXIC", "MOVE_PROTECT", "MOVE_STEALTH_ROCK"}


def test_bulky_sets_have_at_most_two_status_moves():
    m = mc("gliscor")
    assert m.role["role"] == "bulky" and m.role_sets
    for rs in m.role_sets:
        assert len(status_moves(rs.moves)) <= 2


@pytest.mark.parametrize("name", CHECK)
def test_role_set_invariants(name):
    m = mc(name)
    bound = C.ROLE_MAX_STATUS[m.role["role"]]
    seen = set()
    assert len(m.role_sets) <= C.ROLE_KEEP
    for rs in m.role_sets:
        st = frozenset(status_moves(rs.moves))
        assert 1 <= len(st) <= bound
        assert st not in seen  # sets of a member differ in at least one status move
        seen.add(st)
        assert len(rs.moves) <= 4 and len(set(rs.moves)) == len(rs.moves)
        for mv in rs.moves:
            assert any(MS.sources(m.species, mv, m.ref_level, led(), o) for o in m.variant.options(led())), mv


def test_pre_evolution_move_in_a_role_set():
    names = ("roserade", "blissey", "gliscor", "milotic", "gardevoir", "lucario")
    m = mc("roserade", 55, names)
    sets_with = [rs for rs in m.role_sets if "MOVE_TOXIC_SPIKES" in rs.moves]
    assert sets_with
    kinds = {c.source_kind for c in MS.sources(m.species, "MOVE_TOXIC_SPIKES", 55, led())}
    assert "pre_evo_level_up" in kinds


def test_species_without_offered_status_moves_gets_none():
    """A member whose legal list holds no offered status move gets no role set (Unown learns only Hidden Power)."""
    t = team("unown", "blissey", "gliscor", "milotic", "gardevoir", "lucario")
    v = C.variants("SPECIES_UNOWN", led())[0]
    m = C.member_candidates("SPECIES_UNOWN", v, 55, led(), team=t)
    assert m.role_sets == [] and m.role_reason


# ---------------------------------------------------------------------------------------------------------------- R8 switch-off

def test_switch_off_reproduces_todays_summaries():
    d = json.loads(FIXTURE.read_text())
    t = tuple(d["team"])
    for const, want in d["summaries"].items():
        v = C.variants(const, led())[0]
        got = C.member_candidates(const, v, d["level"], led(), team=t, status_offers=False).summary()
        assert json.loads(json.dumps(got, sort_keys=True)) == want, const


def test_switch_on_adds_role_keys():
    s = mc("blissey").summary()
    assert s["role"]["role"] == "support" and s["role_sets"] and "status_values" in s


# ---------------------------------------------------------------------------------------------------------------- R6, R7 role check

def test_sequential_verdict():
    from platsim.optimizer.run import sequential_verdict as v
    assert v(9, 1, 1) == "adopt"          # p ~0.021, ahead
    assert v(3, 3, 1) == "stop"           # not ahead
    assert v(0, 0, 1) == "stop"           # identical outcomes
    assert v(2, 5, 1) == "stop"           # behind
    assert v(6, 2, 1) == "continue"       # p ~0.29
    assert v(6, 2, 4) == "stop"           # four batches at most
    assert v(5, 1, 1) == "continue"       # p ~0.22
    assert v(4, 3, 1) == "stop"           # p 1.0 >= 0.5


def test_role_set_item_rule():
    from platsim.optimizer.run import role_set_item
    t = team(*CHECK)
    stall = ("MOVE_SOFTBOILED", "MOVE_TOXIC", "MOVE_PROTECT", "MOVE_STEALTH_ROCK")
    assert role_set_item("SPECIES_BLISSEY", stall, "sitrus_berry", led(), t, 55) == "sitrus_berry"
    first = C.held_item_candidates("SPECIES_BLISSEY", stall, led(), t, 55)[0]
    assert role_set_item("SPECIES_BLISSEY", stall, "nevermeltice", led(), t, 55) == first  # an Ice booster, no Ice move left
    ice = ("MOVE_ICE_BEAM", "MOVE_SOFTBOILED", "MOVE_TOXIC", "MOVE_PROTECT")
    assert role_set_item("SPECIES_BLISSEY", ice, "nevermeltice", led(), t, 55) == "nevermeltice"
    assert role_set_item("SPECIES_BLISSEY", ice, "choice_specs", led(), t, 55) != "choice_specs"


def test_paired_start_offsets_the_seeds():
    from platsim.optimizer import run as RUN
    from platsim.sim.seeds import derive_seed

    class FakePool:
        def __init__(self):
            self.seeds = []

        def map(self, reqs):
            self.seeds += [r["seed"] for r in reqs]
            return [{"ok": True, "cleared": True, "player_policy": r["player_policy"],
                     "opponent_policy": r["opponent_policy"], "battle_style": r["battle_style"]} for r in reqs]

    p = FakePool()
    RUN._paired(p, [], "m|setup", 3, "expectimax2-v4", "shift", start=100)
    assert p.seeds == [derive_seed("m|setup", i, 0) for i in (100, 101, 102)]
    p2 = FakePool()
    RUN._paired(p2, [], "m|setup", 3, "expectimax2-v4", "shift")
    assert p2.seeds == [derive_seed("m|setup", i, 0) for i in (0, 1, 2)]


def test_role_check_copy_limit_skips_the_second_stealth_rock():
    """FR-006 / research R5: Garchomp adopts its Stealth Rock set (TM76, one copy); Blissey's Stealth Rock set is then not
    buildable, is recorded as skipped and is not counted, and Blissey's next set is tested. The fake pool clears exactly the
    teams carrying Stealth Rock, so the first such set is adopted."""
    from types import SimpleNamespace

    from platsim.evaluate import worker_team
    from platsim.optimizer import resources as R
    from platsim.optimizer import run as RUN

    t = team(*CHECK)
    L = led()
    levels = [55] * 6

    class FakePool:
        def map(self, reqs):
            return [{"ok": True, "cleared": "stealth" in json.dumps(r["team"]).lower(), "player_policy": r["player_policy"],
                     "opponent_policy": r["opponent_policy"], "battle_style": r["battle_style"]} for r in reqs]

    def wteam(specs, lv):
        r = R.realize(specs, lv, L)
        return None if isinstance(r, R.Refusal) else worker_team(r.team, L)

    built, _ = RUN._build_cands(t, L, 55)
    b0 = RUN._baseline(built, t)
    winner = R.repair(b0, levels, L, RUN._ranked(built, b0))[0]
    assert wteam(winner, levels) is not None
    base = {c: built[i][winner[i].variant] for i, c in enumerate(t)}
    chomp_sr = tuple(winner[0].moves[:3]) + ("MOVE_STEALTH_ROCK",)
    bliss = base["SPECIES_BLISSEY"].role_sets
    assert "MOVE_STEALTH_ROCK" in bliss[0].moves and "MOVE_STEALTH_ROCK" not in bliss[1].moves
    cands = [{} for _ in t]
    cands[0] = {winner[0].variant: SimpleNamespace(role={"role": "attacker"},
                                                    role_sets=[C.RoleSet("utility", chomp_sr, (("utility", "MOVE_STEALTH_ROCK"),))])}
    cands[1] = {winner[1].variant: SimpleNamespace(role={"role": "support"}, role_sets=bliss[:2])}
    req = SimpleNamespace(player_policy="expectimax2-v4", battle_style="shift")
    entries, secs = [], []
    out = RUN._role_check(FakePool(), req, "t", winner, levels, cands, wteam, wteam(winner, levels), 10, L, t,
                          lambda *a, **k: None, entries, secs)
    assert out[0].moves == chomp_sr and entries[0]["adopted"] is True and entries[0]["batches"] == 1
    assert entries[1]["slot"] == 2 and "not buildable" in entries[1]["result"]
    assert entries[2]["slot"] == 2 and entries[2]["moves"] == list(bliss[1].moves) and "n_paired" in entries[2]


# ---------------------------------------------------------------------------------------------------------------- R9 report

def test_report_role_column_and_json_round_trip(tmp_path):
    import csv

    from platsim.report.csv_report import TEAM_HEADERS, write_csv
    from platsim.report.json_report import EvaluationReport

    rep = EvaluationReport.from_json((REPO / "tests" / "fixtures" / "web_final_defaults" / "result.json").read_text())
    assert rep.member_roles is None and "member_roles" not in rep.to_dict()  # off / older files: unchanged
    write_csv(rep, tmp_path / "off.csv")
    assert next(csv.reader((tmp_path / "off.csv").open())) == TEAM_HEADERS
    rep.member_roles = ["attacker", "support", "bulky", "attacker", "attacker", "attacker"][: len(rep.team.builds)]
    back = EvaluationReport.from_json(rep.to_json())
    assert back.member_roles == rep.member_roles
    write_csv(rep, tmp_path / "on.csv")
    rows = list(csv.reader((tmp_path / "on.csv").open()))
    assert rows[0][:3] == ["Slot", "Species", "Role"] and rows[1][2] == "attacker"
    assert all(len(r) == len(rows[0]) for r in rows)
