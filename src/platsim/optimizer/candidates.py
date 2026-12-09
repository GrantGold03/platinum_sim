"""Per-member candidate generation (T061; spec FR-003-FR-008c, research.md R8 "Prune").

Everything here is a HEURISTIC OVER CANDIDATES, never over legality: it decides which legal builds
the optimizer *tries*. Legality itself always comes from `legality/movesources.py` (move sources,
source options) and the availability ledger (copies), and every team the optimizer outputs is
re-checked by the independent validator (Constitution III).

Species
-------
`resolve_species(names, ledger)` maps display names / keys / SPECIES_* to SPECIES_* constants and
raises `InvalidRequest` (user-facing; CLI exit 2) for unknown names (with the closest matches),
alternate forms, or species with no pre-Champion source, naming the reason: trade evolution (FR-005),
post-game only (FR-003 / FR-003a, with the ledger's own phase reasons), or no source at all. (001's
Munchlax project rule, FR-006a, was lifted by 003 FR-008.)

Source variants (FR-008b)
-------------------------
A member's pre-Champion source options (`movesources.source_options`) are grouped into battle-relevant
VARIANTS: one "own" variant (every non-NPC-trade option: wild, gift, egg, static, breeding; these give
identical battle stats at a given level, FR-008) and one variant per NPC-trade option (fixed IVs /
nature / ability and boosted exp, FR-008a). Each variant is a separate candidate dimension, so a
species with an NPC trade has both evaluated. Within a variant, the concrete option is picked per
level by `resources.realize` (lowest minimum level that makes every move legal).

Move candidates (research R8 "Prune" + a coverage heuristic)
-------------------------------------------------------------
1. Legal pool: every move any stage of any option of the variant could know (level-up, TM/HM, tutor,
   egg, Draco Meteor), kept only if `movesources.sources` gives a legal source at the reference level
   `ref_level` under some option of the variant.
2. Damaging moves only enter the coverage search. Excluded as attacks (heuristic): power 0 (status) and
   power 1 (variable power / fixed damage: the screening policy greedy-v1 scores them 0, greedy.mjs),
   and conditional attacks listed in EXCLUDED_ATTACK_EFFECTS (one-hit KO, Explosion/Self-Destruct,
   Future Sight, Fake Out, Snore, Dream Eater, Last Resort, Focus Punch, False Swipe, Struggle).
3. Dominance pruning (R8, widened by feature 025): move B is dropped when another legal move A has the
   same type and category, is at least as good on power, accuracy (0 = never misses), priority, PP and
   effect (EFFECT_COSTS: a cost effect loses to a plain or secondary one; equal effects compare chance;
   two different secondaries are incomparable) and strictly better on one axis; the pruned map names
   the winner and the axes.
4. Per-move value vs the League: v(m, o) = power x hit chance x STAB weight 1.5 (if the move's type
   is one of the member's types) x the member's base Atk or SpA (by category) x a drawback/bonus weight
   (recharge/charge-turn 0.5, recoil 0.85, user stat drop 0.75-0.95, lock-in/crash 0.8, multi-hit x3,
   hit-twice x2) x the decomp type-chart multiplier against opponent mon o's types
   (sTypeMatchupMultipliers, battle_lib.c) x the critical-hit term 1 + P(crit) (025: the game's stage
   table; the move's high-crit effect and, under an item-conditioned valuation, the held item).
   Opponent weights: Elite Four mons 1, Cynthia's mons 2 (FR-017: the Champion dominates failures).
   These weights are policy/search tuning, not game facts. Variable-power moves (024) are valued with
   the game's computed power per opponent.
5. A moveset's coverage score = sum over opponent mons of weight x max over its moves of v(m, o). The
   `POOL` moves are chosen greedily by marginal coverage (026, `pool_by_marginal`): the first by score,
   each next the one adding the most coverage over every legal attack and offered variable move, with
   cost moves in two tiers (a charge-turn / recharge / lock-in move only for an opponent no cost-free
   move hits; a recoil / self-stat-drop move only for one no cost-free candidate answers), the rest by
   score. Combos of 4 are ranked by coverage then score sum; a combo's dead moves (never the best
   choice given its other moves) are replaced by the legal move adding the most coverage, the repaired
   sets re-ranked, and the `K_MOVESETS` offered sets differ pairwise in 2 moves, a one-apart all-live
   set replacing a two-apart set only when that one carries a dead move; a filler stays only when
   nothing live is left (`dead_moves`, `no_live_reason`; the report names it). The best `RANKED` combos
   are kept in order for `resources.repair`; team-level TM and item allocation across members is
   `optimizer/allocation.py` (026). The extra sets appended after these (024 variable-power, 025 Wide Lens /
   Razor Claw) go through the same selection under their own valuation (027): a variable-power extra keeps a
   live variable move, an item extra a move its item changes, duplicates are skipped, and a kind that runs
   short records why (`dropped_extras`); fillers carry a per-set reason (`filler_reasons`).
6. Setup variant: if the member can legally learn a self-boosting status move that the expectimax2-v2
   player models (its SELF_BOOSTS table, parsed from sim/policy/expectimax2.mjs so the two cannot
   drift), one extra moveset = the best 3-move coverage subset (dead moves replaced, 026) + the best
   such boost move (score:
   stages of the member's better attacking stat x1, Speed x0.5, defenses x0.25). greedy-v1 never uses
   status moves, so setup variants are NOT screened by greedy: they are tested with expectimax2-v2 in
   the optimizer's setup check (run.py), and kept only if significantly better.
   Fewer than 4 attacks available: the set is filled with the best boost move, then shortened.
7. Roles and role sets (043, specs/043-role-status-offers; off with `status_offers=False`, the optimizer before 043):
   each member's role from its base stats (`role_of`: Attacker if the higher of Attack (doubled for Huge Power / Pure
   Power) and Special Attack is at least its highest of HP, Defence and Special Defence; else Bulky attacker at 80 or more;
   else Support), and up to ROLE_KEEP role sets built from the role's shapes (ROLE_SHAPES): the status moves the battle
   player models with an effect, by group (`status_group`: setup, inflict, heal, protect, rocks, tspikes, two-stage foe
   drops), ranked by `status_value` over the League (leaf units: status penalty plus residual damage over a 4-turn stay,
   Stealth Rock's entry damage, ...), the rest of the set the best-coverage attacks. An Attacker's first shape is the setup
   set of step 6. Not screened by greedy (it never uses status moves): the role check in run.py plays them.
8. Field offers (044a, specs/044-field-effect-offers; off with `field_offers=False` or `status_offers=False`): each attack
   re-valued under each weather as the battle player computes it (`move_value(..., weather=)`: Fire / Water x1.5 or x0.5,
   Solar Beam, Thunder / Blizzard accuracy, sand's Rock Special Defence), the best 1 to 4 attacks under each weather
   (`weather_attacks`, for a teammate of a setter), a weather set per weather move the member can learn and its abilities do
   not give (the move plus the best 3 attacks under it, held with its rock), and its screen options (Reflect, Light Screen or
   both plus the best other attacks, held with Light Clay). `field_plan` orders the weathers, their setters and the screen
   setters by the stated scoring rule (unitless coverage gains, the League's Fire / Water and sand / hail chip terms; screen
   value minus the attack it displaces): search tuning. Not screened: the role check's field phase (run.py) plays them.
9. Heal and sleep offers (045, specs/045-drain-heal-offers; off with `heal_offers=False` or `status_offers=False`): the
   member's legal heal moves (`heal_kind`: Leech Seed, Ingrain, Aqua Ring, Wish), each valued by `heal_value` over the League
   (full-HP-bar units averaged with Cynthia weighted 2, over a 4-turn stay, Big Root's factor where the game applies it), its
   sleep offer (its best sleep move by 043's value, paired with Dream Eater, only when it learns both; `sleep_value`), and its
   best 1 to 3 attacks (`best_attacks`). Dream Eater stays out of every attack pool. The sets are built in the role check's
   heal phase (run.py) on the member's current set; the values only order them (search tuning).

Held-item candidates (FR-006, FR-006a)
--------------------------------------
Per moveset: (a) the best HP-restoring berry with HOLD_EFFECT_HP_PCT_RESTORE (Sitrus Berry in the
decomp data) if the ledger has a pre-Champion copy; (b) the type-boosting item (sTypeBoostingItems,
battle_lib.c) for the type of the moveset's highest-scoring move, preferring an item with unlimited
copies. Experience items (Lucky Egg, Exp. Share, Macho Brace) are never candidates: they raise the
final level the objective minimises. Copy limits are enforced team-wide by `resources.py`.
"""

from __future__ import annotations

import difflib
import itertools
import json
import re
from dataclasses import dataclass, field
from functools import cache
from typing import NamedTuple

from platsim.decomp.item_use import is_excluded_single_use
from platsim.decomp.items import load_items, tm_moves
from platsim.decomp.moves import load_moves
from platsim.decomp.stats import calc_stats
from platsim.decomp.weights import gyro_ball_power, return_power, species_weight_hg, weight_tier_power
from platsim.legality import movesources as MS
from platsim.optimizer.api import InvalidRequest
from platsim.pins import DECOMP_ROOT, REPO_ROOT

PP = DECOMP_ROOT
BATTLE_LIB_C = PP / "src" / "battle" / "battle_lib.c"
BATTLE_H = PP / "include" / "constants" / "battle.h"
EXPECTIMAX2 = REPO_ROOT / "sim" / "policy" / "expectimax2.mjs"
TRAINERS_JSON = REPO_ROOT / "data" / "generated" / "trainers.json"
GAUNTLET_KEYS = ("elite_four_aaron", "elite_four_bertha", "elite_four_flint", "elite_four_lucian", "champion_cynthia")
CHAMPION_WEIGHT = 2.0  # FR-017 emphasis (search tuning)
POOL = 10  # damaging moves combined per member
K_MOVESETS = 3
RANKED = 210  # combos kept for resource-conflict repair (resources.repair); C(POOL, 4) = all of them
STAB_WEIGHT = 1.5  # heuristic weight (search tuning)
PLAIN = "BATTLE_EFFECT_HIT"
# Attacks that only work under a condition the search cannot arrange (heuristic): first turn only,
# target asleep / user asleep, all other moves used, user not hit first, user faints, delayed hit.
EXCLUDED_ATTACK_EFFECTS = frozenset({
    "BATTLE_EFFECT_ONE_HIT_KO", "BATTLE_EFFECT_HALVE_DEFENSE", "BATTLE_EFFECT_HIT_IN_3_TURNS",
    "BATTLE_EFFECT_ALWAYS_FLINCH_FIRST_TURN_ONLY", "BATTLE_EFFECT_DAMAGE_WHILE_ASLEEP",
    "BATTLE_EFFECT_FAIL_IF_NOT_USED_ALL_OTHER_MOVES", "BATTLE_EFFECT_HIT_LAST_WHIFF_IF_HIT",
    "BATTLE_EFFECT_RECOVER_DAMAGE_SLEEP", "BATTLE_EFFECT_STRUGGLE", "BATTLE_EFFECT_LEAVE_WITH_1_HP",
})
EFFECT_WEIGHT = {
    "BATTLE_EFFECT_RECHARGE_AFTER": 0.5,
    "BATTLE_EFFECT_SKIP_CHARGE_TURN_IN_SUN": 0.5,
    "BATTLE_EFFECT_FLY": 0.5, "BATTLE_EFFECT_DIG": 0.5, "BATTLE_EFFECT_DIVE": 0.5, "BATTLE_EFFECT_BOUNCE": 0.5,
    "BATTLE_EFFECT_SHADOW_FORCE": 0.5, "BATTLE_EFFECT_CHARGE_TURN_DEF_UP": 0.5,
    "BATTLE_EFFECT_CHARGE_TURN_HIGH_CRIT": 0.5, "BATTLE_EFFECT_CHARGE_TURN_HIGH_CRIT_FLINCH": 0.5,
    "BATTLE_EFFECT_RECOIL_HALF": 0.85, "BATTLE_EFFECT_RECOIL_THIRD": 0.85, "BATTLE_EFFECT_RECOIL_QUARTER": 0.85,
    "BATTLE_EFFECT_RECOIL_BURN_HIT": 0.85, "BATTLE_EFFECT_RECOIL_PARALYZE_HIT": 0.85,
    "BATTLE_EFFECT_USER_SP_ATK_DOWN_2": 0.75, "BATTLE_EFFECT_DEF_SPD_DOWN_HIT": 0.95,
    "BATTLE_EFFECT_LOWER_OWN_ATK_AND_DEF": 0.9, "BATTLE_EFFECT_CONTINUE_AND_CONFUSE_SELF": 0.8,
    "BATTLE_EFFECT_CRASH_ON_MISS": 0.8, "BATTLE_EFFECT_DOUBLE_POWER_EACH_TURN_LOCK_INTO": 0.5,
    "BATTLE_EFFECT_MULTI_HIT": 3.0, "BATTLE_EFFECT_HIT_TWICE": 2.0, "BATTLE_EFFECT_POISON_MULTI_HIT": 2.0,
}
EXP_HOLD_EFFECTS = frozenset({"HOLD_EFFECT_EXP_UP", "HOLD_EFFECT_EXP_SHARE", "HOLD_EFFECT_LVLUP_SPEED_DOWN"})
HP_BERRY_EFFECT = "HOLD_EFFECT_HP_PCT_RESTORE"
# 014: plain damage boosters, applied by the battle player's damage model (sim/damage.mjs:381-382, :639)
POWER_UP_SE = "HOLD_EFFECT_POWER_UP_SE"  # Expert Belt: super-effective hits
POWER_UP_BY_CLASS = {"CLASS_PHYSICAL": "HOLD_EFFECT_POWER_UP_PHYS", "CLASS_SPECIAL": "HOLD_EFFECT_POWER_UP_SPEC"}

# 024: variable-power moves (data power 1) the optimizer offers, scored at the power the game computes (research R4):
# Return at max friendship (the simulator's assumption, as legality's), Grass Knot / Low Kick from the opponent's weight
# tier (the decomp boundary rule, decomp/weights.py), Gyro Ball from the member's speed at the candidate level (IV 15,
# EV 85, Hardy: the team defaults) against the opponent's speed at its level (its iv, EV 0, its nature).
FRIENDSHIP = 255
OFFERED_VARIABLE = frozenset({"MOVE_RETURN", "MOVE_GRASS_KNOT", "MOVE_LOW_KICK", "MOVE_GYRO_BALL"})
# Not offered, with the reason (documented in the README; asserted absent by tests/unit/test_variable_power.py).
NOT_OFFERED_VARIABLE = {
    "MOVE_HIDDEN_POWER": "IVs are a uniform 15 by assumption (user, 2026-10-19); its type and power would be fixed by that",
    "MOVE_FRUSTRATION": "power 1 at friendship 255",
    "MOVE_MAGNITUDE": "no player computes its power", "MOVE_WRING_OUT": "no player computes its power",
    "MOVE_CRUSH_GRIP": "no player computes its power", "MOVE_PUNISHMENT": "no player computes its power",
    "MOVE_FLAIL": "no player computes its power", "MOVE_REVERSAL": "no player computes its power",
    "MOVE_FLING": "no player computes its power", "MOVE_TRUMP_CARD": "no player computes its power",
    "MOVE_NATURAL_GIFT": "no player computes its power", "MOVE_PRESENT": "no player computes its power",
    "MOVE_SPIT_UP": "no player computes its power",
    "(fixed damage, OHKO, counters)": "not attacks for candidate scoring (data power 1, excluded by is_attack as today)",
}
# 025 (H4): the critical-hit stage table of the game (battle_lib.c sCriticalStageRates, :7097-7103: a critical hit at
# 1 in 16, 8, 4, 3, 2 by stage; BattleSystem_CalcCriticalMulti :7105-7135 doubles damage), read from the decomp by name like
# the type chart; the stage counts the move's high-critical-ratio effect and, under item-conditioned valuation, the held
# item (HOLD_EFFECT_CRITRATE_UP: Razor Claw, Scope Lens). Abilities are not counted here (plan, Complexity: none).
def _crit_stage_rates() -> tuple[int, ...]:
    text = BATTLE_LIB_C.read_text()
    body = text[text.index("sCriticalStageRates[] = {"):]
    body = body[:body.index("};")]
    rates = tuple(int(x) for x in re.findall(r"(\d+)\s*,", body))
    if len(rates) < 5:
        raise ValueError(f"sCriticalStageRates: expected 5 stages, parsed {rates}")
    return rates


