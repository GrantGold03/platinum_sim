"""044a: the field-effect offers and the field phase of the role check (specs/044-field-effect-offers; research R1 to R10;
contracts/field-check.md). No battle is run here."""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path
from types import SimpleNamespace

import pytest

from platsim.availability.ledger import build_ledger
from platsim.decomp.moves import load_moves
from platsim.legality import movesources as MS
from platsim.legality.models import LegalityOptions
from platsim.optimizer import candidates as C

REPO = Path(__file__).resolve().parents[2]
SUMMARIES = REPO / "tests" / "fixtures" / "field_offers_off_summaries.json"
VALUES = REPO / "tests" / "fixtures" / "move_values_main.json"
B2 = ("garchomp", "infernape", "staraptor", "rotom", "floatzel", "weavile")
CHECK = ("roserade", "blissey", "gliscor", "milotic", "gardevoir", "lucario")


@cache
def led():
    return build_ledger().with_options(LegalityOptions())


@cache
def team(*names):
    return tuple(C.resolve_species(list(names), led()))


@cache
def mc(name: str, level: int = 55, names=B2, field_offers: bool = True):
    t = team(*names)
    const = next(c for c in t if c == "SPECIES_" + name.upper())
    v = C.variants(const, led())[0]
    return C.member_candidates(const, v, level, led(), team=t, field_offers=field_offers)


def _val(const, move, level=55, **kw):
    return C.move_value(const, move, level, **kw)


# ------------------------------------------------------------------------------------------------------- the switch-off

def test_switch_off_reproduces_todays_summaries():
    """Contract invariant 1: with field_offers off the candidates are 043's (main d135027) exactly (045: with its heal offers
    off too; they are a separate switch)."""
    data = json.loads(SUMMARIES.read_text())
    t = tuple(data["team"])
    for const, want in data["summaries"].items():
        v = C.variants(const, led())[0]
        got = C.member_candidates(const, v, data["level"], led(), team=t, field_offers=False,
                                  heal_offers=False).summary()
        assert json.loads(json.dumps(got, sort_keys=True)) == want, const
    t = tuple(data["check_team"])
    for const, want in data["check_summaries"].items():
        got = C.member_candidates(const, C.variants(const, led())[0], data["level"], led(), team=t, field_offers=False,
                                  heal_offers=False).summary()
        assert json.loads(json.dumps(got, sort_keys=True)) == want, const


def test_switch_off_is_out_of_the_fingerprint():
    from platsim.optimizer.api import OptimizeRequest
    from platsim.optimizer.run import job_fingerprint

    on = job_fingerprint(["SPECIES_GARCHOMP"], OptimizeRequest(species=["garchomp"]))
    off = job_fingerprint(["SPECIES_GARCHOMP"], OptimizeRequest(species=["garchomp"], field_offers=False))
    assert "field_offers" not in on and off["field_offers"] is False


# ------------------------------------------------------------------------------------------------- R2 the valuation

def test_no_weather_is_bit_identical_to_main():
    """R2 switch-off: move_value(weather=None) equals main's values for every attack of the standing teams' species."""
    data = json.loads(VALUES.read_text())
    for key, want in data["values"].items():
        const, move = key.split("|")
        assert C.move_value(const, move, data["level"]) == want, key


def test_rain_and_sun_scale_water_and_fire():
    f = "SPECIES_FLOATZEL"
    for m in ("MOVE_WATERFALL",):
        base, rain, sun = _val(f, m), _val(f, m, weather="rain"), _val(f, m, weather="sun")
        assert all(r == pytest.approx(1.5 * b) for r, b in zip(rain, base))
        assert all(s == pytest.approx(0.5 * b) for s, b in zip(sun, base))
    i = "SPECIES_INFERNAPE"
    base, rain = _val(i, "MOVE_FLAMETHROWER"), _val(i, "MOVE_FLAMETHROWER", weather="rain")
    assert all(r == pytest.approx(0.5 * b) for r, b in zip(rain, base))


def test_thunder_blizzard_and_solar_beam():
    r = "SPECIES_ROTOM"
    base, rain, sun = _val(r, "MOVE_THUNDER"), _val(r, "MOVE_THUNDER", weather="rain"), _val(r, "MOVE_THUNDER", weather="sun")
    assert all(x == pytest.approx(b / 0.7) for x, b in zip(rain, base))
    assert all(x == pytest.approx(b * 0.5 / 0.7) for x, b in zip(sun, base))
    w = "SPECIES_WEAVILE"
    base, hail = _val(w, "MOVE_BLIZZARD"), _val(w, "MOVE_BLIZZARD", weather="hail")
    assert all(x == pytest.approx(b / 0.7) for x, b in zip(hail, base))
    s = "SPECIES_ROSERADE"
    base = _val(s, "MOVE_SOLAR_BEAM")
    assert all(x == pytest.approx(2 * b) for x, b in zip(_val(s, "MOVE_SOLAR_BEAM", weather="sun"), base))
    rock = [("TYPE_ROCK" in o.types) for o in C.league_opponents()]
    for wx in ("rain", "sand", "hail"):
        for x, b, r in zip(_val(s, "MOVE_SOLAR_BEAM", weather=wx), base, rock):
            assert x == pytest.approx(0.5 * b * (2 / 3 if wx == "sand" and r else 1.0))  # sand: also a Rock type's Sp. Def.