CRIT_STAGE_RATES: tuple[int, ...] = _crit_stage_rates()
MAX_CRIT_STAGE = 4
ACCURACY_UP_EFFECT = "HOLD_EFFECT_ACCURACY_UP"
CRITRATE_UP_EFFECT = "HOLD_EFFECT_CRITRATE_UP"
HP_RESTORE_ON_DMG_EFFECT = "HOLD_EFFECT_HP_RESTORE_ON_DMG"  # 028: Shell Bell
ACCURACY_UP_PARAM_DEFAULT = 10  # Wide Lens's decomp param; used only if no ACCURACY_UP item is in the data


def is_high_crit(effect: str) -> bool:
    return "HIGH_CRITICAL" in effect


def crit_stage(move, item_effect: str | None) -> int:
    stage = (1 if is_high_crit(move.effect) else 0) + (1 if item_effect == CRITRATE_UP_EFFECT else 0)
    return min(stage, MAX_CRIT_STAGE)


def crit_term(stage: int) -> float:
    """Expected-damage multiplier of critical hits at `stage`: 1 + P(crit), a crit doubling damage."""
    return 1.0 + 1.0 / CRIT_STAGE_RATES[min(stage, MAX_CRIT_STAGE)]


# 025: move effects that are a pure cost to the user (the dominance rule's cost class; each with its reason). A move with a
# cost effect loses on the effect axis to a plain move or to one with a secondary; two different secondaries are incomparable.
# Self stat drops are costs by the owner's decision (spec clarification 3): the drop lasts only until the user switches, which
# the battle player's model prices (sim/test/switch_reset.test.mjs pins the reset).
EFFECT_COSTS: dict[str, str] = {
    "BATTLE_EFFECT_DIG": "charge turn (two-turn move)", "BATTLE_EFFECT_FLY": "charge turn", "BATTLE_EFFECT_DIVE": "charge turn",
    "BATTLE_EFFECT_BOUNCE": "charge turn", "BATTLE_EFFECT_SKIP_CHARGE_TURN_IN_SUN": "charge turn (Solar Beam)",
    "BATTLE_EFFECT_CHARGE_TURN_DEF_UP": "charge turn (Skull Bash)", "BATTLE_EFFECT_CHARGE_TURN_HIGH_CRIT": "charge turn (Sky Attack)",
    "BATTLE_EFFECT_CHARGE_TURN_HIGH_CRIT_FLINCH": "charge turn", "BATTLE_EFFECT_SHADOW_FORCE": "charge turn",
    "BATTLE_EFFECT_RECHARGE_AFTER": "recharge turn (Hyper Beam, Giga Impact)",
    "BATTLE_EFFECT_RECOIL_HALF": "recoil", "BATTLE_EFFECT_RECOIL_THIRD": "recoil", "BATTLE_EFFECT_RECOIL_QUARTER": "recoil",
    "BATTLE_EFFECT_RECOIL_BURN_HIT": "recoil (Flare Blitz)", "BATTLE_EFFECT_RECOIL_PARALYZE_HIT": "recoil (Volt Tackle)",
    "BATTLE_EFFECT_USER_SP_ATK_DOWN_2": "self stat drop (Overheat, Draco Meteor, Leaf Storm, Psycho Boost)",
    "BATTLE_EFFECT_LOWER_OWN_ATK_AND_DEF": "self stat drop (Superpower)",
    "BATTLE_EFFECT_DEF_SPD_DOWN_HIT": "self stat drop (Close Combat)",
    "BATTLE_EFFECT_SPEED_DOWN_HIT": "self stat drop (Hammer Arm)",
    "BATTLE_EFFECT_CONTINUE_AND_CONFUSE_SELF": "locks in and confuses the user (Outrage, Thrash, Petal Dance)",
    "BATTLE_EFFECT_CRASH_ON_MISS": "crash damage on a miss (Jump Kick)",
    "BATTLE_EFFECT_DOUBLE_POWER_EACH_TURN_LOCK_INTO": "locks in (Rollout, Ice Ball)",
    "BATTLE_EFFECT_HIT_IN_3_TURNS": "delayed hit (Future Sight)",
    "BATTLE_EFFECT_ALWAYS_FLINCH_FIRST_TURN_ONLY": "first turn only (Fake Out)",
    "BATTLE_EFFECT_RECOVER_DAMAGE_SLEEP": "only while the target sleeps (Dream Eater)",
    "BATTLE_EFFECT_HIT_LAST_WHIFF_IF_HIT": "fails when hit first (Focus Punch)",
    "BATTLE_EFFECT_LEAVE_WITH_1_HP": "the user faints (Explosion, Self-Destruct)",
}


def effect_class(effect: str) -> str:
    if effect == PLAIN:
        return "plain"
    return "cost" if effect in EFFECT_COSTS else "secondary"


MEMBER_IVS = {k: 15 for k in ("hp", "atk", "def", "spa", "spd", "spe")}
MEMBER_EVS = {k: 85 for k in ("hp", "atk", "def", "spa", "spd", "spe")}
MEMBER_NATURE = "NATURE_HARDY"


# ---------------------------------------------------------------------------------------------
# Decomp tables


@cache
def type_chart() -> dict[tuple[str, str], float]:
    """(attacking type, defending type) -> multiplier, from sTypeMatchupMultipliers (battle_lib.c);
    values TYPE_MULTI_* from include/constants/battle.h divided by 10 (comment above the table)."""
    defs = dict(re.findall(r"#define (TYPE_MULTI_\w+)\s+(\d+)", BATTLE_H.read_text()))
    text = BATTLE_LIB_C.read_text()
    body = text[text.index("sTypeMatchupMultipliers[][3] = {"):]
    body = body[:body.index("};")]
    out = {}
    for a, d, m in re.findall(r"\{\s*(TYPE_\w+),\s*(TYPE_\w+),\s*(TYPE_MULTI_\w+)\s*\}", body):
        out[(a, d)] = int(defs[m]) / 10
    if not out:
        raise RuntimeError("type chart not found in battle_lib.c")
    return out


def type_mult(atk: str, defender_types) -> float:
    chart = type_chart()
    m = 1.0
    for t in dict.fromkeys(defender_types):
        m *= chart.get((atk, t), 1.0)
    return m


@cache
def type_boost_items() -> dict[str, list[str]]:
    """TYPE_* -> [hold effect] from sTypeBoostingItems (battle_lib.c)."""
    text = BATTLE_LIB_C.read_text()
    body = text[text.index("sTypeBoostingItems[] = {"):]
    body = body[:body.index("};")]
    out: dict[str, list[str]] = {}
    for eff, t in re.findall(r"\{\s*(HOLD_EFFECT_\w+),\s*(TYPE_\w+)\s*\}", body):
        out.setdefault(t, []).append(eff)
    return out


@cache
def expectimax_self_boosts() -> dict[str, dict[str, int]]:
    """Effect name (without BATTLE_EFFECT_) -> stat stages, parsed from expectimax2.mjs SELF_BOOSTS."""
    text = EXPECTIMAX2.read_text()
    body = text[text.index("const SELF_BOOSTS = {"):]
    body = body[:body.index("};")]
    out = {}
    for name, stats in re.findall(r"(\w+): \{([^}]*)\}", body):
        out[name] = {k: int(v) for k, v in re.findall(r"(\w+): (-?\d+)", stats)}
    if not out:
        raise RuntimeError("SELF_BOOSTS not found in sim/policy/expectimax2.mjs")
    return out


class LeagueOpponent(NamedTuple):
    species: str
    types: tuple[str, ...]
    weight: float
    level: int  # 024
    iv: int  # 024: trainers.json's single IV for every stat
    nature: str  # 024: NATURE_*


@cache
def league_opponents() -> tuple[LeagueOpponent, ...]:
    """(species, types, weight, level, iv, nature) for every mon of the five gauntlet trainers (trainers.json); the first
    three positions as before feature 024."""
    data = json.loads(TRAINERS_JSON.read_text())["trainers"]
    by_key = {t["key"]: t for t in data}
    out = []
    for k in GAUNTLET_KEYS:
        w = CHAMPION_WEIGHT if k.startswith("champion") else 1.0
        for mon in by_key[k]["party"]:
            out.append(LeagueOpponent(mon["species"], tuple(MS.by_constant()[mon["species"]].types), w,
                                      int(mon["level"]), int(mon["iv"]), mon["nature"]))
    return tuple(out)


@cache
def _opponent_speed(opp: LeagueOpponent) -> int:
    base = MS.by_constant()[opp.species].base_stats
    ivs = {k: opp.iv for k in base}
    evs = {k: 0 for k in base}
    return calc_stats(base, ivs, evs, opp.level, opp.nature, opp.species)["spe"]


@cache
def _member_speed(const_member: str, level: int) -> int:
    base = MS.by_constant()[const_member].base_stats
    return calc_stats(base, MEMBER_IVS, MEMBER_EVS, level, MEMBER_NATURE, const_member)["spe"]


def variable_power(move_const: str, const_member: str, member_level: int, opp: LeagueOpponent) -> int | None:
    """024: the game's power of an offered variable-power move against `opp`; None for every other move."""
    if move_const not in OFFERED_VARIABLE:
        return None
    if move_const == "MOVE_RETURN":
        return return_power(FRIENDSHIP)
    if move_const in ("MOVE_GRASS_KNOT", "MOVE_LOW_KICK"):
        return weight_tier_power(species_weight_hg(opp.species))
    return gyro_ball_power(_member_speed(const_member, member_level), _opponent_speed(opp))


# ---------------------------------------------------------------------------------------------
# Species resolution


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


@cache
def _name_index() -> dict[str, str]:
    from platsim.legality.validator import _species_index

    return dict(_species_index())


def display_name(const: str) -> str:
    return MS.species_name(const) if const in MS.by_constant() else const


def unavailable_reason(const: str, led) -> str | None:
    """None if `const` has a pre-Champion source option; otherwise a user-facing reason."""
    from platsim.availability.ledger import NEVER, POST

    if const not in MS.by_constant():
        return "alternate forms are not modelled by the availability ledger (rejected conservatively)"
    if MS.source_options(const, led):
        return None
    name = display_name(const)
    trade_ok = MS.options_of(led).allow_trade_evolutions
    trade = [(p, ev) for p, ev in MS._preds().get(const, []) if ev.method in MS.TRADE_METHODS]
    if trade:
        p, ev = trade[0]
        held = f" holding {ev.param}" if isinstance(ev.param, str) else ""
        if not trade_ok:
            return f"{name} is only reachable by trade evolution from {display_name(p)} ({ev.method}{held}), " \
                   "which needs a second cartridge (FR-005; allow it with --allow-trade-evolutions)"
        miss = ([f"{display_name(p)} has no pre-Champion source"] if not MS.source_options(p, led) else []) + \
               ([f"{ev.param} has no pre-Champion copy"] if held and led.item_copies(ev.param) == 0 else [])
        return f"{name} is only reachable by trade evolution from {display_name(p)} ({ev.method}{held}); trade " \
               f"evolutions are allowed, but {'; '.join(miss) or 'no pre-Champion path reaches it'}"
    # walk the pre-evolution chain for post-game / unobtainable entries
    chain, todo = [], [const]
    while todo:
        c = todo.pop()
        if c in chain:
            continue
        chain.append(c)
        todo += [p for p, ev in MS._preds().get(c, []) if trade_ok or ev.method not in MS.TRADE_METHODS]
    post, never = [], []
    for c in led.entries:
        if c.entry.subject in chain or getattr(c.entry, "via_species", None) in chain:
            if c.phase == POST:
                post.append(f"{c.entry.kind} {c.entry.map_header}: {'; '.join(c.reasons[:2])}")
            elif c.phase == NEVER:
                never.append(f"{c.entry.kind} {c.entry.map_header}: {'; '.join(c.reasons[:2])}")
    if post:
        return f"{name} is only obtainable post-game (FR-003/FR-003a): " + " | ".join(post[:3])
    if never:
        return f"{name} is unobtainable on one cartridge: " + " | ".join(never[:3])
    return f"{name} has no pre-Champion source (no wild, gift, egg, static, NPC trade, breeding or " \
           "non-trade evolution source; National Dex sources excluded)"


def resolve_species(names, led) -> list[str]:
    """Six names/keys/constants -> SPECIES_* constants, or InvalidRequest naming every problem."""
    names = list(names)
    reasons: dict[str, str] = {}
    out: list[str] = []
    if len(names) != 6:
        raise InvalidRequest(f"exactly 6 species are required, got {len(names)}", {})
    idx = _name_index()
    for n in names:
        const = idx.get(_norm(str(n)))
        if const is None:
            cands = difflib.get_close_matches(_norm(str(n)), list(idx), n=5, cutoff=0.6)
            shown = list(dict.fromkeys(display_name(idx[c]) for c in cands))
            reasons[str(n)] = "unknown species" + (f"; closest matches: {', '.join(shown)}" if shown else "")
            continue
        why = unavailable_reason(const, led)
        if why:
            reasons[str(n)] = why
            continue
        out.append(const)
    if reasons:
        msg = "; ".join(f"{k}: {v}" for k, v in reasons.items())
        raise InvalidRequest(f"invalid species: {msg}", reasons)
    # 004 FR-004: one choice per choose-one group (one starter line, one fossil Trainer ID).
    clash = MS.team_group_conflicts(out, led)
    if clash:
        reasons = {str(n): clash[c] for n, c in zip(names, out) if c in clash}
        raise InvalidRequest(f"invalid species: {'; '.join(dict.fromkeys(reasons.values()))}", reasons)
    return out


# ---------------------------------------------------------------------------------------------
# Variants and move pools


@dataclass(frozen=True)
class Variant:
    """A battle-relevant group of source options of one species (see module doc)."""

    species: str  # SPECIES_*
    key: str  # "own" or the NPC-trade option id
    option_ids: tuple[str, ...]
    traded: bool

    def options(self, led) -> list:
        ids = set(self.option_ids)
        return [o for o in MS.source_options(self.species, led) if o.id in ids]


def variants(const: str, led) -> list[Variant]:
    opts = MS.source_options(const, led)
    own = tuple(o.id for o in opts if o.kind != "npc_trade")
    out = []
    if own:
        out.append(Variant(const, "own", own, False))
    for o in opts:
        if o.kind == "npc_trade":
            out.append(Variant(const, o.id, (o.id,), bool(o.fixed_mon and o.fixed_mon.get("is_traded"))))
    return out


def _moves_by_key() -> dict[str, object]:
    return load_moves()


def candidate_move_consts(variant: Variant, led) -> list[str]:
    """Every move some stage of some option could know (before the legality filter)."""
    sp = MS.by_constant()
    tms = tm_moves()
    out: list[str] = []
    for o in variant.options(led):
        for st in o.stages:
            s = sp[st.species]
            out += [mv for _, mv in s.learnset_level]
            out += [tms[m] for m in s.learnset_tm if m in tms]
            out += list(s.learnset_tutor)
        if o.kind == "breed":
            out += list(sp[o.stages[0].species].egg_moves)
    return list(dict.fromkeys(m for m in out if m in load_moves()))


def legal_moves(variant: Variant, level: int, led) -> list[str]:
    opts = variant.options(led)
    out = []
    for mv in candidate_move_consts(variant, led):
        if any(level >= o.min_level and MS.sources(variant.species, mv, level, led, o) for o in opts):
            out.append(mv)
    return out


def is_attack(mv) -> bool:
    return mv.power > 1 and mv.category != "CLASS_STATUS" and mv.effect not in EXCLUDED_ATTACK_EFFECTS


def _acc(m) -> int:
    return 101 if m.accuracy == 0 else m.accuracy  # 0 means "never misses" in the data


def _effect_order(a, b) -> tuple[bool, bool] | None:
    """(at least as good, strictly better) of a's effect against b's, or None when incomparable."""
    if a.effect == b.effect:
        return a.effect_chance >= b.effect_chance, a.effect_chance > b.effect_chance
    ca, cb = effect_class(a.effect), effect_class(b.effect)
    if cb == "cost" and ca != "cost":
        return True, True
    if cb == "plain" and ca == "secondary":
        return True, True
    return None


def dominance_axes(a, b) -> list[str] | None:
    """025 (widening the R8 rule, dominance assessment): the axes on which `a` is strictly better than `b`, when `a` is at
    least as good on every axis (same type and category; power, accuracy, priority, PP, effect) and strictly better on one;
    None otherwise."""
    if a.type != b.type or a.category != b.category:
        return None
    if not (a.power >= b.power and _acc(a) >= _acc(b) and a.priority >= b.priority and a.pp >= b.pp):
        return None
    eff = _effect_order(a, b)
    if eff is None or not eff[0]:
        return None
    axes = [name for name, gt in (("power", a.power > b.power), ("accuracy", _acc(a) > _acc(b)),
                                  ("priority", a.priority > b.priority), ("PP", a.pp > b.pp), ("effect", eff[1])) if gt]
    return axes or None


def dominates(a, b) -> bool:
    """Strict dominance: same type and category, at least as good on power, accuracy, priority, PP and effect, strictly
    better on one (R8 widened by feature 025 with PP and the effect cost class)."""
    return dominance_axes(a, b) is not None


def prune(move_consts: list[str]) -> tuple[list[str], dict[str, str]]:
    """Damaging moves after dominance pruning; and {dropped move: reason naming the winner and the axes}."""
    mv = load_moves()
    attacks = [m for m in move_consts if is_attack(mv[m])]
    dropped = {}
    kept = []
    for b in attacks:
        dom = next(((a, dominance_axes(mv[a], mv[b])) for a in attacks if a != b and dominates(mv[a], mv[b])), None)
        if dom:
            dropped[b] = (f"dominated by {dom[0]} (same type/category; at least as good on power, accuracy, priority, PP, "
                          f"effect; better: {', '.join(dom[1])})")
        else:
            kept.append(b)
    return kept, dropped


@cache
def _accuracy_up_param() -> int:
    for it in load_items().values():
        if it.hold_effect == ACCURACY_UP_EFFECT:
            return int(it.effect_param)
    return ACCURACY_UP_PARAM_DEFAULT


def move_value(const_member: str, move_const: str, member_level: int = 100, item_effect: str | None = None,
               weather: str | None = None) -> list[float]:
    """v(m, o) for every League opponent mon (module doc, step 4), in league_opponents() order. 024: the power is
    the data power for fixed-power moves and the game's computed power per opponent for the offered variable-power
    moves (`variable_power`), which is why the member's level is needed (Gyro Ball). 025: every value carries the
    critical-hit term of the move's crit stage; under `item_effect` the valuation is item-conditioned: HOLD_EFFECT_ACCURACY_UP
    raises the accuracy factor (capped at 1), HOLD_EFFECT_CRITRATE_UP raises the crit stage. 044a: under `weather` the value is
    the one the battle player computes in that weather (_weather_factor, _weather_accuracy); None is today's path, unchanged."""
    m = load_moves()[move_const]
    sp = MS.by_constant()[const_member]
    acc = 1.0 if m.accuracy == 0 else m.accuracy / 100
    if item_effect == ACCURACY_UP_EFFECT and m.accuracy != 0:
        acc = min(1.0, acc * (100 + _accuracy_up_param()) / 100)
    crit = crit_term(crit_stage(m, item_effect))
    stab = STAB_WEIGHT if m.type in sp.types else 1.0
    stat = sp.base_stats["atk"] if m.category == "CLASS_PHYSICAL" else sp.base_stats["spa"]
    effw = EFFECT_WEIGHT.get(m.effect, 1.0)
    if weather is not None:  # 044a (research R2): a separate path, so the values without a weather stay bit-identical
        acc_w = _weather_accuracy(m, weather, acc, item_effect)
        effw_w = 1.0 if (m.effect == "BATTLE_EFFECT_SKIP_CHARGE_TURN_IN_SUN" and weather == "sun") else effw
        out_w = []
        for opp in league_opponents():
            power = variable_power(move_const, const_member, member_level, opp)
            base = (m.power if power is None else power) * acc_w * stab * stat * effw_w
            out_w.append(opp.weight * base * type_mult(m.type, opp.types) * crit * _weather_factor(m, weather, opp.types))
        return out_w
    out = []
    for opp in league_opponents():
        power = variable_power(move_const, const_member, member_level, opp)
        # the same multiplication order as before 024, so fixed-power values are bit-identical (tie order in ranked lists)
        base = (m.power if power is None else power) * acc * stab * stat * effw
        out.append(opp.weight * base * type_mult(m.type, opp.types) * crit)
    return out


def coverage(vals: list[list[float]]) -> float:
    return sum(max(col) for col in zip(*vals)) if vals else 0.0


# ---- 026: candidate sets by marginal coverage (spec FR-001 to FR-006; research R1 to R3) ---------------------------
NO_LIVE_REASON = "no better option: its two strongest moves cover every League opponent"


_COV_CACHE: dict[tuple, tuple[dict, float]] = {}


def _cov(moves, vals: dict[str, list[float]]) -> float:
    """coverage() of a set of moves, memoised per value table (the dead-move repair asks for the same subsets many times).
    027: each entry keeps its table and is used only for that same object; the live reference also stops Python reusing the
    table's id while the entry exists (keyed on id alone, a freed table's entry was served to a new one: found by the full
    suite, T013)."""
    k = (id(vals), frozenset(moves))
    e = _COV_CACHE.get(k)
    if e is not None and e[0] is vals:
        return e[1]
    if len(_COV_CACHE) > 200000:
        _COV_CACHE.clear()
    c = coverage([vals[m] for m in moves])
    _COV_CACHE[k] = (vals, c)
    return c


def marginal(move: str, moveset, vals: dict[str, list[float]]) -> float:
    """A move's marginal contribution to a set: the set's coverage minus the coverage of the set without it."""
    ms = list(moveset)
    return _cov(ms, vals) - _cov([m for m in ms if m != move], vals)


def dead_moves(moveset, vals: dict[str, list[float]]) -> list[str]:
    """The moves of a set that are never the best choice against any opponent given the set's other moves. A tie between
    two moves (equal values everywhere, Aerial Ace and Pluck) counts for the one first by name, so only the other is dead."""
    ms = list(moveset)
    out = []
    for m in ms:
        best_somewhere = False
        for i, v in enumerate(vals[m]):
            if v <= 0:
                continue
            if all(vals[o][i] < v or (vals[o][i] == v and o > m) for o in ms if o != m):
                best_somewhere = True
                break
        if not best_somewhere:
            out.append(m)
    return out


def live_moves(cands: list[str], vals: dict[str, list[float]], scores: dict[str, float]) -> list[str]:
    """Moves that are the best choice against at least one opponent given the member's two strongest moves by score."""
    top2 = sorted(cands, key=lambda m: (-scores[m], m))[:2]
    return [m for m in cands if m not in top2 and marginal(m, top2 + [m], vals) > 0]


def takeover(move: str, moveset, vals: dict[str, list[float]]) -> set[int]:
    """Opponent indexes where `move` would be the best move of `moveset` + move (strictly better than every member)."""
    ms = [m for m in moveset if m != move]
    out = set()
    for i, v in enumerate(vals[move]):
        best = max((vals[m][i] for m in ms), default=0.0)
        if v > best:
            out.add(i)
    return out


# The cost class of 025 (EFFECT_COSTS) split into two tiers for pool entry (FR-006; a refinement found on Staraptor, where the
# single-tier rule locked Close Combat out while keeping Fly in): a TURN cost (charge turn, recharge, lock-in, delayed hit,
# first-turn-only, sleep-only, fails-when-hit, the user faints) is a move a competent player does not click when a cost-free
# move already hits the opponent, so it enters only for opponents no cost-free move hits at all (an immunity); a DAMAGE cost
# (recoil, a self stat drop, crash damage) is an accepted price, so it is compared with cost-free candidates only: it enters when
# it answers an opponent no cost-free candidate answers. Dominance (prune) keeps the single class.
TURN_COST_EFFECTS = frozenset({
    "BATTLE_EFFECT_DIG", "BATTLE_EFFECT_FLY", "BATTLE_EFFECT_DIVE", "BATTLE_EFFECT_BOUNCE", "BATTLE_EFFECT_SKIP_CHARGE_TURN_IN_SUN",
    "BATTLE_EFFECT_CHARGE_TURN_DEF_UP", "BATTLE_EFFECT_CHARGE_TURN_HIGH_CRIT", "BATTLE_EFFECT_CHARGE_TURN_HIGH_CRIT_FLINCH",
    "BATTLE_EFFECT_SHADOW_FORCE", "BATTLE_EFFECT_RECHARGE_AFTER", "BATTLE_EFFECT_CONTINUE_AND_CONFUSE_SELF",
    "BATTLE_EFFECT_DOUBLE_POWER_EACH_TURN_LOCK_INTO", "BATTLE_EFFECT_HIT_IN_3_TURNS", "BATTLE_EFFECT_ALWAYS_FLINCH_FIRST_TURN_ONLY",
    "BATTLE_EFFECT_RECOVER_DAMAGE_SLEEP", "BATTLE_EFFECT_HIT_LAST_WHIFF_IF_HIT", "BATTLE_EFFECT_LEAVE_WITH_1_HP"})


def cost_tier(move: str) -> str | None:
    """'turn' | 'damage' | None for a move constant (the EFFECT_COSTS class split for pool entry)."""
    eff = load_moves()[move].effect
    if effect_class(eff) != "cost":
        return None
    return "turn" if eff in TURN_COST_EFFECTS else "damage"


def prefer_cost_free(candidates, moveset, vals, scores, cost_tier=None) -> str | None:
    """The move to add to `moveset` (R3): the candidate with the highest marginal contribution, ties by score then name,
    except for cost moves: a turn-cost move is allowed only for an opponent no cost-free move hits (neither a cost-free
    candidate's takeover nor a cost-free move already in the set with a positive value), a damage-cost move only for an
    opponent no cost-free candidate takes over; an allowed cost move is taken when its contribution is at least the best
    cost-free candidate's. None when no allowed candidate adds coverage."""
    tier = cost_tier or globals()["cost_tier"]
    ms = list(moveset)
    pos = [(m, marginal(m, ms + [m], vals)) for m in candidates if m not in ms]
    pos = [(m, g) for m, g in pos if g > 0]
    if not pos:
        return None
    key = lambda mg: (-mg[1], -scores[mg[0]], mg[0])  # noqa: E731
    free = sorted((x for x in pos if not tier(x[0])), key=key)
    cost = sorted((x for x in pos if tier(x[0])), key=key)
    if not cost:
        return free[0][0]
    covered_cand: set[int] = set()
    for m, _ in free:
        covered_cand |= takeover(m, ms, vals)
    n_opp = len(next(iter(vals.values())))
    covered_set = {i for i in range(n_opp) if any(vals[m][i] > 0 and not tier(m) for m in ms)}
    allowed = [(m, g) for m, g in cost
               if takeover(m, ms, vals) - covered_cand - (covered_set if tier(m) == "turn" else set())]
    if not free:
        return allowed[0][0] if allowed else None
    if allowed and allowed[0][1] >= free[0][1]:
        return allowed[0][0]
    return free[0][0]


def pool_by_marginal(cands: list[str], vals, scores, size: int = POOL, cost_tier=None) -> list[str]:
    """The pool built greedily by marginal contribution (FR-002): the first move by score; each next the one adding the most
    coverage to the pool so far (cost preference), ties by score then name; when nothing adds coverage, the rest by score."""
    if not cands:
        return []
    tier = cost_tier or globals()["cost_tier"]
    pool = [sorted(cands, key=lambda m: (-scores[m], m))[0]]
    while len(pool) < size and len(pool) < len(cands):
        rest = [m for m in cands if m not in pool]
        m = prefer_cost_free(rest, pool, vals, scores, cost_tier=tier)
        if m is None:  # nothing allowed adds coverage: fill by score, cost-free moves before cost moves
            m = sorted(rest, key=lambda x: (tier(x) is not None, -scores[x], x))[0]
        pool.append(m)
    return pool


def _rank_key(combo, vals, scores):
    """Coverage, then the standalone sum, then name (today's key; a marginal-sum tie-break was tried and dropped: a filler that
    backs nothing up maximises the other moves' marginals, so it rewarded the weakest filler)."""
    return (-_cov(combo, vals), -sum(scores[m] for m in combo), combo)


def rank_sets(pool: list[str], vals, scores, size: int = 4) -> list[tuple[str, ...]]:
    """Every `size`-move combination of the pool, best first by coverage, the standalone sum, name (FR-003)."""
    size = min(size, len(pool))
    return sorted(itertools.combinations(sorted(pool), size), key=lambda c: _rank_key(c, vals, scores))