def test_sand_raises_rock_types_special_defence_only():
    opps = C.league_opponents()
    rock = [i for i, o in enumerate(opps) if "TYPE_ROCK" in o.types]
    assert rock, "the League has Rock types (positive control)"
    r = "SPECIES_ROTOM"
    base, sand = _val(r, "MOVE_THUNDERBOLT"), _val(r, "MOVE_THUNDERBOLT", weather="sand")
    for i, (x, b) in enumerate(zip(sand, base)):
        assert x == pytest.approx(b * (2 / 3 if i in rock else 1.0))
    g = "SPECIES_GARCHOMP"
    assert _val(g, "MOVE_EARTHQUAKE", weather="sand") == pytest.approx(_val(g, "MOVE_EARTHQUAKE"))


# ------------------------------------------------------------------------------------------------------ R1, R3 the offers

def test_floatzel_rain_and_hail_sets():
    m = mc("floatzel")
    assert m.field_offers
    assert m.weather_sets["rain"][-1] == "MOVE_RAIN_DANCE" and len(m.weather_sets["rain"]) == 4
    assert m.weather_sets["hail"][-1] == "MOVE_HAIL"
    vals = {x: C.move_value(m.species, x, m.ref_level, weather="rain") for x in m.weather_sets["rain"][:3]}
    assert any(load_moves()[x].type == "TYPE_WATER" for x in vals)
    assert C.field_item("rain", led()) == "damp_rock" and C.field_item("hail", led()) == "icy_rock"


def test_weather_attacks_for_every_member_and_weather():
    for name in B2:
        m = mc(name)
        for w in C.WEATHERS:
            assert set(m.weather_attacks[w]) == {1, 2, 3, 4}
            assert len(m.weather_attacks[w][4]) == min(4, len(m.pool) or 4)


def test_sandstorm_level_up_only_and_tm37_has_no_copy():
    """R1: TM37 has no copy before the Champion, so among the 88 final-stage species legal before the Champion only the three
    level-up learners (Steelix, Garchomp, Probopass) can carry Sandstorm; Garchomp's sand set exists (positive control)."""
    L = led()
    assert L.item_copies("ITEM_TM37") == 0
    bc = MS.by_constant()
    allowed = [c for c in bc if c.startswith("SPECIES_") and c != "SPECIES_NONE" and C.unavailable_reason(c, L) is None]
    has_evo = {p for _, lst in MS._preds().items() for p, _ in lst}
    final = [c for c in allowed if c not in has_evo]
    sand = sorted(c for c in final if any("MOVE_SANDSTORM" in C.legal_moves(v, 100, L) for v in C.variants(c, L)))
    assert len(final) == 88
    assert sand == ["SPECIES_GARCHOMP", "SPECIES_PROBOPASS", "SPECIES_STEELIX"]
    assert mc("garchomp").weather_sets["sand"][-1] == "MOVE_SANDSTORM"


def test_ability_weather_is_not_offered():
    """Edge case: a member whose ability sets a weather is not that weather's setter (Hippowdon, Sand Stream)."""
    L = led()
    t = tuple(C.resolve_species(["hippowdon", "garchomp", "infernape", "staraptor", "rotom", "floatzel"], L))
    h = C.member_candidates("SPECIES_HIPPOWDON", C.variants("SPECIES_HIPPOWDON", L)[0], 55, L, team=t)
    assert "sand" not in h.weather_sets


def test_rotom_screen_options():
    r = mc("rotom")
    kinds = [tuple(x for x in o[0] if C.is_screen(x)) for o in r.screen_options]
    assert set(kinds) == {("MOVE_LIGHT_SCREEN",), ("MOVE_REFLECT",), ("MOVE_LIGHT_SCREEN", "MOVE_REFLECT")}
    scores = [o[1] - o[2] for o in r.screen_options]
    assert scores == sorted(scores, reverse=True)
    assert C.field_item("screens", led()) == "light_clay"


def test_field_sets_never_reach_the_screen():
    """FR-009: the screen's options are the same with the field offers on and off."""
    from platsim.optimizer.run import _member_extra_options, _member_options

    for name in B2:
        on, off = mc(name), mc(name, field_offers=False)
        assert _member_options({"v": on}) == _member_options({"v": off})
        assert _member_extra_options({"v": on}) == _member_extra_options({"v": off})