def _repaired(combo, cands, vals, scores, cost_tier=None) -> tuple[str, ...]:
    """Replace each dead move by the legal move with the highest marginal contribution given the other moves (cost
    preference); repeats until the set is all-live or no replacement adds coverage (each replacement raises coverage)."""
    ms = list(combo)
    changed = True
    while changed:
        changed = False
        dead = set(dead_moves(ms, vals))
        for i, m in enumerate(ms):
            if m in dead:
                others = [x for j, x in enumerate(ms) if j != i]
                r = prefer_cost_free([c for c in cands if c not in ms], others, vals, scores, cost_tier=cost_tier)
                if r is not None:
                    ms[i] = r
                    changed = True
                    break
    return tuple(sorted(ms))


FILLER_REASON = ("no live replacement left: the set's other moves already cover every League opponent; nothing else it "
                 "learns is the best choice against any of them")


def filler_reason(cands, vals, scores) -> str:
    """The reason a set keeps a dead move: nothing live beyond the two strongest moves (NO_LIVE_REASON), or the set's live
    moves cover everyone and no legal move adds coverage (FILLER_REASON)."""
    return NO_LIVE_REASON if not live_moves(cands, vals, scores) else FILLER_REASON


def display_move(m: str) -> str:
    return load_moves()[m].name if m in load_moves() else m