@pytest.mark.parametrize("names", [B2, CHECK])
def test_every_field_set_is_legal_in_a_team(names):
    """SC-002: each weather set (with its rock) and the best screen option (with Light Clay) passes realize and the independent
    validator in its team."""
    from platsim.legality.validator import validate
    from platsim.optimizer import resources as R
    from platsim.optimizer import run as RUN

    L = led()
    t = team(*names)
    built, _ = RUN._build_cands(t, L, 55)
    b0 = RUN._baseline(built, t)
    winner = R.repair(b0, [55] * 6, L, RUN._ranked(built, b0))[0]
    checked = 0
    for slot, s in enumerate(winner):
        m = built[slot][s.variant]
        sets = [(ms, C.field_item(w, L)) for w, ms in m.weather_sets.items()]
        sets += [(o[0], C.field_item("screens", L)) for o in m.screen_options[:1]]
        for ms, item in sets:
            alt = list(winner)
            alt[slot] = R.MemberSpec(s.species, s.variant, ms, item, s.ability, s.ability_reason)
            r = R.realize(tuple(alt), [55] * 6, L)
            if isinstance(r, R.Refusal):  # a single-copy TM the baseline already holds: the role check skips it
                continue
            violations = validate(r.team, L)
            assert violations == [], (s.species, ms, violations)
            checked += 1
    assert checked > 0


# -------------------------------------------------------------------------------------------------------- R4 scoring

def test_league_terms():
    t = C.league_weather_terms()
    assert t["rain"][0] > 0  # Flint's Fire moves are weakened by rain
    assert t["sun"][0] < t["rain"][0]
    assert t["rain"][1] == 0 and t["sun"][1] == 0
    assert 0 < t["sand"][1] <= C.FIELD_TURNS / 16 and 0 < t["hail"][1] <= C.FIELD_TURNS / 16


def test_screen_values_follow_the_league_split():
    sv = C.screen_values()
    assert sv["BATTLE_EFFECT_SET_LIGHT_SCREEN"] > 0 and sv["BATTLE_EFFECT_SET_REFLECT"] > 0
    assert sv["BATTLE_EFFECT_SET_LIGHT_SCREEN"] + sv["BATTLE_EFFECT_SET_REFLECT"] == pytest.approx(0.5)


def test_team_chip():
    assert C.team_chip(["SPECIES_GARCHOMP"], "sand") == 0  # Ground
    assert C.team_chip(["SPECIES_FLOATZEL"], "sand") == pytest.approx(C.FIELD_TURNS / 16)
    assert C.team_chip(["SPECIES_WEAVILE"], "hail") == 0  # Ice


def test_field_plan_orders_and_bounds():
    t = team(*B2)
    mcs = [mc(n) for n in B2]
    plan = C.field_plan(mcs, list(t))
    values = [v for _, v, _ in plan.weathers]
    assert values == sorted(values, reverse=True)
    for w, best, setters in plan.weathers:
        assert best > 0 and best == setters[0][1]
        assert [v for _, v in setters] == sorted((v for _, v in setters), reverse=True)
        for slot, _ in setters:
            assert w in mcs[slot].weather_sets
    assert all(s[2] > 0 for s in plan.screens)
    assert [s[0] for s in plan.screens] == [3] or plan.screens == []  # Rotom is B2's only screen learner


def test_weather_with_no_value_is_left_out():
    """Story 1 scenario 2: a weather whose team value is not positive for any setter is not in the plan."""
    mcs = [mc(n) for n in B2]
    fake = []
    for m in mcs:
        f = SimpleNamespace(field_offers=True, weather_sets=m.weather_sets, screen_options=[],
                            weather_gain={w: -1.0 for w in C.WEATHERS}, setter_gain={w: -1.0 for w in C.WEATHERS})
        fake.append(f)
    assert C.field_plan(fake, list(team(*B2))).weathers == []


# ------------------------------------------------------------------------------------------- R5, R6 the field phase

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


def _setup(names=B2):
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


def test_weather_team_rebuilds_teammates():
    from platsim.optimizer import run as RUN

    L, t, levels, wteam, built, winner = _setup()
    fz = [i for i, s in enumerate(winner) if s.species == "SPECIES_FLOATZEL"][0]
    out = RUN.weather_team(winner, built, "rain", (fz,), levels, L, t, wteam)
    assert out is not None
    alt, team_, changes = out
    assert alt[fz].item == "damp_rock" and "MOVE_RAIN_DANCE" in alt[fz].moves
    assert {c["slot"] for c in changes} <= set(range(1, 7))
    for c in changes:
        if not c.get("setter") and not c["kept"]:
            slot = c["slot"] - 1
            m = built[slot][winner[slot].variant]
            assert set(c["moves_after"]) == set(m.weather_attacks["rain"][4])


def test_two_rain_setters_need_two_sources_of_rain_dance():
    """FR-007: TM18 has one copy, and every B2 rain learner learns Rain Dance only by TM18, so no two-setter rain team can be
    built; a one-setter team can."""
    from platsim.optimizer import run as RUN

    L, t, levels, wteam, built, winner = _setup()
    assert L.item_copies("ITEM_TM18") == 1
    setters = [i for i, s in enumerate(winner) if "rain" in built[i][s.variant].weather_sets]
    assert len(setters) == 5
    assert RUN.weather_team(winner, built, "rain", (setters[0],), levels, L, t, wteam) is not None
    for a in setters:
        for b in setters:
            if a < b:
                assert RUN.weather_team(winner, built, "rain", (a, b), levels, L, t, wteam) is None


def test_field_phase_adopts_then_skips_other_weathers():
    """Contract order: the first weather's first setter adopted (the fake pool clears teams carrying its rock); its second
    setter tested on top of it; the other weathers recorded as skipped; then the screen setter tested."""
    from platsim.optimizer import run as RUN

    L, t, levels, wteam, built, winner = _setup()
    mcs = [built[i][s.variant] for i, s in enumerate(winner)]
    plan = C.field_plan(mcs, list(t))
    assert plan.weathers, "B2 has at least one weather with a positive value"
    w0 = plan.weathers[0][0]
    rock = C.field_item(w0, L).replace("_", "")
    req = SimpleNamespace(player_policy="expectimax2-v4", battle_style="shift")
    entries, secs = [], []
    pool = _Pool(rock)
    out = RUN._role_check(pool, req, "t", winner, levels, built, wteam, wteam(winner, levels), 10, L, t,
                          lambda *a, **k: None, entries, secs, field=True)
    field = [e for e in entries if e.get("kind") in ("weather", "screen")]
    first = field[0]
    assert first["kind"] == "weather" and first["weather"] == w0 and first["adopted"] is True
    assert any(x.item and x.item.replace("_", "") == rock for x in out)
    assert [e for e in entries if e.get("kind") in ("setup", "role")] == entries[:len(entries) - len(field)]  # phase 1 first
    assert len(secs) == sum("n_paired" in e for e in entries)  # one time per played entry, in state.json only
    for e in field:
        if "result" not in e:
            assert {"kind", "item", "value", "batches", "looks", "p_value", "verdict", "adopted"} <= set(e) and "seconds" not in e
    later = [e for e in field if e.get("kind") == "weather" and e["weather"] != w0]
    assert all(e["result"].startswith("skipped: weather") for e in later)
    seconds = [e for e in field if e.get("kind") == "weather" and e["weather"] == w0][1:]
    for e in seconds:
        if "setters" in e and "result" not in e:
            assert len(e["setters"]) == 2
    rocks = sum(1 for x in out if x.item in {C.field_item(w, L) for w in C.WEATHERS})
    assert 1 <= rocks <= 2
    clay = sum(1 for x in out if x.item == "light_clay")
    assert clay <= 1


def test_field_phase_off_adds_nothing():
    from platsim.optimizer import run as RUN

    L, t, levels, wteam, built, winner = _setup()
    req = SimpleNamespace(player_policy="expectimax2-v4", battle_style="shift")
    entries, secs = [], []
    out = RUN._role_check(_Pool("damprock"), req, "t", winner, levels, built, wteam, wteam(winner, levels), 10, L, t,
                          lambda *a, **k: None, entries, secs)
    assert out == winner and not [e for e in entries if e.get("kind") in ("weather", "screen")]


# ------------------------------------------------------------------------------------------------------------- R8 report

def test_adopted_field_items_carry_their_source():
    """FR-010: a team holding a rock and Light Clay gets a source label for each (report/sources.py, the ledger)."""
    from platsim.optimizer import resources as R
    from platsim.report.sources import team_sources

    L, t, levels, wteam, built, winner = _setup()
    alt = list(winner)
    fz = [i for i, s in enumerate(winner) if s.species == "SPECIES_FLOATZEL"][0]
    ro = [i for i, s in enumerate(winner) if s.species == "SPECIES_ROTOM"][0]
    s = winner[fz]
    alt[fz] = R.MemberSpec(s.species, s.variant, built[fz][s.variant].weather_sets["rain"], "damp_rock", s.ability, s.ability_reason)
    s = winner[ro]
    alt[ro] = R.MemberSpec(s.species, s.variant, built[ro][s.variant].screen_options[0][0], "light_clay", s.ability,
                           s.ability_reason)
    r = R.realize(tuple(alt), levels, L)
    assert not isinstance(r, R.Refusal), r
    _, held, _ = team_sources(r.team, L)
    assert held[fz] and held[ro], held