def choose_sets(ranked, k: int, cands, vals, scores, cost_tier=None, exclude=frozenset(), require=None, stats=None):
    """(sets, one_apart, reason) (R2, revised at implementation): every ranked combo has its dead moves replaced where a live
    legal move exists (a replacement raises coverage); the repaired sets are re-ranked by coverage; the next offered set is the
    best one at least two moves apart from those offered, unless an all-live set one move apart has strictly higher coverage
    (FR-004a). A set keeps a dead move only when no live replacement exists (filler, listed with `reason`); a set is never
    dropped for a lower-coverage all-live one. 027: repaired sets in `exclude` (sets already offered) and sets for which
    `require(set)` is false are never accepted; `stats` (a dict) counts them as "excluded" and "required". Omitted, the call
    is exactly the base-set selection of 026."""
    repaired: list[tuple[str, ...]] = []
    seen: set[tuple[str, ...]] = set()
    for combo in ranked:
        c = _repaired(combo, cands, vals, scores, cost_tier=cost_tier)
        if c not in seen:
            seen.add(c)
            repaired.append(c)
    repaired.sort(key=lambda c: _rank_key(c, vals, scores))
    repaired = [c for c in repaired if len(c) == len(ranked[0])] if ranked else repaired
    if exclude or require is not None:
        kept = []
        for c in repaired:
            if c in exclude:
                if stats is not None:
                    stats["excluded"] = stats.get("excluded", 0) + 1
            elif require is not None and not require(c):
                if stats is not None:
                    stats["required"] = stats.get("required", 0) + 1
            else:
                kept.append(c)
        repaired = kept
    accepted: list[tuple[str, ...]] = []
    one_apart: list[tuple[str, ...]] = []

    def dist(c):
        return min((len(set(c) ^ set(p)) // 2 for p in accepted), default=99)

    cov = lambda c: _cov(c, vals)  # noqa: E731
    while len(accepted) < k:
        best2 = next((c for c in repaired if c not in accepted and dist(c) >= 2), None)
        best1 = next((c for c in repaired if c not in accepted and dist(c) == 1 and not dead_moves(c, vals)), None)
        if best2 is None and best1 is None:
            break
        # FR-004a (option B): the one-apart all-live set replaces a two-apart set only when that set carries a dead move
        # and the all-live set is at least as good as its live part
        if best1 is not None and (best2 is None or (dead_moves(best2, vals) and cov(best1) >= cov(best2))):
            accepted.append(best1)
            one_apart.append(best1)
        else:
            accepted.append(best2)
    reason = filler_reason(cands, vals, scores) if any(dead_moves(c, vals) for c in accepted) else None
    return accepted, one_apart, reason


def boost_score(const_member: str, move_const: str) -> float | None:
    eff = load_moves()[move_const].effect.removeprefix("BATTLE_EFFECT_")
    boosts = expectimax_self_boosts().get(eff)
    if not boosts:
        return None
    sp = MS.by_constant()[const_member]
    main = "atk" if sp.base_stats["atk"] >= sp.base_stats["spa"] else "spa"
    return (boosts.get(main, 0) + 0.5 * boosts.get("spe", 0)
            + 0.25 * (boosts.get("def", 0) + boosts.get("spd", 0)))


@dataclass
class MemberCandidates:
    species: str
    variant: Variant
    ref_level: int
    movesets: list[tuple[str, ...]]  # attack movesets (screened by greedy), best first
    setup_moveset: tuple[str, ...] | None  # tested by expectimax2 (run.py setup check)
    items: dict[tuple[str, ...], list[str | None]]  # moveset -> held-item candidates (item keys)
    ranked: list[tuple[str, ...]] = field(default_factory=list)  # all combos, best first (repair order)
    pool: list[str] = field(default_factory=list)
    pruned: dict[str, str] = field(default_factory=dict)
    scores: dict[str, float] = field(default_factory=dict)
    variable_offered: list[str] = field(default_factory=list)  # 024: the member's legal offered variable-power moves
    extras: int = 0  # how many of `movesets` are appended sets (024 variable-power and 025 item-conditioned): the last `extras`
    items_extra: dict[tuple[str, ...], list[str]] = field(default_factory=dict)  # 025: appended items per base/024 set
    item_extras: dict[tuple[str, ...], str] = field(default_factory=dict)  # 025: item-conditioned extra set -> its item
    extra_kind: dict[tuple[str, ...], str] = field(default_factory=dict)  # appended set -> variable_power | accuracy_item | crit_item
    extras_by_kind: dict[str, int] = field(default_factory=dict)
    dead_moves: dict[tuple[str, ...], list[str]] = field(default_factory=dict)  # 026: per offered base set (expected empty)
    no_live_reason: str | None = None  # 026: set when a set with dead moves was accepted (FR-005)
    one_apart: list[tuple[str, ...]] = field(default_factory=list)  # 026: sets accepted one move apart (FR-004a)
    unavailable: frozenset = frozenset()  # 026: moves the team allocation took away (story 3)
    filler_reasons: dict[tuple[str, ...], str] = field(default_factory=dict)  # 027: per offered set keeping a dead move
    dropped_extras: dict[str, dict] = field(default_factory=dict)  # 027: per extra kind offered fewer than k: {offered, reason}
    # 043 (research R2 to R4): present only with status_offers on (R8); None / empty when off
    status_offers: bool = False
    role: dict | None = None
    role_sets: list = field(default_factory=list)  # RoleSet, in shape order
    status_values: dict[str, float] = field(default_factory=dict)
    role_reason: str | None = None  # why a member has no role set
    # 044a (research R3, R4; data-model.md): present only with field_offers on; empty when off
    field_offers: bool = False
    weather_sets: dict[str, tuple[str, ...]] = field(default_factory=dict)  # weather -> the move last, three attacks first
    weather_attacks: dict[str, dict[int, tuple[str, ...]]] = field(default_factory=dict)  # weather -> n -> best n attacks
    weather_gain: dict[str, float] = field(default_factory=dict)  # g_w
    setter_gain: dict[str, float] = field(default_factory=dict)  # s_w
    screen_options: list = field(default_factory=list)  # [(moves, value, loss)], best value - loss first
    # 045 (research R1 to R4; data-model.md): present only with heal_offers (and status_offers) on; empty when off
    heal_offers: bool = False
    heal_moves: list = field(default_factory=list)  # [(move, value at Big Root's factor; Wish unraised)], best first
    sleep_offer: tuple | None = None  # (best sleep move, the sleep set's value at Big Root's factor) when it learns Dream Eater
    best_attacks: dict[int, tuple[str, ...]] = field(default_factory=dict)  # n -> its best n attacks (no weather), n = 1 to 3

    def summary(self) -> dict:
        return {"species": self.species, "variant": self.variant.key, "ref_level": self.ref_level,
                "variable_offered": list(self.variable_offered), "extras": self.extras,
                "dead_moves": {"|".join(k): v for k, v in self.dead_moves.items()},
                "no_live_reason": self.no_live_reason, "one_apart": [list(x) for x in self.one_apart],
                "unavailable": sorted(self.unavailable),
                "filler_reasons": {"|".join(k): v for k, v in self.filler_reasons.items()},
                "dropped_extras": dict(self.dropped_extras),
                "extras_by_kind": dict(self.extras_by_kind),
                "items_extra": {"|".join(k): v for k, v in self.items_extra.items()},
                "item_extras": {"|".join(k): v for k, v in self.item_extras.items()},
                "movesets": [list(m) for m in self.movesets],
                "setup_moveset": list(self.setup_moveset) if self.setup_moveset else None,
                "items": {"|".join(k): v for k, v in self.items.items()},
                "ranked_count": len(self.ranked),
                "pool": self.pool, "pruned": self.pruned,
                "scores": {k: round(v, 1) for k, v in self.scores.items()},
                **({"role": dict(self.role), "role_sets": [rs.to_json() for rs in self.role_sets],
                    "status_values": {k: round(v, 3) for k, v in self.status_values.items()},
                    "role_reason": self.role_reason} if self.status_offers else {}),
                **({"weather_sets": {w: list(m) for w, m in self.weather_sets.items()},
                    "weather_attacks": {w: {str(n): list(m) for n, m in d.items()} for w, d in self.weather_attacks.items()},
                    "weather_gain": {w: round(v, 4) for w, v in self.weather_gain.items()},
                    "setter_gain": {w: round(v, 4) for w, v in self.setter_gain.items()},
                    "screen_options": [[list(m), v, lo] for m, v, lo in self.screen_options]} if self.field_offers else {}),
                **({"heal_moves": [[m, v] for m, v in self.heal_moves],
                    "sleep_offer": list(self.sleep_offer) if self.sleep_offer else None,
                    "best_attacks": {str(n): list(m) for n, m in self.best_attacks.items()}} if self.heal_offers else {})}


_ITEM_COPIES: dict[tuple[int, str], int | str] = {}


def _item_copies(led, const: str) -> int | str:
    k = (id(led), const)
    if k not in _ITEM_COPIES:
        _ITEM_COPIES[k] = led.item_copies(const)
    return _ITEM_COPIES[k]


def _item_for_effect(effect: str, led) -> str | None:
    """025: the offerable item with `effect` (a pre-Champion copy, not single-use): unlimited copies first, then by key."""
    found = []
    for it in load_items().values():
        if it.hold_effect == effect and _item_copies(led, it.const) != 0 and not is_excluded_single_use(it.key):
            found.append((_item_copies(led, it.const) != MS.UNLIMITED, it.key))
    return sorted(found)[0][1] if found else None


RESIST_BERRY_COUNT = 2  # 029: berries offered per member (owner's decision 2026-11-23)

# 031: King's Rock / Razor Fang (HOLD_EFFECT_SOMETIMES_FLINCH, 10% per hit of a move with the flag below, every hit of a
# multi-hit move; battle_controller_player.c CheckExtraFlinch). Identical items are ONE option with a copy count (dominance
# assessment 2026-11-13): candidates name the first of the group; realize gives a later holder the next affordable one.
KINGS_ROCK_FLAG = "MOVE_FLAG_TRIGGERS_KINGS_ROCK"
FLINCH_ITEM_EFFECT = "HOLD_EFFECT_SOMETIMES_FLINCH"
FLINCH_ITEM = "kings_rock"
EQUIVALENT_ITEMS = {"kings_rock": ("kings_rock", "razor_fang")}
_MULTI_HIT_EFFECTS = ("MULTI_HIT", "HIT_TWICE", "TWICE")


def kings_rock_affected(move: str) -> bool:
    return KINGS_ROCK_FLAG in (load_moves()[move].flags or [])


def kings_rock_multi_hit(move: str) -> bool:
    """031: an affected move that hits more than once (15 moves; Triple Kick has no flag)."""
    r = load_moves()[move]
    return kings_rock_affected(move) and any(x in r.effect for x in _MULTI_HIT_EFFECTS)


def _berry_effect(type_const: str) -> str:
    if type_const == "TYPE_NORMAL":
        return "HOLD_EFFECT_WEAKEN_NORMAL"
    t = type_const.removeprefix("TYPE_")
    return f"HOLD_EFFECT_WEAKEN_SE_{'FIGHT' if t == 'FIGHTING' else t}"


# 029: abilities that make the holder immune to a move type in Platinum (battle_lib.c ability immunities); a type is skipped
# in the berry ranking only when every ability the species can have is immune to it.
_ABILITY_IMMUNE_TYPES = {
    "ABILITY_LEVITATE": "TYPE_GROUND", "ABILITY_FLASH_FIRE": "TYPE_FIRE", "ABILITY_VOLT_ABSORB": "TYPE_ELECTRIC",
    "ABILITY_MOTOR_DRIVE": "TYPE_ELECTRIC", "ABILITY_WATER_ABSORB": "TYPE_WATER", "ABILITY_DRY_SKIN": "TYPE_WATER",
}


def _ability_immune(me, move_type: str) -> bool:
    abilities = [a for a in me.abilities if a]
    return bool(abilities) and all(_ABILITY_IMMUNE_TYPES.get(a) == move_type for a in abilities)


def resist_berry_ranking(const_member: str, level: int, led) -> list[tuple[str, float]]:
    """029 (FR-006, research R5): the resist berries with a pre-Champion copy, ranked by the damage they would block over the
    League's stored parties: for each League mon (Elite Four weight 1, Cynthia 2) and each of its damaging moves that hits the
    member super-effectively (or any Normal move, for Chilan), a threat = power x accuracy x the mon's STAB weight x its base
    attacking stat for the move's category x the type multiplier against the member, divided by the member's base Defense
    (physical) or Special Defense (special), so a member with high Defense and low Special Defense ranks special threats higher;
    per mon and berry type the largest threat; per berry type the weighted sum, halved (the damage the berry blocks). Ties by
    the berry's key. A type every one of the species' abilities is immune to (Levitate: Ground) is skipped. `level` is part of the signature for the candidate call sites; the ranking uses base stats."""
    mv = load_moves()
    me = MS.by_constant()[const_member]
    data = json.loads(TRAINERS_JSON.read_text())["trainers"]
    by_key = {t["key"]: t for t in data}
    blocked: dict[str, float] = {}
    for k in GAUNTLET_KEYS:
        w = CHAMPION_WEIGHT if k.startswith("champion") else 1.0
        for mon in by_key[k]["party"]:
            opp = MS.by_constant()[mon["species"]]
            best: dict[str, float] = {}
            for m in mon.get("moves") or []:
                rec = mv.get(m)
                if rec is None or not is_attack(rec):
                    continue
                mult = type_mult(rec.type, me.types)
                if _ability_immune(me, rec.type):
                    continue
                if not (mult > 1 or (rec.type == "TYPE_NORMAL" and mult > 0)):
                    continue
                physical = rec.category == "CLASS_PHYSICAL"
                atk = opp.base_stats["atk" if physical else "spa"]
                dfn = me.base_stats["def" if physical else "spd"]
                acc = 1.0 if rec.accuracy == 0 else rec.accuracy / 100
                stab = STAB_WEIGHT if rec.type in opp.types else 1.0
                threat = rec.power * acc * stab * atk / dfn * mult
                eff = _berry_effect(rec.type)
                best[eff] = max(best.get(eff, 0.0), threat)
            for eff, v in best.items():
                blocked[eff] = blocked.get(eff, 0.0) + w * v / 2
    out = []
    for eff, v in blocked.items():
        item = _item_for_effect(eff, led)
        if item:
            out.append((item, v))
    return sorted(out, key=lambda kv: (-kv[1], kv[0]))


# 033: Lum Berry (HOLD_EFFECT_STATUS_RESTORE, battle_lib.c:5052): cures the holder's first major status or confusion once.
# Offered (last) to a member that at least one League status move the battle player models can affect (research R4); the
# single-status berries are never offered (dominated by Lum: the dominance assessment, 2026-11-13).
LUM_EFFECT = "HOLD_EFFECT_STATUS_RESTORE"
_LEAGUE_STATUS_EFFECTS = {
    "BATTLE_EFFECT_STATUS_SLEEP": "slp", "BATTLE_EFFECT_STATUS_PARALYZE": "par", "BATTLE_EFFECT_STATUS_POISON": "psn",
    "BATTLE_EFFECT_STATUS_BADLY_POISON": "tox", "BATTLE_EFFECT_STATUS_BURN": "brn", "BATTLE_EFFECT_STATUS_SLEEP_NEXT_TURN": "slp",
}
# Abilities that block a status in Platinum (the battle player's statusImmune, sim/policy/expectimax2.mjs); counted only when
# every ability the species can have blocks it (029's convention).
_STATUS_IMMUNE_ABILITIES = {
    "slp": {"ABILITY_INSOMNIA", "ABILITY_VITAL_SPIRIT"}, "par": {"ABILITY_LIMBER"},
    "psn": {"ABILITY_IMMUNITY"}, "tox": {"ABILITY_IMMUNITY"}, "brn": {"ABILITY_WATER_VEIL"},
}


@cache
def league_status_moves() -> tuple[tuple[str, str], ...]:
    """033: (move, status) for each League party move whose effect the battle player models as setting a status."""
    mv = load_moves()
    by_key = {t["key"]: t for t in json.loads(TRAINERS_JSON.read_text())["trainers"]}
    found = set()
    for k in GAUNTLET_KEYS:
        for mon in by_key[k]["party"]:
            for m in mon.get("moves") or []:
                rec = mv.get(m)
                if rec is not None and rec.effect in _LEAGUE_STATUS_EFFECTS:
                    found.add((m, _LEAGUE_STATUS_EFFECTS[rec.effect]))
    return tuple(sorted(found))


def _status_can_land(me, move: str, status: str) -> bool:
    types = set(me.types)
    if status in ("psn", "tox") and types & {"TYPE_POISON", "TYPE_STEEL"}:
        return False
    if status == "brn" and "TYPE_FIRE" in types:
        return False
    if status == "par" and load_moves()[move].type == "TYPE_ELECTRIC" and "TYPE_GROUND" in types:
        return False
    abilities = [a for a in me.abilities if a]
    return not (abilities and all(a in _STATUS_IMMUNE_ABILITIES[status] for a in abilities))


def lum_offered(const_member: str) -> bool:
    """033 (FR-007): at least one League status move the player models can affect the member (type and ability immunities)."""
    me = MS.by_constant()[const_member]
    return any(_status_can_land(me, m, st) for m, st in league_status_moves())


# 034: the Choice items (battle_lib.c:6724 Attack / Special Attack x1.5, :1248 Speed x1.5; each locks its holder to the first
# move it uses, :2307). Specs has one pre-Champion copy; Band and Scarf only after the Champion (the post-game items option).
CHOICE_SPATK_EFFECT = "HOLD_EFFECT_CHOICE_SPATK"
CHOICE_ATK_EFFECT = "HOLD_EFFECT_CHOICE_ATK"
CHOICE_SPEED_EFFECT = "HOLD_EFFECT_CHOICE_SPEED"
CHOICE_SPECS = "choice_specs"
# 035: Metronome (HOLD_EFFECT_BOOST_REPEATED, param 10): damage x(10 + count)/10 for consecutive uses of one move
# (battle_script.c:1350, battle_lib.c:6160); unlimited copies before the Champion (Veilstone Game Corner).
BOOST_REPEATED_EFFECT = "HOLD_EFFECT_BOOST_REPEATED"
# 036 (H5): Zoom Lens (x1.2 accuracy when moving second, battle_controller_player.c:2963), Quick Claw (20% to move first,
# battle_lib.c:1278), Black Sludge (Poison types heal 1/16, others lose 1/8, battle_lib.c:4939); unlimited copies.
ZOOM_LENS_EFFECT = "HOLD_EFFECT_ACCURACY_UP_SLOWER"
QUICK_CLAW_EFFECT = "HOLD_EFFECT_SOMETIMES_PRIORITY"
BLACK_SLUDGE_EFFECT = "HOLD_EFFECT_HP_RESTORE_PSN_TYPE"
# 037 (H5): Light Ball (Pikachu's move power x2, battle_lib.c:6748; unlimited: wild Pikachu, Trophy Garden) and Big Root (drain heals
# x130/100, the heal subscripts; 1 copy: Route 214), offered for every move the game boosts (owner, 2026-12-02); the player values it
# only on the draining attacks until the status-move work.
LIGHT_BALL_EFFECT = "HOLD_EFFECT_PIKA_SPATK_UP"
BIG_ROOT_EFFECT = "HOLD_EFFECT_LEECH_BOOST"
BIG_ROOT_MOVES = frozenset({"MOVE_ABSORB", "MOVE_MEGA_DRAIN", "MOVE_GIGA_DRAIN", "MOVE_LEECH_LIFE", "MOVE_DRAIN_PUNCH",
                            "MOVE_DREAM_EATER", "MOVE_LEECH_SEED", "MOVE_INGRAIN", "MOVE_AQUA_RING"})


def _strongest_attack(const_member: str, moveset, level: int) -> str | None:
    """014's measure: the set's attack (or offered variable-power move) with the largest summed move value; ties by key."""
    attacks = [m for m in moveset if is_attack(load_moves()[m]) or m in OFFERED_VARIABLE]
    return max(attacks, key=lambda m: (sum(move_value(const_member, m, level)), m)) if attacks else None


def extra_item_candidates(const_member: str, moveset: tuple[str, ...], led, level: int = 100) -> list[str]:
    """025 (H4): items appended after today's candidates for a moveset: the ACCURACY_UP item when any attack can miss
    (0 < accuracy < 100), then the CRITRATE_UP item when the set has an attack; each only with a pre-Champion copy.
    028: then the HP_RESTORE_ON_DMG item (Shell Bell) when the set has an attack; it heals in proportion to damage dealt,
    so it re-ranks no move and gets no item-conditioned extra sets. 029: then the member's top two resist berries
    (`resist_berry_ranking`); defensive, so they re-rank no move either. 031: King's Rock for a set with
    an affected move. 033: then Lum Berry, last, for a member a League status move can affect (`lum_offered`), whatever the set.
    034: then Choice Specs (strongest attack special) or Band (physical), then Scarf, each only with a copy.
    035: then Metronome, last, for any set with an attack. 036: then Zoom Lens (an attack that can miss), Quick Claw (an attack),
    Black Sludge (a Poison-type member, any set). 037: then Light Ball (Pikachu, any set) and Big Root (a set with a move it
    boosts: the draining attacks, Dream Eater, Leech Seed, Ingrain, Aqua Ring)."""
    mv = load_moves()
    attacks = [m for m in moveset if is_attack(mv[m]) or m in OFFERED_VARIABLE]
    out: list[str] = []
    if any(0 < mv[m].accuracy < 100 for m in attacks):
        it = _item_for_effect(ACCURACY_UP_EFFECT, led)
        if it:
            out.append(it)
    if attacks:
        it = _item_for_effect(CRITRATE_UP_EFFECT, led)
        if it:
            out.append(it)
        it = _item_for_effect(HP_RESTORE_ON_DMG_EFFECT, led)  # 028
        if it:
            out.append(it)
        # 029: the member's top resist berries by the League damage they would block (none when nothing threatens it)
        out.extend(k for k, _ in resist_berry_ranking(const_member, 100, led)[:RESIST_BERRY_COUNT])
    # 031: the flinch item, last, for a set with a move it affects (it adds a 10% flinch per hit; re-ranks no move)
    if any(kings_rock_affected(m) for m in moveset) and _item_copies(led, "ITEM_KINGS_ROCK") != 0:
        out.append(FLINCH_ITEM)
    # 033: Lum Berry, last, for a member a League status move the player models can affect
    if lum_offered(const_member):
        it = _item_for_effect(LUM_EFFECT, led)
        if it:
            out.append(it)
    # 034: then the Choice items: Specs for a set whose strongest attack is special, Band when physical (014's measure), Scarf for
    # any set with an attack; each only with a copy (Band and Scarf: the post-game items option)
    best = _strongest_attack(const_member, moveset, level)
    if best is not None:
        cat = load_moves()[best].category
        for eff in ((CHOICE_SPATK_EFFECT,) if cat == "CLASS_SPECIAL" else (CHOICE_ATK_EFFECT,) if cat == "CLASS_PHYSICAL" else ()) + (CHOICE_SPEED_EFFECT,):
            it = _item_for_effect(eff, led)
            if it:
                out.append(it)
        # 035: then Metronome, last, for any set with an attack
        it = _item_for_effect(BOOST_REPEATED_EFFECT, led)
        if it:
            out.append(it)
        # 036: Zoom Lens for a set with an attack that can miss (025's Wide Lens test), then Quick Claw for any set with an attack
        if any(0 < mv[m].accuracy < 100 for m in attacks):
            it = _item_for_effect(ZOOM_LENS_EFFECT, led)
            if it:
                out.append(it)
        it = _item_for_effect(QUICK_CLAW_EFFECT, led)
        if it:
            out.append(it)
    # 036: Black Sludge for every set of a Poison-type member (it would only hurt another type)
    if "TYPE_POISON" in MS.by_constant()[const_member].types:
        it = _item_for_effect(BLACK_SLUDGE_EFFECT, led)
        if it:
            out.append(it)
    # 037: Light Ball for every set of a Pikachu (no effect on Pichu or Raichu), then Big Root for a set with a move it boosts
    if const_member == "SPECIES_PIKACHU":
        it = _item_for_effect(LIGHT_BALL_EFFECT, led)
        if it:
            out.append(it)
    if any(m in BIG_ROOT_MOVES for m in moveset):
        it = _item_for_effect(BIG_ROOT_EFFECT, led)
        if it:
            out.append(it)
    return out


def held_item_candidates(const_member: str, moveset: tuple[str, ...], led,
                         team: tuple[str, ...] | None = None, level: int = 100) -> list[str | None]:
    """Held items worth trying: the best HP berry, a boost for the strongest attack, and (003 FR-009)
    Leftovers when this team may hold it: a wild holder (Munchlax / Snorlax) is on the team, or a
    non-holder copy exists (post-game items rule). `team` is the six SPECIES_* of the job.
    Then (014), for a moveset with an attack, the damage boosters with a copy: Expert Belt, and the
    physical / special booster matching the strongest attack's category; existing items keep their places.
    An item used up when it triggers is never offered unless it is a berry (013; the decomp reader
    platsim.decomp.item_use decides), whichever branch above proposed it."""
    from platsim.availability.ledger import TEAM_GATED_ITEMS, team_item_copies

    items = load_items()
    out: list[str | None] = []
    berries = sorted((it for it in items.values() if it.hold_effect == HP_BERRY_EFFECT
                      and _item_copies(led, it.const) != 0), key=lambda it: (-it.effect_param, it.key))
    if berries:
        out.append(berries[0].key)
    attacks = [m for m in moveset if is_attack(load_moves()[m]) or m in OFFERED_VARIABLE]  # 024
    if attacks:
        best = _strongest_attack(const_member, moveset, level)  # 034: the shared 014 measure
        t = load_moves()[best].type
        effs = set(type_boost_items().get(t, []))
        boosts = [it for it in items.values() if it.hold_effect in effs and _item_copies(led, it.const) != 0
                  and it.hold_effect not in EXP_HOLD_EFFECTS]
        boosts.sort(key=lambda it: (_item_copies(led, it.const) != MS.UNLIMITED, -it.effect_param, it.key))
        if boosts:
            out.append(boosts[0].key)
    if team is not None:
        for const in TEAM_GATED_ITEMS:
            if team_item_copies(led, const, team) != 0:
                out.append(items[const].key)
    if attacks:
        for eff in (POWER_UP_SE, POWER_UP_BY_CLASS.get(load_moves()[best].category)):
            for it in sorted((it for it in items.values() if it.hold_effect == eff
                              and _item_copies(led, it.const) != 0), key=lambda it: it.key):
                if it.key not in out:
                    out.append(it.key)
    out = [it for it in out if not is_excluded_single_use(it)]
    return out or [None]


# ---------------------------------------------------------------------------------------------------------------------
# 043: roles and role-based status-move offers (specs/043-role-status-offers, research R1 to R5). Search tuning, not game facts:
# the role rule, its thresholds, the move values and the set shapes only decide which sets the role check (run.py) plays;
# adoption is decided by paired battles.

ROLE_BULKY_MIN = 80  # R2: offence below this (and not the highest stat) makes a Support member
DOUBLING_ABILITIES = frozenset({"ABILITY_HUGE_POWER", "ABILITY_PURE_POWER"})  # R2: Attack doubled for the role rule
ROLE_BOUND = {"attacker": 2, "bulky": 3, "support": 3}  # clarify Q2: role sets tested per member (the setup set counts)
ROLE_MAX_STATUS = {"attacker": 1, "bulky": 2, "support": 4}  # FR-003
ROLE_KEEP = 6  # R4: shapes kept per member (the bound plus fallbacks for sets the copies make unbuildable)


def role_of(const_member: str) -> dict:
    """R2: Attacker if offence >= max(HP, Def, SpD); else Bulky attacker if offence >= ROLE_BULKY_MIN; else Support. Offence =
    max(Atk', SpA), Atk' = 2 x Atk when the species can have Huge Power or Pure Power. Speed is not compared."""
    sp = MS.by_constant()[const_member]
    b = sp.base_stats
    doubled = next((a for a in sp.abilities if a in DOUBLING_ABILITIES), None)
    atk = 2 * b["atk"] if doubled else b["atk"]
    offence = max(atk, b["spa"])
    bulk = max(b["hp"], b["def"], b["spd"])
    role = "attacker" if offence >= bulk else "bulky" if offence >= ROLE_BULKY_MIN else "support"
    return {"role": role, "offence": offence, "bulk_max": bulk, "doubled_by": doubled}


@cache
def expectimax_foe_drops() -> dict[str, dict[str, int]]:
    """Effect name (without BATTLE_EFFECT_) -> stat stages, parsed from expectimax2.mjs FOE_DROPS (as SELF_BOOSTS above)."""
    text = EXPECTIMAX2.read_text()
    body = text[text.index("const FOE_DROPS = {"):]
    body = body[:body.index("};")]
    out = {}
    for name, stats in re.findall(r"(\w+): \{([^}]*)\}", body):
        out[name] = {k: int(v) for k, v in re.findall(r"(\w+): (-?\d+)", stats)}
    if not out:
        raise RuntimeError("FOE_DROPS not found in sim/policy/expectimax2.mjs")
    return out


# R1: the status effects the battle player models with an effect, by group (decomp effect names without BATTLE_EFFECT_).
INFLICT_STATUS = {"STATUS_SLEEP": "slp", "STATUS_PARALYZE": "par", "STATUS_POISON": "psn", "STATUS_BADLY_POISON": "tox",
                  "STATUS_BURN": "brn", "STATUS_SLEEP_NEXT_TURN": "yawn"}
HEAL_RANK = {"RESTORE_HALF_HP": 3, "HEAL_HALF_REMOVE_FLYING_TYPE": 3, "HEAL_HALF_MORE_IN_SUN": 2, "REST": 1}  # R3: fixed order
PROTECT_RANK = {"MOVE_PROTECT": 2, "MOVE_DETECT": 1}  # R3: Protect (10 PP) before Detect (5 PP)
# Leaf weights of sim/policy/expectimax2.mjs (LEAF EVALUATION), in full-HP-bar units: the status penalties and the stage weights.
STATUS_PENALTY = {"slp": 0.25, "par": 0.15, "brn": 0.15, "psn": 0.08, "tox": 0.12}
STAGE_WEIGHT = {"atk": 0.10, "spa": 0.10, "spe": 0.05, "def": 0.04, "spd": 0.04}
# R3 (amended in implementation, 2026-12-07): the residual damage a status deals over STATUS_STAY turns of the foe's stay, added to
# the leaf penalty, which alone ranks Sing above Toxic (the leaf sees only two turns): poison and burn 1/8 a turn, bad poison n/16.
STATUS_STAY = 4
STATUS_RESIDUAL = {"psn": STATUS_STAY / 8, "brn": STATUS_STAY / 8, "tox": sum(range(1, STATUS_STAY + 1)) / 16}
_ABILITY_BLOCKS = {"slp": {"ABILITY_INSOMNIA", "ABILITY_VITAL_SPIRIT"}, "par": {"ABILITY_LIMBER"},
                   "psn": {"ABILITY_IMMUNITY"}, "tox": {"ABILITY_IMMUNITY"}, "brn": {"ABILITY_WATER_VEIL"}}


def status_group(move_const: str) -> str | None:
    """R1: the move's group (setup, inflict, heal, protect, rocks, tspikes, drop2) or None (not offered by 043)."""
    rec = load_moves()[move_const]
    if rec.category != "CLASS_STATUS":
        return None
    e = rec.effect.removeprefix("BATTLE_EFFECT_")
    if e in expectimax_self_boosts() or e == "MAX_ATK_LOSE_HALF_MAX_HP":
        return "setup"
    if e in INFLICT_STATUS:
        return "inflict"
    if e in HEAL_RANK:
        return "heal"
    if e == "PROTECT":
        return "protect"
    if e == "STEALTH_ROCK":
        return "rocks"
    if e == "TOXIC_SPIKES":
        return "tspikes"
    if e in expectimax_foe_drops() and e.endswith("_2"):  # owner: one-stage drops are not offered
        return "drop2"
    return None


class _LeagueMon(NamedTuple):
    trainer: str
    species: str
    types: tuple[str, ...]
    ability: str | None
    weight: float
    base: dict


@cache
def _league_mons() -> tuple[_LeagueMon, ...]:
    """The gauntlet's mons with their own ability as trainers.json records it (R3)."""
    data = json.loads(TRAINERS_JSON.read_text())["trainers"]
    by_key = {t["key"]: t for t in data}
    out = []
    for k in GAUNTLET_KEYS:
        w = CHAMPION_WEIGHT if k.startswith("champion") else 1.0
        for mon in by_key[k]["party"]:
            sp = MS.by_constant()[mon["species"]]
            out.append(_LeagueMon(k, mon["species"], tuple(sp.types), mon.get("ability"), w, dict(sp.base_stats)))
    return tuple(out)


def _grounded(o: _LeagueMon) -> bool:
    return "TYPE_FLYING" not in o.types and o.ability != "ABILITY_LEVITATE"


def _can_inflict(o: _LeagueMon, move_const: str, status: str) -> bool:
    """The player's immunities (expectimax2.mjs statusMove / statusImmune) for the League mon's own ability."""
    s = "slp" if status == "yawn" else status
    if s in ("psn", "tox") and set(o.types) & {"TYPE_POISON", "TYPE_STEEL"}:
        return False
    if s == "brn" and "TYPE_FIRE" in o.types:
        return False
    if load_moves()[move_const].type == "TYPE_ELECTRIC" and "TYPE_GROUND" in o.types and s == "par":
        return False
    return o.ability not in _ABILITY_BLOCKS[s]


def status_value(const_member: str, move_const: str, level: int = 100) -> float:
    """R3: the move's value in leaf units summed over the League (Elite Four 1, Cynthia 2). Orders moves inside a group and picks
    an Attacker's utility move; never decides adoption. 0 = no League mon affected (not offered)."""
    rec = load_moves()[move_const]
    e = rec.effect.removeprefix("BATTLE_EFFECT_")
    g = status_group(move_const)
    acc = 1.0 if rec.accuracy == 0 else rec.accuracy / 100
    mons = _league_mons()
    if g == "inflict":
        st = INFLICT_STATUS[e]
        tot = 0.0
        for o in mons:
            if not _can_inflict(o, move_const, st):
                continue
            pen = STATUS_PENALTY["slp"] * 0.5 if st == "yawn" else STATUS_PENALTY[st]
            if st == "brn" and o.base["atk"] > o.base["spa"]:
                pen = 0.30
            tot += o.weight * acc * (pen + STATUS_RESIDUAL.get(st, 0.0))
        return tot
    if g == "rocks":
        return sum(o.weight * min(0.5, type_mult("TYPE_ROCK", o.types) / 8) for o in mons if o.ability != "ABILITY_MAGIC_GUARD")
    if g == "tspikes":
        tot = 0.0
        for k in GAUNTLET_KEYS:
            party = [o for o in mons if o.trainer == k]
            hit = sum(o.weight * (STATUS_PENALTY["psn"] + STATUS_RESIDUAL["psn"]) for o in party if _grounded(o)
                      and not set(o.types) & {"TYPE_POISON", "TYPE_STEEL"} and o.ability not in ("ABILITY_IMMUNITY", "ABILITY_MAGIC_GUARD"))
            clears = any(_grounded(o) and "TYPE_POISON" in o.types for o in party)
            tot += hit / 2 if clears else hit
        return tot
    if g == "drop2":
        (stat, stages), = expectimax_foe_drops()[e].items()
        me = MS.by_constant()[const_member].base_stats
        r = role_of(const_member)
        physical = (2 * me["atk"] if r["doubled_by"] else me["atk"]) >= me["spa"]
        w = STAGE_WEIGHT[stat] * -stages
        if stat == "def":
            return sum(o.weight * w * acc for o in mons) if physical else 0.0
        if stat == "spd":
            return 0.0 if physical else sum(o.weight * w * acc for o in mons)
        if stat == "atk":
            return sum(o.weight * w * acc for o in mons if o.base["atk"] > o.base["spa"])
        if stat == "spe":
            mine = _member_speed(const_member, level)
            return sum(o.weight * w * acc for o, lo in zip(mons, league_opponents()) if _opponent_speed(lo) > mine)
        return 0.0
    if g == "heal":
        return float(HEAL_RANK[e])
    if g == "protect":
        return float(PROTECT_RANK.get(move_const, 0))
    if g == "setup":
        return boost_score(const_member, move_const) or 0.0
    return 0.0


def offered_status_moves(const_member: str, legal, level: int) -> dict[str, list[str]]:
    """R1/R3: the member's legal offered status moves by group, best first (value, then key); a move valued 0 is not offered
    (no League mon affected; for setup: evasion, which today's scoring never chooses)."""
    out: dict[str, list[tuple[float, str]]] = {}
    for m in legal:
        g = status_group(m)
        if g is None:
            continue
        v = status_value(const_member, m, level)
        if v > 0:
            out.setdefault(g, []).append((v, m))
    return {g: [m for _, m in sorted(xs, key=lambda x: (-x[0], x[1]))] for g, xs in out.items()}


# R4: the shapes per role, in order. Slots: "setup", "heal", "protect", "inflict", "hazard" (the better of rocks / tspikes),
# "drop2", "utility" / "utility2" (the best / second inflict, rocks or tspikes move by value). The number = attacks.
ROLE_SHAPES = {
    "attacker": [("setup",), ("utility",), ("utility2",)],
    "bulky": [("heal", "utility"), ("heal", "setup"), ("utility", "protect"), ("heal", "protect"), ("utility2", "heal"),
              ("utility",)],
    "support": [("heal", "inflict", "protect", "hazard"), ("heal", "inflict", "protect"), ("heal", "inflict", "hazard"),
                ("heal", "inflict", "drop2"), ("heal", "inflict"), ("heal", "protect")],
}


@dataclass(frozen=True)
class RoleSet:
    shape: str
    moves: tuple[str, ...]
    status: tuple[tuple[str, str], ...]  # (slot, move)

    def to_json(self) -> dict:
        return {"shape": self.shape, "moves": list(self.moves), "status": {s: m for s, m in self.status}}


def _slot_moves(const_member: str, offered: dict[str, list[str]], level: int) -> dict[str, str]:
    """The move filling each shape slot (R4), or no entry when the member cannot fill it."""
    out: dict[str, str] = {}
    for g in ("setup", "heal", "protect", "inflict", "drop2"):
        if offered.get(g):
            out[g] = offered[g][0]
    hz = [(status_value(const_member, offered[g][0], level), offered[g][0]) for g in ("rocks", "tspikes") if offered.get(g)]
    if hz:
        out["hazard"] = sorted(hz, key=lambda x: (-x[0], x[1]))[0][1]
    util = sorted(((status_value(const_member, m, level), m) for g in ("inflict", "rocks", "tspikes") for m in offered.get(g, [])),
                  key=lambda x: (-x[0], x[1]))
    if util:
        out["utility"] = util[0][1]
    if len(util) > 1:
        out["utility2"] = util[1][1]
    return out


def _best_attacks(n: int, pool: list[str], cands, vals, scores) -> tuple[str, ...]:
    """The best-coverage n-move subset of the member's attack pool, dead moves repaired (today's setup set's rule, 026)."""
    n = min(n, len(pool))
    if n <= 0:
        return ()
    best = min(((-coverage([vals[m] for m in c]), c) for c in itertools.combinations(sorted(pool), n)))[1]
    return _repaired(best, cands, vals, scores) if n >= 2 else tuple(best)


def _role_sets(const: str, role: str, offered: dict[str, list[str]], pool, cands, vals, scores, setup, level: int) -> list[RoleSet]:
    """R4: the member's role sets, shape by shape; a shape the member cannot fill is skipped; sets equal in status moves to an
    earlier one, or naming one move twice, are dropped; at most ROLE_KEEP. An Attacker's setup shape is today's setup set."""
    slots = _slot_moves(const, offered, level)
    out: list[RoleSet] = []
    seen: set[frozenset] = set()
    for shape in ROLE_SHAPES[role]:
        if role == "attacker" and shape == ("setup",):
            if setup:
                boost = next(m for m in setup if status_group(m) == "setup")
                key = frozenset({boost})
                if key not in seen:
                    seen.add(key)
                    out.append(RoleSet("setup", tuple(setup), (("setup", boost),)))
            continue
        if any(x not in slots for x in shape):
            continue
        st = tuple((x, slots[x]) for x in shape)
        key = frozenset(m for _, m in st)
        if len(key) < len(st) or key in seen:
            continue
        seen.add(key)
        atk = _best_attacks(4 - len(st), pool, cands, vals, scores)
        moves = tuple(sorted(atk, key=lambda m: (-scores.get(m, 0), m))) + tuple(m for _, m in st)
        out.append(RoleSet("+".join(shape), moves, st))
        if len(out) >= ROLE_KEEP:
            break
    return out


def member_candidates(const: str, variant: Variant, ref_level: int, led, k: int = K_MOVESETS,
                      team: tuple[str, ...] | None = None, unavailable: frozenset = frozenset(),
                      status_offers: bool = True, field_offers: bool = True, heal_offers: bool = True) -> MemberCandidates:
    level = max(ref_level, min(o.min_level for o in variant.options(led)))
    legal = [m for m in legal_moves(variant, level, led) if m not in unavailable]
    attacks, dropped = prune(legal)
    # 026: one value table over the attacks and the offered variable-power moves; the pool by marginal contribution
    variable = [m for m in legal if m in OFFERED_VARIABLE]
    cands = attacks + variable
    scores = {m: sum(move_value(const, m, level)) for m in cands}
    vals = {m: move_value(const, m, level) for m in cands}
    pool = pool_by_marginal(cands, vals, scores)
    size = min(4, len(pool))
    ranked_sets = rank_sets(pool, vals, scores, size)
    combos = [(*_rank_key(c, vals, scores)[:2], c) for c in ranked_sets]
    one_apart: list[tuple[str, ...]] = []
    no_live_reason = None
    if size == 4:
        chosen, one_apart, no_live_reason = choose_sets(ranked_sets, k, cands, vals, scores)
    else:
        chosen = []
        for combo in ranked_sets:
            if combo not in chosen:
                chosen.append(combo)
            if len(chosen) >= k:
                break
    boosts = sorted(((boost_score(const, m), m) for m in legal if boost_score(const, m)), key=lambda x: (-x[0], x[1]))
    setup = None
    if boosts and pool:
        best3 = min(((-coverage([vals[m] for m in c]), c) for c in itertools.combinations(sorted(pool), min(3, len(pool)))))[1]
        if len(best3) == 3:
            best3 = _repaired(best3, cands, vals, scores)
        setup = tuple(best3) + (boosts[0][1],)
    if not chosen:
        if boosts:
            chosen = [(boosts[0][1],)]
        else:  # nothing scoreable: any legal moves (still legal; validator re-checks)
            chosen = [tuple(sorted(legal)[:4])] if legal else []
    if not chosen:
        raise InvalidRequest(f"{display_name(const)}: no legal move at Lv {level}", {const: "no legal move"})
    # 024: extra sets carrying a variable-power move, appended AFTER today's sets (FR-006, FR-006a): combos over the pool
    # plus the member's offered variable moves, at least one variable move each, ranked by the 026 key, diverse among
    # themselves only and not already offered (026: a variable move may already be in a base set).
    extras: list[tuple[str, ...]] = []
    extra_combos: list[tuple[str, ...]] = []
    extra_vals: dict[tuple[str, ...], dict] = {}  # 027: each extra's own valuation
    extra_reason: dict[tuple[str, ...], str] = {}
    dropped_extras: dict[str, dict] = {}
    extra_one_apart: list[tuple[str, ...]] = []
    if variable and size == 4:
        wide = sorted(set(pool) | set(variable))
        ranked_extra = [c for c in itertools.combinations(wide, 4) if any(m in OFFERED_VARIABLE for m in c)]
        ranked_extra.sort(key=lambda c: _rank_key(c, vals, scores))
        extra_combos = [c for c in ranked_extra if c not in set(chosen)]
        # 027 (FR-001 to FR-005): the 026 rule under the plain valuation; a variable-power extra keeps a live offered
        # variable move, sets already offered are excluded
        def has_live_variable(c, _v=vals):
            dead_c = set(dead_moves(c, _v))
            return any(m in OFFERED_VARIABLE and m not in dead_c for m in c)
        st: dict = {}
        extras, oa, why = choose_sets(extra_combos, k, cands, vals, scores, exclude=frozenset(chosen),
                                      require=has_live_variable, stats=st)
        extra_one_apart += oa
        for c in extras:
            extra_vals[c] = vals
            if why and dead_moves(c, vals):
                extra_reason[c] = why
        if len(extras) < k:
            dropped_extras["variable_power"] = {"offered": len(extras), "reason": (
                "no further set whose variable move is live" if st.get("required") else
                "only duplicates of offered sets remain" if st.get("excluded") else "no further set")}
    # 025 (H4, FR-001a): item-conditioned extra sets. For each conditioning item the member can hold, re-value every attack
    # under the item, cut a pool and rank the four-move sets as today, and append up to k sets not already offered, diverse
    # among themselves; each is paired with the item. Lens-conditioned sets come before claw-conditioned ones.
    item_sets: list[tuple[tuple[str, ...], str, str]] = []
    extra_kind: dict[tuple[str, ...], str] = {c: "variable_power" for c in extras}
    if size == 4:
        mv = load_moves()
        conditioning = []
        if any(0 < mv[m].accuracy < 100 for m in cands):
            it = _item_for_effect(ACCURACY_UP_EFFECT, led)
            if it:
                conditioning.append(("accuracy_item", ACCURACY_UP_EFFECT, it))
        if cands:
            it = _item_for_effect(CRITRATE_UP_EFFECT, led)
            if it:
                conditioning.append(("crit_item", CRITRATE_UP_EFFECT, it))
        existing = set(chosen) | set(extras)
        for kind, effect, item in conditioning:
            vals_i = {m: move_value(const, m, level, item_effect=effect) for m in cands}
            sc_i = {m: sum(v) for m, v in vals_i.items()}
            pool_i = pool_by_marginal(cands, vals_i, sc_i)  # 026: the same pool and ranking rule under the item valuation
            ranked_i = rank_sets(pool_i, vals_i, sc_i, 4)
            # 027: the 026 rule under the item valuation; the set must hold a move the item changes (Wide Lens: one that can
            # miss; Razor Claw: any attack, so only the duplicate rule can drop a claw set); sets already offered excluded
            if effect == ACCURACY_UP_EFFECT:
                def item_matters(c, _mv=mv):
                    return any(0 < _mv[m].accuracy < 100 for m in c)
            else:
                def item_matters(c, _mv=mv):
                    return any(is_attack(_mv[m]) or m in OFFERED_VARIABLE for m in c)
            st = {}
            picked, oa, why = choose_sets(ranked_i, k, cands, vals_i, sc_i, exclude=frozenset(existing),
                                          require=item_matters, stats=st)
            extra_one_apart += oa
            if len(picked) < k:
                dropped_extras[kind] = {"offered": len(picked), "reason": (
                    "no further set the item changes" if st.get("required") else
                    "only duplicates of offered sets remain" if st.get("excluded") else "no further set")}
            for c in picked:
                extra_vals[c] = vals_i
                if why and dead_moves(c, vals_i):
                    extra_reason[c] = why
                item_sets.append((c, item, kind))
                existing.add(c)
                extra_kind[c] = kind
                for m in c:
                    scores.setdefault(m, sc_i[m])
    # 031 (FR-004, research R4): one flinch_item extra set: the member's best affected multi-hit move swapped into its first-ranked
    # base set in place of a same-type move (else the set's lowest-scoring move), held with the flinch item; dropped when the
    # multi-hit move is dead (the damage-only player would never use it, so its flinches would never happen). Move values are damage only (a flinch item
    # changes none), so 025's re-valuation would only re-find existing sets; the set is built directly.
    if size == 4 and chosen and _item_copies(led, "ITEM_KINGS_ROCK") != 0:
        # from the full legal list: the pruning above may drop a multi-hit move as dominated by a stronger move of its type
        mvals = {m: (vals[m] if m in vals else move_value(const, m, level)) for m in legal if is_attack(load_moves()[m]) and kings_rock_multi_hit(m)}
        multi = sorted(mvals, key=lambda m: (-sum(mvals[m]), m))
        base0 = tuple(chosen[0])
        if multi and multi[0] not in base0:
            # owner's decision 2026-11-24: replace a move of the multi-hit move's type when the set has one (the multi-hit move
            # then carries that type's coverage), else the set's lowest-scoring move; 027's dead-move rule then decides
            same = [m for m in base0 if load_moves()[m].type == load_moves()[multi[0]].type and is_attack(load_moves()[m])]
            out_move = sorted(same or base0, key=lambda m: (scores.get(m, 0.0), m))[0]
            c = tuple(sorted([m for m in base0 if m != out_move] + [multi[0]]))
            existing_all = {tuple(sorted(x)) for x in list(chosen) + list(extras) + [x for x, _, _ in item_sets]}
            vals_f = {**vals, multi[0]: mvals[multi[0]]}
            if multi[0] in dead_moves(c, vals_f):
                dropped_extras["flinch_item"] = {"offered": 0, "reason": f"{multi[0]} is dead in the League"}
            elif c in existing_all:
                dropped_extras["flinch_item"] = {"offered": 0, "reason": "only duplicates of offered sets remain"}
            else:
                extra_vals[c] = vals_f
                scores.setdefault(multi[0], sum(mvals[multi[0]]))
                item_sets.append((c, FLINCH_ITEM, "flinch_item"))
                extra_kind[c] = "flinch_item"
    # 034 (FR-014, research R7, R7a): one choice_item extra set for a member whose strongest legal attack is special, built by the
    # coverage rule (owner's decision 2026-12-01): its special attacks (from the full legal list, as 031 does, with 024's offered
    # variable-power moves) through the optimizer's own pool, ranking and 026/027 set choice (dead moves repaired by a live special
    # replacement where one exists), held with Choice Specs. Specs multiplies every special attack alike, so today's values rank them.
    if size == 4 and chosen and _item_copies(led, "ITEM_CHOICE_SPECS") != 0:
        lattacks = [m for m in legal if is_attack(load_moves()[m]) or m in OFFERED_VARIABLE]
        svals = {m: (vals[m] if m in vals else move_value(const, m, level)) for m in lattacks}
        top = max(lattacks, key=lambda m: (sum(svals[m]), m)) if lattacks else None
        if top is not None and load_moves()[top].category == "CLASS_SPECIAL":
            special = [m for m in lattacks if load_moves()[m].category == "CLASS_SPECIAL"]
            if len(special) < 4:
                dropped_extras["choice_item"] = {"offered": 0, "reason": "fewer than four special attacks"}
            else:
                sc_s = {m: sum(svals[m]) for m in special}
                vals_s = {m: svals[m] for m in special}
                pool_s = pool_by_marginal(special, vals_s, sc_s)
                ranked_s = rank_sets(pool_s, vals_s, sc_s, 4)
                existing_all = frozenset(tuple(sorted(x)) for x in list(chosen) + list(extras) + [x for x, _, _ in item_sets])
                st = {}
                picked, oa, why = choose_sets(ranked_s, 1, special, vals_s, sc_s, exclude=existing_all, stats=st)
                extra_one_apart += oa
                if not picked:
                    dropped_extras["choice_item"] = {"offered": 0, "reason": (
                        "only duplicates of offered sets remain" if st.get("excluded") else "no further set")}
                for c in picked:
                    extra_vals[c] = {**vals, **vals_s}
                    if why and dead_moves(c, vals_s):
                        extra_reason[c] = why
                    for m in c:
                        scores.setdefault(m, sc_s[m])
                    item_sets.append((c, CHOICE_SPECS, "choice_item"))
                    extra_kind[c] = "choice_item"
    # order each moveset by score (stable display; worker order does not matter for legality)
    chosen = [tuple(sorted(c, key=lambda m: (-scores.get(m, 0), m))) for c in chosen]
    extras = [tuple(sorted(c, key=lambda m: (-scores.get(m, 0), m))) for c in extras]
    item_sets = [(tuple(sorted(c, key=lambda m: (-scores.get(m, 0), m))), item, kind) for c, item, kind in item_sets]
    extra_kind = {tuple(sorted(c, key=lambda m: (-scores.get(m, 0), m))): kind for c, kind in extra_kind.items()}
    if setup:
        setup = tuple(sorted(setup, key=lambda m: (-scores.get(m, 0), m)))
    ranked = [tuple(sorted(c, key=lambda m: (-scores.get(m, 0), m))) for *_, c in combos[:RANKED]]
    order = lambda c: tuple(sorted(c, key=lambda m: (-scores.get(m, 0), m)))  # noqa: E731
    dead = {order(c): dead_moves(c, vals) for c in chosen}
    filler_reasons = {order(c): no_live_reason for c in chosen if no_live_reason and dead[order(c)]}
    for c, v in extra_vals.items():  # 027: extras under their own valuation
        dead[order(c)] = dead_moves(c, v)
        if c in extra_reason:
            filler_reasons[order(c)] = extra_reason[c]
    ranked += [tuple(sorted(c, key=lambda m: (-scores.get(m, 0), m))) for c in extra_combos]  # 024: prefix unchanged
    movesets = chosen + extras + [c for c, _, _ in item_sets]
    items = {ms: held_item_candidates(const, ms, led, team, level) for ms in chosen + extras + ([setup] if setup else [])}
    item_extras: dict[tuple[str, ...], str] = {}
    for c, item, _ in item_sets:
        usual = held_item_candidates(const, c, led, team, level)
        items[c] = [item] + [x for x in usual if x != item]
        item_extras[c] = item
    items_extra = {ms: extra_item_candidates(const, ms, led, level) for ms in chosen + extras}
    by_kind: dict[str, int] = {}
    for kind in extra_kind.values():
        by_kind[kind] = by_kind.get(kind, 0) + 1
    # 043 (research R4): the role sets, after every existing list (nothing above changes with status_offers)
    role = role_sets = status_values = role_reason = None
    if status_offers:
        role = role_of(const)
        offered = offered_status_moves(const, legal, level)
        status_values = {m: status_value(const, m, level) for ms in offered.values() for m in ms}
        role_sets = _role_sets(const, role["role"], offered, pool, cands, vals, scores, setup, level)
        if not role_sets:
            role_reason = ("no offered status move is legal" if not offered else
                           "no shape of its role can be filled from its offered status moves")
    out = MemberCandidates(const, variant, level, movesets, setup, items, ranked, pool, dropped,
                            {m: scores[m] for m in pool + variable + [m for c, _, _ in item_sets for m in c] if m in scores},
                            variable_offered=variable, extras=len(extras) + len(item_sets),
                            items_extra=items_extra, item_extras=item_extras, extra_kind=extra_kind, extras_by_kind=by_kind,
                            dead_moves=dead, no_live_reason=no_live_reason,
                            one_apart=[tuple(sorted(c, key=lambda m: (-scores.get(m, 0), m))) for c in one_apart + extra_one_apart],
                            unavailable=frozenset(unavailable), filler_reasons=filler_reasons, dropped_extras=dropped_extras)
    if status_offers:
        out.status_offers, out.role, out.role_sets, out.status_values, out.role_reason = (
            True, role, role_sets, status_values, role_reason)
    if status_offers and field_offers and pool:  # 044a (research R3): after every existing list, which it does not change
        fo = _field_offers(const, legal, level, cands, vals, scores, pool, chosen[0])
        out.field_offers = True
        out.weather_sets, out.weather_attacks = fo["weather_sets"], fo["weather_attacks"]
        out.weather_gain, out.setter_gain, out.screen_options = fo["weather_gain"], fo["setter_gain"], fo["screen_options"]
    if status_offers and heal_offers and pool:  # 045 (research R1 to R4): after every existing list, which it does not change
        ho = _heal_offers(const, legal, level, cands, vals, scores, pool)
        out.heal_offers = True
        out.heal_moves, out.sleep_offer, out.best_attacks = ho["heal_moves"], ho["sleep_offer"], ho["best_attacks"]
    return out


# ---- 044a: the field-effect offers (specs/044-field-effect-offers, research R1 to R4) -------------------------------
WEATHERS = ("rain", "sun", "hail", "sand")
WEATHER_MOVE_EFFECT = {"rain": "BATTLE_EFFECT_WEATHER_RAIN", "sun": "BATTLE_EFFECT_WEATHER_SUN",
                       "hail": "BATTLE_EFFECT_WEATHER_HAIL", "sand": "BATTLE_EFFECT_WEATHER_SANDSTORM"}
WEATHER_ROCK_EFFECT = {"rain": "HOLD_EFFECT_EXTEND_RAIN", "sun": "HOLD_EFFECT_EXTEND_SUN", "hail": "HOLD_EFFECT_EXTEND_HAIL",
                       "sand": "HOLD_EFFECT_EXTEND_SANDSTORM"}
WEATHER_ABILITY = {"ABILITY_DRIZZLE": "rain", "ABILITY_DROUGHT": "sun", "ABILITY_SAND_STREAM": "sand", "ABILITY_SNOW_WARNING": "hail"}
SCREEN_EFFECTS = {"BATTLE_EFFECT_SET_REFLECT": "CLASS_PHYSICAL", "BATTLE_EFFECT_SET_LIGHT_SCREEN": "CLASS_SPECIAL"}
LIGHT_CLAY_EFFECT = "HOLD_EFFECT_EXTEND_SCREENS"
FIELD_TURNS = 8  # a weather or screen with its item (5 + the item's param 3)
CHIP = {"sand": 1 / 16, "hail": 1 / 16}
CHIP_IMMUNE_TYPES = {"sand": {"TYPE_ROCK", "TYPE_STEEL", "TYPE_GROUND"}, "hail": {"TYPE_ICE"}}
CHIP_IMMUNE_ABILITIES = {"sand": {"ABILITY_SAND_VEIL", "ABILITY_MAGIC_GUARD"},
                         "hail": {"ABILITY_SNOW_CLOAK", "ABILITY_ICE_BODY", "ABILITY_MAGIC_GUARD"}}


def weather_move(move_const: str) -> str | None:
    """The weather a move sets (R1, by decomp effect), or None."""
    e = load_moves()[move_const].effect
    return next((w for w, eff in WEATHER_MOVE_EFFECT.items() if eff == e), None)


def is_screen(move_const: str) -> bool:
    return load_moves()[move_const].effect in SCREEN_EFFECTS


def field_item(kind: str, led) -> str | None:
    """The item a field set is held with: the weather's rock, or Light Clay for `screens` (R1, by hold effect)."""
    return _item_for_effect(LIGHT_CLAY_EFFECT if kind == "screens" else WEATHER_ROCK_EFFECT[kind], led)


def _weather_factor(m, weather: str, opp_types=()) -> float:
    """R2: what the weather multiplies a move's damage by against `opp`, as the player and the shared damage code compute it
    (040 W8, W9, W11): Fire and Water x1.5 / x0.5 in sun and rain; Solar Beam x0.5 in rain, sand and hail; a special move
    against a Rock type x2/3 in sand (its Special Defence x1.5). Accuracy and Solar Beam's charge turn are in move_value."""
    f = 1.0
    if weather in ("rain", "sun"):
        good, bad = ("TYPE_WATER", "TYPE_FIRE") if weather == "rain" else ("TYPE_FIRE", "TYPE_WATER")
        f *= 1.5 if m.type == good else 0.5 if m.type == bad else 1.0
    if m.effect == "BATTLE_EFFECT_SKIP_CHARGE_TURN_IN_SUN" and weather in ("rain", "sand", "hail"):
        f *= 0.5
    if weather == "sand" and m.category == "CLASS_SPECIAL" and "TYPE_ROCK" in opp_types:
        f *= 2 / 3
    return f


def _weather_accuracy(m, weather: str, acc: float, item_effect: str | None) -> float:
    """R2 (040 W12): Thunder always hits in rain and has 50 accuracy in sun; Blizzard always hits in hail."""
    if m.effect == "BATTLE_EFFECT_THUNDER" and weather == "rain":
        return 1.0
    if m.effect == "BATTLE_EFFECT_BLIZZARD" and weather == "hail":
        return 1.0
    if m.effect == "BATTLE_EFFECT_THUNDER" and weather == "sun":
        a = 0.5
        if item_effect == ACCURACY_UP_EFFECT:
            a = min(1.0, a * (100 + _accuracy_up_param()) / 100)
        return a
    return acc


def _chip_immune(types, abilities, weather: str) -> bool:
    if set(types) & CHIP_IMMUNE_TYPES[weather]:
        return True
    abilities = [a for a in abilities if a]
    return bool(abilities) and all(a in CHIP_IMMUNE_ABILITIES[weather] for a in abilities)


@cache
def league_weather_terms() -> dict[str, tuple[float, float]]:
    """R4: per weather, (league_w, the League's chip share): league_w is minus the relative change of the League's damage from
    its Fire and Water moves under rain or sun (weights as everywhere, Cynthia 2), positive when the weather weakens the League;
    the chip share is FIELD_TURNS x 1/16 for each League mon not immune to sand or hail, weighted and averaged."""
    mv = load_moves()
    data = json.loads(TRAINERS_JSON.read_text())["trainers"]
    by_key = {t["key"]: t for t in data}
    out: dict[str, tuple[float, float]] = {}
    for w in WEATHERS:
        num = den = chip = 0.0
        for k in GAUNTLET_KEYS:
            wt = CHAMPION_WEIGHT if k.startswith("champion") else 1.0
            for mon in by_key[k]["party"]:
                sp = MS.by_constant()[mon["species"]]
                atks = [mv[m] for m in mon.get("moves") or [] if m in mv and is_attack(mv[m])]
                if atks:
                    num += wt * sum(_weather_factor(r, w) if w in ("rain", "sun") else 1.0 for r in atks) / len(atks)
                    den += wt
                if w in CHIP and not _chip_immune(sp.types, [mon.get("ability")], w):
                    chip += wt * FIELD_TURNS * CHIP[w]
        total_w = sum((CHAMPION_WEIGHT if k.startswith("champion") else 1.0) * len(by_key[k]["party"]) for k in GAUNTLET_KEYS)
        out[w] = (-(num / den - 1) if den else 0.0, chip / total_w)
    return out


@cache
def screen_values() -> dict[str, float]:
    """R4: per screen effect, half the weighted share of the League's damaging moves in its category (Cynthia 2)."""
    mv = load_moves()
    data = json.loads(TRAINERS_JSON.read_text())["trainers"]
    by_key = {t["key"]: t for t in data}
    acc = {c: 0.0 for c in SCREEN_EFFECTS.values()}
    den = 0.0
    for k in GAUNTLET_KEYS:
        wt = CHAMPION_WEIGHT if k.startswith("champion") else 1.0
        for mon in by_key[k]["party"]:
            atks = [mv[m] for m in mon.get("moves") or [] if m in mv and is_attack(mv[m])]
            if not atks:
                continue
            den += wt
            for c in acc:
                acc[c] += wt * sum(r.category == c for r in atks) / len(atks)
    return {e: (0.5 * acc[c] / den if den else 0.0) for e, c in SCREEN_EFFECTS.items()}


def team_chip(consts, weather: str) -> float:
    """R4: FIELD_TURNS x 1/16 for each team member not immune to the weather's chip, averaged over the team."""
    if weather not in CHIP or not consts:
        return 0.0
    n = sum(not _chip_immune(MS.by_constant()[c].types, MS.by_constant()[c].abilities, weather) for c in consts)
    return FIELD_TURNS * CHIP[weather] * n / len(consts)


def _field_offers(const: str, legal: list[str], level: int, cands, vals, scores, pool, chosen0) -> dict:
    """R3: the member's attacks re-valued under each weather (best 1 to 4 attacks), its weather sets (the move plus the best 3
    attacks under it) for each weather move it can learn and its abilities do not already give, its own and setter gains, and
    its screen options (R4), best first."""
    me = MS.by_constant()[const]
    base = [m for m in chosen0 if m in vals]
    cov0 = coverage([vals[m] for m in base]) if base else 0.0
    own = {WEATHER_ABILITY[a] for a in me.abilities if a in WEATHER_ABILITY}
    w_moves = {}
    for m in sorted(legal):
        w = weather_move(m)
        if w and w not in own and w not in w_moves:
            w_moves[w] = m
    weather_attacks: dict[str, dict[int, tuple[str, ...]]] = {}
    weather_sets: dict[str, tuple[str, ...]] = {}
    weather_gain: dict[str, float] = {}
    setter_gain: dict[str, float] = {}
    for w in WEATHERS:
        vals_w = {m: move_value(const, m, level, weather=w) for m in cands}
        sc_w = {m: sum(v) for m, v in vals_w.items()}
        pool_w = pool_by_marginal(cands, vals_w, sc_w) if cands else []
        weather_attacks[w] = {n: tuple(sorted(_best_attacks(n, pool_w, cands, vals_w, sc_w), key=lambda m: (-sc_w[m], m)))
                              for n in (1, 2, 3, 4)}
        cov4 = coverage([vals_w[m] for m in weather_attacks[w][4]])
        weather_gain[w] = cov4 / cov0 - 1 if cov0 else 0.0
        if w in w_moves:
            atk3 = weather_attacks[w][3]
            weather_sets[w] = atk3 + (w_moves[w],)
            setter_gain[w] = coverage([vals_w[m] for m in atk3]) / cov0 - 1 if cov0 else 0.0
    screens = sorted(m for m in legal if is_screen(m))
    sv = screen_values()
    cov4 = coverage([vals[m] for m in _best_attacks(4, pool, cands, vals, scores)]) if pool else 0.0
    options = []
    for r in (1, 2):
        for combo in itertools.combinations(screens, r):
            atk = _best_attacks(4 - r, pool, cands, vals, scores)
            loss = 1 - coverage([vals[m] for m in atk]) / cov4 if cov4 else 0.0
            value = sum(sv[load_moves()[m].effect] for m in combo)
            moves = tuple(sorted(atk, key=lambda m: (-scores.get(m, 0), m))) + combo
            options.append((moves, round(value, 6), round(loss, 6)))
    options.sort(key=lambda o: (-(o[1] - o[2]), len(o[0]), o[0]))
    return {"weather_attacks": weather_attacks, "weather_sets": weather_sets, "weather_gain": weather_gain,
            "setter_gain": setter_gain, "screen_options": options}


@dataclass
class FieldPlan:
    """R4 over the current team: `weathers` [(weather, best value, [(slot, value)] setters by value)], weathers with no
    positive value left out; `screens` [(slot, moves, score)] by score; `league_terms` {weather: (league_w, chip_w)}."""
    weathers: list
    screens: list
    league_terms: dict


def field_plan(mcs: list, consts) -> FieldPlan:
    """R4: order the weathers by their best team value V_w(setter) = s_w(setter) + the other members' g_w + league_w + chip_w,
    each weather's setters by V_w (ties to the lower slot), and the screen setters by their best option's value minus loss.
    `mcs[slot]` is the member's MemberCandidates (or None)."""
    terms = league_weather_terms()
    lt = {}
    weathers = []
    for w in WEATHERS:
        league_w, chip_league = terms[w]
        chip_w = chip_league - team_chip(consts, w)
        lt[w] = (round(league_w, 6), round(chip_w, 6))
        setters = []
        for slot, mc in enumerate(mcs):
            if mc is None or not mc.field_offers or w not in mc.weather_sets:
                continue
            others = sum(o.weather_gain.get(w, 0.0) for j, o in enumerate(mcs) if j != slot and o is not None and o.field_offers)
            v = mc.setter_gain[w] + others + league_w + chip_w
            if v > 0:
                setters.append((slot, round(v, 6)))
        setters.sort(key=lambda sv: (-sv[1], sv[0]))
        if setters:
            weathers.append((w, setters[0][1], setters))
    weathers.sort(key=lambda x: (-x[1], WEATHERS.index(x[0])))
    screens = []
    for slot, mc in enumerate(mcs):
        if mc is None or not mc.field_offers or not mc.screen_options:
            continue
        moves, value, loss = mc.screen_options[0]
        if value - loss > 0:
            screens.append((slot, moves, round(value - loss, 6)))
    screens.sort(key=lambda x: (-x[2], x[0]))
    return FieldPlan(weathers, screens, lt)


__all__ = ["MemberCandidates", "Variant", "candidate_move_consts", "choose_sets", "coverage", "dead_moves", "display_name", "dominates",
           "cost_tier", "filler_reason", "live_moves", "marginal", "pool_by_marginal", "prefer_cost_free", "rank_sets", "takeover",
           "held_item_candidates", "league_opponents", "legal_moves", "member_candidates", "prune",
           "resolve_species", "type_chart", "type_mult", "unavailable_reason", "variants"]


# ---- 045: the drain, heal and sleep-set offers (specs/045-drain-heal-offers, research R1 to R5) ---------------------------
HEAL_EFFECTS = frozenset({"BATTLE_EFFECT_STATUS_LEECH_SEED", "BATTLE_EFFECT_GROUND_TRAP_USER_CONTINUOUS_HEAL",
                          "BATTLE_EFFECT_RESTORE_HP_EVERY_TURN", "BATTLE_EFFECT_HEAL_IN_3_TURNS"})
DREAM_EATER_EFFECT = "BATTLE_EFFECT_RECOVER_DAMAGE_SLEEP"
LEECH_SEED_EFFECT = "BATTLE_EFFECT_STATUS_LEECH_SEED"
WISH_EFFECT = "BATTLE_EFFECT_HEAL_IN_3_TURNS"
DREAM_EATER_HIT = 0.5  # R4 (search tuning): Dream Eater's damage assumed half a bar; it heals half of that


def heal_kind(move_const: str) -> str | None:
    """R1: 'heal' for Leech Seed, Ingrain, Aqua Ring and Wish (by decomp effect), else None. 043's status_group is unchanged."""
    return "heal" if load_moves()[move_const].effect in HEAL_EFFECTS else None


def is_dream_eater(move_const: str) -> bool:
    return load_moves()[move_const].effect == DREAM_EATER_EFFECT


@cache
def big_root_factor() -> float:
    """Big Root's heal factor from its hold-effect param (30 -> 1.3; 037's x130/100)."""
    it = next(i for i in load_items().values() if i.hold_effect == BIG_ROOT_EFFECT)
    return 1 + it.effect_param / 100


def big_root_raises(move_const: str) -> bool:
    """The game raises Leech Seed's drain, Ingrain, Aqua Ring and Dream Eater with Big Root, not Wish (041)."""
    return move_const in BIG_ROOT_MOVES


def _league_mean(per) -> float:
    mons = _league_mons()
    return sum(o.weight * per(o) for o in mons) / sum(o.weight for o in mons)


def heal_value(move_const: str, br: float = 1.0, mons=None) -> float:
    """R4 (search tuning): the heal move's value in full-HP-bar units averaged over the League (Cynthia 2), over STATUS_STAY
    turns: Aqua Ring and Ingrain 1/16 a turn x br; Wish 1/2 (one per foe faced; never raised); Leech Seed its accuracy x (1/8 a
    turn drained + 1/8 a turn healed x br) on a foe it can seed (not Grass). `mons` replaces the League (tests)."""
    rec = load_moves()[move_const]
    e = rec.effect
    if e == WISH_EFFECT:
        per = lambda o: 0.5  # noqa: E731
    elif e == LEECH_SEED_EFFECT:
        acc = rec.accuracy / 100 if rec.accuracy else 1.0
        per = lambda o: 0.0 if "TYPE_GRASS" in o.types else acc * STATUS_STAY * (1 / 8 + br / 8)  # noqa: E731
    elif e in HEAL_EFFECTS:
        per = lambda o: STATUS_STAY * br / 16  # noqa: E731
    else:
        return 0.0
    if mons is None:
        return _league_mean(per)
    return sum(o.weight * per(o) for o in mons) / sum(o.weight for o in mons) if mons else 0.0


def sleep_moves(legal) -> list[str]:
    """043's inflict moves that put the target to sleep (or drowsy: Yawn)."""
    out = []
    for m in legal:
        if status_group(m) == "inflict" and INFLICT_STATUS[load_moves()[m].effect.removeprefix("BATTLE_EFFECT_")] in ("slp", "yawn"):
            out.append(m)
    return out


def sleep_value(sleep_move: str, br: float = 1.0) -> float:
    """R4 (search tuning): p(o) x (043's sleep penalty + Dream Eater's assumed half-bar hit + its heal of half that x br),
    averaged over the League; p(o) = the move's accuracy when it can land on o (043's `_can_inflict`), halved for Yawn as 043
    does."""
    rec = load_moves()[sleep_move]
    st = INFLICT_STATUS[rec.effect.removeprefix("BATTLE_EFFECT_")]
    acc = 1.0 if rec.accuracy == 0 else rec.accuracy / 100
    if st == "yawn":
        acc *= 0.5
    term = STATUS_PENALTY["slp"] + DREAM_EATER_HIT + DREAM_EATER_HIT * 0.5 * br
    return _league_mean(lambda o: acc * term if _can_inflict(o, sleep_move, st) else 0.0)


def _heal_offers(const: str, legal: list[str], level: int, cands, vals, scores, pool) -> dict:
    """R1 to R4: the member's legal heal moves with their values (at Big Root's factor where the game applies it), its sleep
    offer (best sleep move by 043's value, only when Dream Eater is legal too), and its best 1 to 3 attacks."""
    br = big_root_factor()
    heal = sorted(((heal_value(m, br if big_root_raises(m) else 1.0), m) for m in legal if heal_kind(m)),
                  key=lambda x: (-x[0], x[1]))
    heal_moves = [(m, round(v, 6)) for v, m in heal if v > 0]
    sleep_offer = None
    if any(is_dream_eater(m) for m in legal):
        sl = sorted(sleep_moves(legal), key=lambda m: (-status_value(const, m, level), m))
        if sl:
            v = sleep_value(sl[0], br)
            if v > 0:
                sleep_offer = (sl[0], round(v, 6))
    best = {n: tuple(sorted(_best_attacks(n, pool, cands, vals, scores), key=lambda m: (-scores.get(m, 0), m)))
            for n in (1, 2, 3)}
    return {"heal_moves": heal_moves, "sleep_offer": sleep_offer, "best_attacks": best}
