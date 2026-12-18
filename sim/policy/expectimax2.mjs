// Player policies `expectimax2-v1` (T050, research R7, spec FR-013) and `expectimax2-v2` (the
// default strong player since the policy-reversal fix): model-based 2-ply expectimax. One search,
// two versions; they differ only in the options listed under VERSIONS. Everything below describes
// both unless it says otherwise.
//
// 023 Shift battle style: every version answers the free-switch offer through `shiftChoice` (see
//   scoreShift below): stay against each bench switch by the forced-switch branch's one-ply valuation with
//   the announced foe placed on the field. Two approximations, recorded: our incoming member's Intimidate
//   on the new foe is not modelled, and the search's model of later turns stays Set (a KO is not valued
//   higher for the free switch that follows): answering the prompt is the whole change (spec FR-007a).
//
// VERSIONS (V1_OPTS / V2_OPTS):
//   expectimax2-v1  W_ALIVE 1.0, W_FR 0.45, no koStop. Kept registered, unchanged, so recorded
//                   results (T056, the T058 / US1 optimizer runs) stay reproducible.
//   expectimax2-v4  (018) v2's model, leaf and horizon with a smaller search BUDGET (V4_OPTS below): 4 root
//                   samples instead of 8, 1 second-ply sample instead of 2, first-ply branches below weight 0.05
//                   valued by the leaf; the switch beam stays 2 (beam 1 was worse on one team). Validated
//                   reference-first against v2: 2,000 paired gauntlets on four fixed teams, no statistically
//                   supported drop (bench 0.8505 vs 0.8595, ref 0.9430 vs 0.9460, 014 B2 main 0.9110 vs 0.9150,
//                   014 B2 branch 0.7845 vs 0.7950; p 0.33 to 0.71), about 1.55x faster in the pool
//                   (specs/018-expectimax2-v4/validation-log.md). The default player since 2026-11-03 on the
//                   user's decision. Caveat on record: near the 0.75 qualification threshold (the v2 B2 team at
//                   its own levels) v4 is 2 to 3 points weaker with p 0.006 (pooled p 0.007 over 4,000 pairs),
//                   and a quick B2 optimization settled one level higher; v2 stays the reference by name.
//                   v1 and v2 are unchanged.
//   expectimax2-v5  (050, the v5 retune) V5_OPTS below: the reference (v4 with kPly2 2) + 046's move-hit record
//                   (hitClear) + 047's one-turn horizon (horizon 1), seeded from 'expectimax2-v4' so it plays exactly as
//                   the measured candidate `expectimax2-v4?kPly2=2&hitClear=1&horizon=1`. Accepted under the owner's
//                   restated rule (2026-12-14: no R0 panel team loses more than 0.5 of a level against the reference,
//                   and the stall gap narrows): worst team -0.057 of a level, stall gap 0.2015 to 0.1705
//                   (specs/050-v5-register/validation-log.md). A named player only; v4 stays the default until R5.
//   expectimax2-v2  koStop (see HORIZON), W_ALIVE 0.25, W_FR 0.10. Why: on a quick-run screening
//                   finalist (L58 Infernape/Staraptor/Luxray/Garchomp/Gyarados/Gardevoir with plates
//                   and Sitrus Berries) v1 cleared 109/400 vs greedy-v1 348/400 (McNemar p = 4e-60),
//                   nearly all losses to Cynthia. Measured cause: in 1027 Cynthia decisions on 40
//                   losing-heavy runs v1 switched voluntarily 516 times where greedy attacked, 248 of
//                   them with the foe at 25-50% HP (switch loops instead of finishing a damaged
//                   Spiritomb), and it picked weaker or immune moves to keep a foe out of the KO /
//                   Full Restore range. Two model errors produced this:
//                   (1) the horizon (HORIZON below);
//                   (2) the leaf weights. A logistic fit of P(win this battle) on leaf features over
//                   78,585 decisions of 1,600 greedy-v1 gauntlets on four teams (bias, sum of HP
//                   fractions, alive count per side, usable Full Restores) gives an alive weight of
//                   0.18-0.27 per member relative to 1.0 per full HP bar and a Full Restore weight of
//                   about 0.07 (-0.05 in Cynthia-only data). v1's 1.0 / 0.45 overvalued keeping a
//                   damaged member alive (retreat by switching, taking the hit on a healthy member)
//                   and making the AI burn a Full Restore. v2 uses 0.25 / 0.10 (inside / near the fit).
//                   Ablation on 200 paired runs of that team: koStop alone with v1 weights 138/200,
//                   v2 weights without koStop 135/200, both 171/200 (greedy 169/200).
//
// HORIZON (v2 koStop). After a KO the side that lost a member sends in a replacement it chooses
// (the AI's PostKOSwitchIn picks a counter). With a fixed 2-ply horizon a KO at ply 1 lets that
// replacement act inside the search, while a KO delayed to ply 2 (after a switch, a weaker move, or
// letting the AI waste its turn on a Full Restore) never shows it. v1 therefore preferred delaying
// KOs indefinitely: e.g. Infernape 71/179 vs Spiritomb 65/143 scored Flamethrower (a KO) 0.256 and
// "switch to Garchomp" 0.691, then Garchomp switched to Luxray, and so on. v2 values a ply-1 branch
// in which an active member fainted by the leaf right away (a KO ends the line), so no line is
// credited for pushing the replacement's turn beyond the horizon. Symmetric: a branch in which OUR
// active fainted at ply 1 also stops there. Heuristic status: this is a search-depth rule, not a game
// fact; its effect is measured (VERSIONS), not derived.
//
// WHAT IT DOES (one decision):
//   1. Actions: the legal moves of the Showdown request (`active[0].moves`, not `disabled`) and,
//      unless `trapped`, a switch to every non-fainted benched member. A forced switch
//      (`forceSwitch`) has only the switches. A request with one legal option is answered
//      directly. Never an item (FR-011): the policy can only emit `move N` / `switch N` (or
//      `default` for team preview / wait).
//   2. Opponent prediction: the game's own trainer AI (sim/ai: pickCommand -> ShouldSwitch /
//      ShouldUseItem (Full Restore) / TrainerAI_Main, and BattleAI_PostKOSwitchIn for
//      replacements) is RUN on the state. Its RNG is NOT the real AI stream: the policy does not
//      know the opponent's RNG (a human cannot), so it draws K independent sample streams
//      (AIRng seeded from sha256(prngSeed|<policy name>) mixed with the turn, depth, sample index
//      and a state hash) and uses the empirical distribution of the AI's choices. The real AI
//      stream, the real AI state and the real battle PRNG are never read for prediction and never
//      advanced (sim/test/determinism.test.mjs checks the battle PRNG and AI RNG are untouched).
//      Root (ply 1): K_ROOT samples on the live battle through a read-only adapter. Ply 2:
//      K_PLY2 samples on a HYPOTHETICAL state (see "State model").
//   3. Outcomes of a turn: switches and the AI's Full Restore first, then moves in decomp turn
//      order (battle_controller_player.c:707-790 BattleControllerPlayer_CalcTurnOrder: item/party
//      commands before FIGHT; FIGHT ordered by move priority, MOVE_DATA(move).priority,
//      battle_lib.c:1375-1398, then BattleSystem_CompareBattlerSpeed, ported in
//      sim/ai/cmds/battler.mjs compareBattlerSpeed; a speed tie is a 50/50 branch). Each attack
//      branches on: hit chance (decomp formula battle_controller_player.c:2865-2960 with the
//      HitRateByStage table parsed from include/data/hit_rate_stages.h: accuracy/evasion stages,
//      Simple, Unaware, Compound Eyes, Hustle, Sand Veil / Snow Cloak, BrightPowder-type and
//      Wide Lens-type items), the 16 damage rolls of sim/damage.mjs (decomp port) and the crit
//      chance (damage.mjs critChance, HIGH_CRITICAL effects = +1 stage) with the crit rolls, and
//      full paralysis (1/4) / freeze thaw (1/5) / sleep counters. The 32 weighted rolls are
//      compressed per attack into: KO (exact probability of damage >= current HP) and up to two
//      non-KO buckets (weighted means of the lower / upper halves). Identical end states merge.
//   4. Two plies: ply 1 = each of our actions vs the predicted reply; ply 2 = from every
//      resulting state, after post-KO replacements (the opponent's from the AI's PostKOSwitchIn,
//      ours by a damage-race heuristic), the best of our MOVES (switches are not searched at ply 2)
//      vs the AI's predicted reply on that hypothetical state; then the leaf evaluation.
//      Q(a) = E_opp E_outcomes[ max_a' E_opp' E_outcomes'[ leaf ] ] (v2: a ply-1 outcome in which
//      an active member fainted is valued leaf(outcome), see HORIZON). Ties go to the first action
//      in request order (moves, then switches by party position): deterministic.
//
// LEAF EVALUATION (from the player's point of view; higher is better), on the state after ply 2:
//   + sum over our members of value(m)  - sum over the opponent's members of value(m)
//     value(m) = 0 if fainted, else W_ALIVE (v1 1.0, v2 0.25) + hp/maxhp - statusPenalty(m)
//     statusPenalty: slp 0.25, frz 0.40, par 0.15, brn 0.15 (0.30 if its best move is physical),
//     psn 0.08, tox 0.12  (a status on the opponent therefore counts for us)
//   - opponent Full Restores: W_FR (v1 0.45, v2 0.10) per Full Restore the AI could still use. If the opponent's
//     active is alive below maxHP/4 (the AI's own trigger, TAI:4099-4104) and the slot rule
//     (TAI:4092) lets it use one, the leaf assumes it will: that member is valued at full HP and
//     one Full Restore is spent.
//   + boosts of each active (ours +, theirs -), scaled by its hp fraction: 0.10 per stage of the
//     better of Atk/SpA, 0.05 Spe, 0.04 Def and SpD, 0.06 evasion, 0.03 accuracy.
//   + 0.05 per remaining turn/5 of our Reflect / Light Screen (minus the opponent's).
//   - 0.10 if our active must recharge (plus the opponent's).
//   +-100 when one side has no members left (win / loss).
//   HP is restored between League battles (FR-012), so only winning the current battle matters;
//   the leaf is a proxy for P(win this battle). The constants are policy tuning, not game facts.
//
// STATE MODEL (the hypothetical states the search and the AI run on):
//   Per member: hp, status (+ sleep counter, toxic counter), stat stages, move PP, held item
//   (consumed Sitrus / Focus Sash), recharge / charge-turn locks, Yawn countdown, last move.
//   Per side: the active member, Reflect / Light Screen turns. Opponent: the AI's trainerItems
//   (Full Restores). Weather: the live field's, held fixed, unless the v4 knob `weather` is on (040): then the weather and its
//   turns left are part of the state, set by weather moves (5 turns, 8 with a rock) and entry abilities (permanent), counted down
//   and ended at the end of the turn, suppressed by Cloud Nine / Air Lock, and read by the damage table, the shadow battle (the
//   trainer AI, Swift Swim / Chlorophyll), Thunder / Blizzard accuracy, the weather heals, Leaf Guard and the weather-ability
//   residuals; Light Clay screens last 8 turns.
//   The AI and the damage port read Showdown objects, so a hypothetical state is MATERIALISED as
//   a "shadow" battle: Object.create() over the live Battle / Side / Pokemon objects with the
//   modelled fields as own properties (hp, status, statusState, boosts, volatiles, moveSlots,
//   item, isActive, side, lastMove, activeTurns; side.active / pokemon / foe / sideConditions;
//   battle.sides / p1 / p2 / turn). Everything not modelled is read through the prototype from the
//   live objects; nothing is written to them. Measured (T050, Cynthia battle after 6 turns, machine
//   under load): Battle toJSON+fromJSON clone 3.6 ms vs shadow state + battle + adapter 46 us
//   (~78x). A clone could also only resolve a turn by SAMPLING Showdown's PRNG, not enumerate the
//   rolls. Checked: the AI on a shadow of the current state chooses exactly what it chooses on the
//   live battle (sim/test/expectimax2.test.mjs). A member that switched in (in the model) has no
//   volatiles.
//
// MODELLED MOVE EFFECTS (decomp effect names, data/generated/moves.json `effect`):
//   damage: fixed-power moves at data power; LEVEL_DAMAGE_FLAT, 20/40_DAMAGE_FLAT, HALVE_HP;
//   variable power: Return/Frustration (TAI:3018-3026 formula), Low Kick/Grass Knot
//   (sim/variable_power.mjs, shared with the trainer-AI port and greedy since 024), Hidden Power (TAI:2973-2993 formula),
//   Gyro Ball (TAI:2995-3003 formula on the decomp speeds); multi-hit (MULTI_HIT 2-5 hits with
//   3/8,3/8,1/8,1/8, HIT_TWICE, POISON_MULTI_HIT x2); Counter / Mirror Coat (2x the damage of that
//   class taken earlier in the turn); recoil 1/2, 1/3, 1/4 (subscript_recoil_1_*.s; Rock Head and
//   Magic Guard exempt); drain 1/2 (subscript_drain_half_damage_dealt.s); Life Orb 1/10; user
//   stat drops (USER_SP_ATK_DOWN_2, DEF_SPD_DOWN_HIT, LOWER_OWN_ATK_AND_DEF); RECHARGE_AFTER;
//   charge turns (Solar Beam outside sun, Fly/Dig/Dive/Bounce/Shadow Force, CHARGE_TURN_*);
//   Explosion / Self-Destruct (user faints); Sucker Punch fails unless the target attacks after it.
//   status: own stat raises (*_UP, *_UP_2, ATK_DEF_UP, ATK_SPD_UP, SP_ATK_SP_DEF_UP, DEF_SPD_UP,
//   EVA_UP*, Belly Drum), target stat drops (*_DOWN, *_DOWN_2), sleep / paralysis / poison /
//   toxic / burn (with type and ability immunities), Yawn, Rest, half-HP heals, Reflect,
//   Light Screen, Protect / Detect (moving first blocks the foe's move; 1/2 after a success).
//   held items: Sitrus Berry (effect_param % at <= 1/2 HP), Leftovers 1/16, Focus Sash, Life Orb, Shell Bell (028: damage
//   dealt / effect_param, at least 1, holder hurt and standing; battle_controller_player.c:4738), resist berries (029: the
//   first super-effective hit of the berry's type, any Normal hit for Chilan, halved and the berry used up; only where the hit
//   lands: switch-in and threat judgements read unhalved damage), Lum Berry (033: a status the model sets, from a status
//   move, Rest or Yawn's sleep, is cured at once and the berry used up; side-effect statuses and confusion are not modelled,
//   so those cures are not foreseen; knob `lum=0` turns the model off), Choice items (034: Specs and Band in the damage,
//   Scarf in the turn order; the lock is modelled in the look-ahead: a holder that used a move offers only that move on the
//   second ply, Struggle without PP, and may switch out on that ply (FR-001a; every other Pokemon has moves only there); knob
//   `choiceLock=0`; Struggle's recoil is not modelled), Metronome (035: the count of consecutive uses, 0 to 10, from the live
//   battle and updated in the look-ahead as the game does: +1 on the same move, 0 on another, a miss or immunity takes the rise
//   back, a switch resets; damage x(10 + count)/10; knob `metronome=0` = the live count unchanged, as before), Quick Claw (036: a
//   20% chance to move first, weighted in the turn-order prediction; knob `quickClaw=0` = the earlier reading from the AI state's
//   draw), Zoom Lens (036: x1.2 accuracy when moving after a target that used a move; `zoomLens=0`), Black Sludge (036: +1/16 for a
//   Poison type below full HP, -1/8 for others without Magic Guard, at the end of the turn; `blackSludge=0`), Big Root (037: a
//   draining attack's heal x130/100 after the halving; `bigRoot=0`; its Leech Seed / Ingrain / Aqua Ring / Dream Eater boosts come with 041's
//   model), drains and over-time heals (041, knob `drainHeal`, v4 only; specs/041-drains-heals-in-player/research.md R1): Leech
//   Seed (accuracy 90; Grass and already-seeded targets fail; max(1, maxHP/8) capped at the seeded Pokemon's HP to the Pokemon in
//   the seeder's position, skipped if that one has fainted; Liquid Ooze, Magic Guard; ends when the seeded Pokemon leaves),
//   Ingrain and Aqua Ring (1/16, skipped at full HP; fail if already set; a rooted Pokemon gets no voluntary switch, but keeps
//   the Shift swap, as in the game), Wish (2 turns; heals the Pokemon then in the position half its max HP; a pending wish
//   makes Wish fail), Dream Eater (fails unless the target sleeps; heals half the damage dealt, minimum 1); Big Root x130/100
//   on all but Wish; the end-of-turn order Wish, weather, Ingrain, Aqua Ring, Leftovers / Black Sludge, Leech Seed, status;
//   Light Ball (Pikachu's power x2, in the shared damage code since the port; checked against the game in 037).
//   The replacement-aware leaf (049, knob `matchW`; 0 in v1/v2/v4, v5 retune R3a): with w > 0, every non-terminal leaf is scored
//   after the post-KO replacements (the trainer AI's PostKOSwitchIn prediction, then our best counter, as the second ply does),
//   then 047's horizon, plus w x the damage race of the two actives clamped to [-1, 1] (ordinary moves already stay inside it).
//   The two-sided horizon (048, knob `horizonAttack`; off in v1/v2/v4, v5 retune R2b): with H > 0, each horizon step first has
//   both actives deal their best expected damage (the model's damage, accuracy and speed rules), faster first, then endOfTurn.
//   The leaf horizon (047, knob `horizon` 0..8; 0 in v1/v2/v4, v5 retune R2): with H > 0, each leaf scores the position after H
//   more end-of-turn steps with no moves (Toxic's growth, poison, burn, seeds, roots, rings, Leftovers, a pending Wish, weather
//   damage and countdown, screens running out), by the model's own endOfTurn.
//   The race-capped horizon (053, knob `hzCap` k in {0, 1, 2}; absent in v1/v2/v4/v5): with it set, the horizon runs
//   min(H, max(1, floor(t) + k)) steps, t the expected turns until either active is knocked out by the other's best attack
//   (expected damage x accuracy, as 049's race reads it). No attack is applied inside the horizon (not 048); attacks only bound
//   how many residual turns are credited (053 diagnosis: H = 4 credits four free turns of Leech Seed, Toxic and healing while
//   the foe could KO within two).
//   The move-hit record (046, knob `hitClear`; off in v1/v2/v4, part of v5): with the knob on, a battler's record is cleared at
//   the end of every action it takes, as the game's ClearFlags does at MoveEnd (battle_controller_player.c:3986, :4389); off,
//   only after a landed hit, a switch-in, a flinch and the AI's Full Restore, as before.
//   residual: burn and poison 1/8 (subscript_burn_damage.s, subscript_poison_damage.s), toxic n/16,
//   sandstorm / hail 1/16.
//   Intimidate on a modelled switch-in.
//
// KNOWN GAPS (each a candidate divergence / limitation of the policy, not of the battle):
//   - Every other status move (weather when the knob `weather` is off, Leech Seed, Ingrain, Aqua Ring and Wish when the knob
//     `drainHeal` is off, Stealth Rock and Toxic Spikes when the knob `hazards` is off, Spikes, Rapid Spin, Defog, Taunt, Encore, Substitute, Baton Pass, Trick Room, confusion, ...) is modelled as having NO
//     effect: scored conservatively, so the policy only picks one when nothing else is better.
//   - 041: a heal that keeps paying (Leech Seed, Ingrain, Aqua Ring) is seen only within the two-turn look-ahead; valuing the
//     later turns is deferred to the v4 retune (owner, 2026-12-04). A rooted Pokemon's lost Ground immunity is modelled through the
//     damage code's `ingrain` input (Carnivine has Levitate and learns Ingrain). Heal Block is not modelled (no League Pokemon uses it).
//   - Secondary effect chances of damaging moves (burn 10%, stat drops on the target, confusion) are
//     ignored. Confusion and infatuation are not modelled. Flinch (030) is modelled in v4 for the FOE's
//     flinch moves only (`flinch: 'defend'`, the owner's decision after the player check: valuing the player's
//     own flinch odds, `flinch=1` or `flinch=attack`, lost on B2 because the two-turn search trades damage for
//     flinch chances badly); off in v1/v2 and with `expectimax2-v4?flinch=0`. A landing flinch move whose target
//     still moves this turn flinches it with the move's chance (x2 Serene Grace; not through a substitute or Inner Focus unless Mold
//     Breaker); the flinched Pokemon loses its move, Steadfast +1 Speed; Fake Out fails after its user's
//     first turn out (activeTurns > 1). No flinch is considered when the flinch move's user moves second (owner's rule).
//   - With the knob `weather` off (v1, v2): weather never changes inside the search and does not expire. With it on (040): fog,
//     Forecast, Hydration and the Dig / Dive weather immunity are not modelled (none occurs with the allowed species or the
//     League); the turn order of a turn is fixed at its start, so a weather set mid-turn changes speed from the next turn.
//   - Pursuit, U-turn's switch, Baton Pass, Roar are not modelled.
//   - 042 (knob `hazards`): Stealth Rock and Toxic Spikes on entry are modelled (research R1); a League Pokemon that has not
//     entered yet is valued as entering once (the leaf, unweighted: the retune may tune it). Re-entries (U-turn, AI switches) and
//     Full Restore on that poison are not counted ahead; Synchronize from a hazard's poison (only after Roar) is not modelled.
//   - Quick Claw / Custap / Lagging Tail are not triggered in the model (speedRand not drawn).
//   - Multi-hit moves use one roll and one crit roll for all hits. Variable-power moves other than
//     those listed (Eruption, Facade, Brine, Payback, Avalanche, Punishment, ...) use data power;
//     OHKO moves, Psywave, Magnitude, Present, Endeavor, Bide, Metal Burst, Future Sight score 0.
//   - Opponent ply-2 replies use K_PLY2 AI samples only; AI memory of the player's ability and
//     item is not updated inside the search (only the last move is).
//   - Abilities beyond those the damage port and the items above read are ignored (e.g. Clear
//     Body vs stat drops, Natural Cure on switch, Shed Skin, Synchronize, Static, Flame Body).
//   - Ply 2 does not search our switches; our post-KO replacement inside the search is a damage-
//     race heuristic, not a search.
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { calcDamage, critChance, DECOMP, ENUMS, MOVE_STATUS, TYPE_CHART } from '../damage.mjs';
import { createAdapter } from '../ai/adapter.mjs';
import { AIRng, checkInvalidMoves, speedValuesNow, trainerAIMain } from '../ai/choose.mjs';
import { createAIState, processLog, stateFor } from '../ai/opponent.mjs';
import { replacementSlot } from '../ai/switch.mjs';
import { pickCommand } from '../ai/items.mjs';
import { compareBattlerSpeed, compareBattlerSpeedDirect } from '../ai/cmds/battler.mjs';
import { frustrationPower, gyroBallPower, returnPower, speciesWeightHg, weightTierPower } from '../variable_power.mjs'; // 024: one source of truth

export const EXPECTIMAX2 = 'expectimax2-v1';
export const EXPECTIMAX2_V2 = 'expectimax2-v2';

// Per-version model options (see the header, VERSIONS). v1 = the recorded expectimax2-v1 behaviour.
//   koStop  a ply-1 branch in which an active member fainted is valued by the leaf at once (HORIZON)
//   wAlive  leaf value of being alive, per member (PARAMS.W_ALIVE when absent)
//   wFR     leaf value of one usable opponent Full Restore (PARAMS.W_FR when absent)
export const V1_OPTS = Object.freeze({ koStop: false });
export const V2_OPTS = Object.freeze({ koStop: true, wAlive: 0.25, wFR: 0.1 });
// 018 (specs/018-expectimax2-v4): the search BUDGET as version options, read inside the search with today's values as
// defaults, so v1 and v2 are byte-identical (the 015 replay fixture is the proof):
//   kRoot   trainer-AI samples for the opponent's reply at the root (default PARAMS.K_ROOT)
//   kPly2   samples at each hypothetical second-ply state (default PARAMS.K_PLY2)
//   beam    switch targets searched at the root, best by the damage-race heuristic (default PARAMS.SWITCH_BEAM)
//   floor   a first-ply branch whose weight P(opponent action) x P(branch) is below it is valued by the leaf instead of
//           the second-ply search; the weight is kept (the expectation's mass is unchanged), never dropped (default 0)
//   seedName  name used to seed the private trainer-AI streams (default: the policy name); candidate policies
//           (sim/gauntlet.mjs playerPolicyFor) pass 'expectimax2-v4' so a candidate with v4's knobs equals v4 exactly.
// V4_OPTS is the 018 ladder's result (specs/018-expectimax2-v4/validation-log.md T019-T022, 2026-11-02): each knob
// alone and then the combination, 2,000 paired gauntlets vs v2 on four fixed teams, McNemar exact at alpha 0.05.
// kRoot 4, kPly2 1 and the floor (0.02 and 0.05) each passed alone; switch beam 1 was WORSE on the 014 B2 main team
// (p 0.0065) and is excluded, so the beam stays 2. The combination 4 / 1 / 2 / 0.05 passed on all four teams
// (deficits 0.3 to 1.05 points, p 0.33 to 0.71, none supported) at about 1.55x v2 in the pool.
export const EXPECTIMAX2_V4 = 'expectimax2-v4';
export const V4_OPTS = Object.freeze({ ...V2_OPTS, kRoot: 4, kPly2: 1, beam: 2, floor: 0.05, flinch: 'defend', weather: true, drainHeal: true, hazards: true }); // 030: the foe's flinches, v4 only (owner's decision); 040: weather (the check, 2026-12-04); 041: drains and over-time heals (the check, 2026-12-04); 042: Stealth Rock and Toxic Spikes (the check, 2026-12-05)
// 050: v5 = the reference's second-ply budget + 046 + 047's H = 1; seedName keeps the candidate's trainer-AI streams.
export const EXPECTIMAX2_V5 = 'expectimax2-v5';
export const V5_OPTS = Object.freeze({ ...V4_OPTS, kPly2: 2, hitClear: true, horizon: 1, seedName: EXPECTIMAX2_V4 });

// Process-wide counters (diagnostics and benchmarks only; never read by the search).
export const STATS = { decisions: 0, aiCalls: 0, turns: 0, leaves: 0, ms: 0, aiMs: 0, viewMs: 0, aiDraws: 0, speedInfo: 0, floored: 0 }; // speedInfo: 017 calls; floored: 018 leaf-valued branches

// Search parameters (policy tuning).
export const PARAMS = {
  K_ROOT: 8, // AI samples for the opponent's reply at the root
  K_PLY2: 2, // AI samples at each hypothetical ply-2 state
  SWITCH_BEAM: 2, // switch targets searched at the root (best by the damage-race heuristic)
  W_ALIVE: 1.0,
  W_FR: 0.45,
  WIN: 100,
};

// ---------------------------------------------------------------------------------------------
// Decomp tables

// HitRateByStage (pokeplatinum/include/data/hit_rate_stages.h:4-18), used at
// battle_controller_player.c:2919-2920.
const HIT_RATE_BY_STAGE = (() => {
  const txt = readFileSync(join(DECOMP, 'include/data/hit_rate_stages.h'), 'utf8');
  const body = txt.slice(txt.indexOf('HitRateByStage[]'));
  const rows = [...body.matchAll(/\{\s*(\d+),\s*(\d+)\s*\}/g)].map((m) => [Number(m[1]), Number(m[2])]);
  if (rows.length !== 13) throw new Error(`expectimax2: HitRateByStage has ${rows.length} rows, expected 13`);
  return rows;
})();

// ---------------------------------------------------------------------------------------------
// Move classification from the decomp effect name

const SELF_BOOSTS = {
  ATK_UP: { atk: 1 }, ATK_UP_2: { atk: 2 }, DEF_UP: { def: 1 }, DEF_UP_2: { def: 2 },
  SP_ATK_UP: { spa: 1 }, SP_ATK_UP_2: { spa: 2 }, SP_DEF_UP_2: { spd: 2 }, SPEED_UP_2: { spe: 2 },
  ATK_DEF_UP: { atk: 1, def: 1 }, ATK_SPD_UP: { atk: 1, spe: 1 }, SP_ATK_SP_DEF_UP: { spa: 1, spd: 1 },
  DEF_SPD_UP: { def: 1, spd: 1 }, EVA_UP: { evasion: 1 }, EVA_UP_2_MINIMIZE: { evasion: 2 },
  DEF_UP_DOUBLE_ROLLOUT_POWER: { def: 1 }, SP_DEF_UP_DOUBLE_ELECTRIC_POWER: { spd: 1 },
};
const FOE_DROPS = {
  ATK_DOWN: { atk: -1 }, ATK_DOWN_2: { atk: -2 }, DEF_DOWN: { def: -1 }, DEF_DOWN_2: { def: -2 },
  SPEED_DOWN: { spe: -1 }, SPEED_DOWN_2: { spe: -2 }, SP_DEF_DOWN_2: { spd: -2 },
  ACC_DOWN: { accuracy: -1 }, EVA_DOWN: { evasion: -1 }, ATK_DEF_DOWN: { atk: -1, def: -1 },
};
const USER_DROPS_ON_HIT = {
  USER_SP_ATK_DOWN_2: { spa: -2 }, DEF_SPD_DOWN_HIT: { def: -1, spd: -1 }, LOWER_OWN_ATK_AND_DEF: { atk: -1, def: -1 },
};
const STATUS_OF = {
  STATUS_SLEEP: 'slp', STATUS_PARALYZE: 'par', STATUS_POISON: 'psn', STATUS_BADLY_POISON: 'tox', STATUS_BURN: 'brn',
};
const RECOIL = { RECOIL_HALF: 2, RECOIL_THIRD: 3, RECOIL_BURN_HIT: 3, RECOIL_PARALYZE_HIT: 3, RECOIL_QUARTER: 4 };
const CHARGE_EFFECTS = new Set(['SKIP_CHARGE_TURN_IN_SUN', 'FLY', 'DIG', 'DIVE', 'BOUNCE', 'SHADOW_FORCE',
  'CHARGE_TURN_DEF_UP', 'CHARGE_TURN_HIGH_CRIT', 'CHARGE_TURN_HIGH_CRIT_FLINCH']);
const HEAL_HALF = new Set(['RESTORE_HALF_HP', 'HEAL_HALF_MORE_IN_SUN', 'HEAL_HALF_REMOVE_FLYING_TYPE']);
const eff = (rec) => rec.effect.replace(/^BATTLE_EFFECT_/, '');

function moveInfo(gd, sdId) {
  const key = gd.fromSdMove.get(sdId);
  return key === undefined ? null : gd.moves[key];
}

// ---------------------------------------------------------------------------------------------
// Model state

const BOOST_KEYS = ['atk', 'def', 'spa', 'spd', 'spe', 'accuracy', 'evasion'];
const clampStage = (x) => Math.max(-6, Math.min(6, x));

function monFromReal(p, side, idx) {
  const v = p.volatiles || {};
  let charging = -1;
  if (v.twoturnmove) charging = p.moveSlots.findIndex((s) => s.id === v.twoturnmove.move);
  return {
    side, idx, ref: p,
    hp: p.hp, maxhp: p.maxhp,
    status: p.hp > 0 ? (p.status || '') : '',
    slp: p.status === 'slp' ? (p.statusState.time ?? 1) : 0,
    tox: p.status === 'tox' ? (p.statusState.stage ?? 0) : 0,
    boosts: p.isActive ? { ...p.boosts } : { atk: 0, def: 0, spa: 0, spd: 0, spe: 0, accuracy: 0, evasion: 0 },
    pp: p.moveSlots.map((s) => s.pp),
    item: p.item || '',
    fresh: false, // volatiles come from the live Pokemon
    recharge: !!v.mustrecharge,
    charging,
    yawn: v.yawn ? 1 : 0,
    protectOk: v.stall ? 0.5 : 1,
    protecting: false,
    lastMoveId: p.lastMove ? p.lastMove.id : null,
    lastMoveOk: p.moveLastTurnResult !== false,
    activeTurns: p.activeTurns,
    // 034: the slot a Choice holder is locked to in the live battle (Showdown's choicelock volatile), else -1
    choiceSlot: v.choicelock ? p.moveSlots.findIndex((s) => s.id === v.choicelock.move) : -1,
    // 035: a Metronome holder's remembered move and count (0 to 10) from the live battle
    metMove: p.item === 'metronome' && v.metronome?.lastMove ? v.metronome.lastMove : null,
    metCount: p.item === 'metronome' && v.metronome ? Math.min(10, v.metronome.numConsecutive ?? 0) : 0,
    // 041: Leech Seed on this Pokemon, Ingrain, Aqua Ring (read from the live volatiles in rootState with the knob on)
    seeded: false, rooted: false, ring: false,
    // 042: whether this Pokemon has entered this battle (read from the live battle in rootState with the knob on)
    entered: false,
  };
}

function cloneMon(m) {
  return { ...m, boosts: { ...m.boosts }, pp: m.pp.slice() };
}
function cloneState(S) {
  return {
    turn: S.turn, weather: S.weather, weatherTurns: S.weatherTurns, wxDirty: S.wxDirty,
    sides: S.sides.map((s) => ({ active: s.active, sc: { ...s.sc }, mons: s.mons.map(cloneMon) })),
    items: { ...S.items, trainerItems: S.items.trainerItems.slice() },
    moveHit: S.moveHit.slice(), moveHitBattler: S.moveHitBattler.slice(),
    taken: [{ phys: 0, spec: 0 }, { phys: 0, spec: 0 }],
  };
}
const activeOf = (S, side) => (S.sides[side].active >= 0 ? S.sides[side].mons[S.sides[side].active] : null);
const aliveCount = (S, side) => S.sides[side].mons.reduce((n, m) => n + (m.hp > 0 ? 1 : 0), 0);

// 038 control mode (PLATSIM_X2_CHECK=1): every new fast path (F: the bucketed merge; E: the damage-outcome memo; I: the compact
// damage-table key) is checked against today's computation on every use; a difference throws. X2_CHECK_STATS aggregates the checks
// across the process (bench.mjs reports deltas; tests read it). PLATSIM_AI_FREEZE=1 also deep-freezes the memoised outcome lists.
const X2_CHECK = process.env.PLATSIM_X2_CHECK === '1';
const X2_FREEZE = process.env.PLATSIM_AI_FREEZE === '1';
export const X2_CHECK_STATS = { mergeChecks: 0, outcomeChecks: 0, keyChecks: 0, mismatches: 0 };
function x2Mismatch(msg) {
  X2_CHECK_STATS.mismatches++;
  throw new Error(`x2 check: ${msg}`);
}

function signature(S) {
  let s = `${S.turn}`;
  for (const side of S.sides) {
    s += `|${side.active}:${side.sc.reflect ?? 0},${side.sc.lightscreen ?? 0}`;
    if (side.sc.wish) s += `,W${side.sc.wish}`; // 041: only with a pending wish (knob on)
    const hz = side.sc.rocks || side.sc.tspikes; // 042: hazards on this side, and then its Pokemon's entered flags (knob on)
    if (side.sc.rocks) s += ',R';
    if (side.sc.tspikes) s += `,T${side.sc.tspikes}`;
    for (const m of side.mons) {
      s += `;${m.hp},${m.status},${m.slp},${m.tox},${m.item},${m.recharge ? 1 : 0},${m.charging},${m.yawn}`;
      if (m.choiceSlot >= 0) s += `,c${m.choiceSlot}`; // 034: only when locked (signatures seed the AI samples)
      if (m.metMove) s += `,n${m.metMove}:${m.metCount}`; // 035: only for a Metronome holder with a remembered move
      if (m.seeded) s += ',L'; // 041: only when set (knob on)
      if (m.rooted) s += ',I';
      if (m.ring) s += ',A';
      if (hz && m.entered) s += ',E';
      if (m.idx === side.active) s += `,${BOOST_KEYS.map((k) => m.boosts[k]).join('.')},${m.lastMoveId}`;
    }
  }
  s += `|${S.items.trainerItems.join('.')}|${S.moveHit.join('.')}`;
  if (S.wxDirty) s += `|w${S.weather}${S.weatherTurns}`; // 040: only when the model changed the weather (knob on)
  return s;
}

const WEATHER = { sunnyday: 'sun', raindance: 'rain', sandstorm: 'sand', hail: 'hail' };
// 040: the weather model (knob `weather`, v4 only). Rules and references: specs/040-weather-in-player/research.md R1.
const SD_WEATHER = { rain: 'raindance', sun: 'sunnyday', sand: 'sandstorm', hail: 'hail' };
const WEATHER_MOVES = { WEATHER_RAIN: 'rain', WEATHER_SUN: 'sun', WEATHER_SANDSTORM: 'sand', WEATHER_HAIL: 'hail' };
const WEATHER_ROCK = { rain: 'HOLD_EFFECT_EXTEND_RAIN', sun: 'HOLD_EFFECT_EXTEND_SUN', sand: 'HOLD_EFFECT_EXTEND_SANDSTORM', hail: 'HOLD_EFFECT_EXTEND_HAIL' };
const WEATHER_ABILITY = { ABILITY_DRIZZLE: 'rain', ABILITY_DROUGHT: 'sun', ABILITY_SAND_STREAM: 'sand', ABILITY_SNOW_WARNING: 'hail' };
const wxOn = (X) => X.opts.weather === true;
// 041: the drain and over-time heal model (knob `drainHeal`, v4 only). Rules: specs/041-drains-heals-in-player/research.md R1.
const dhOn = (X) => X.opts.drainHeal === true;
// 042: the entry hazards Stealth Rock and Toxic Spikes (knob `hazards`, v4 only). Rules: specs/042-hazards-in-player/research.md R1.
const hzOn = (X) => X.opts.hazards === true;
const ROCK_MUL = new Map(TYPE_CHART.entries.filter((e) => e.atk === 'TYPE_ROCK').map((e) => [e.def, e.mul])); // battle_lib.c table
// L7: Big Root raises a heal x(100 + param)/100, rounded down, after the minimum 1 (the existing `bigRoot` knob also turns it off)
function bigRootHeal(X, m, heal) {
  return m.item && X.opts.bigRoot !== false && holdEffect(X, m.item) === 'HOLD_EFFECT_LEECH_BOOST'
    ? Math.floor((heal * (100 + itemParam(X, m.item))) / 100) : heal;
}
// W7: Cloud Nine / Air Lock on either active Pokemon suppresses every weather effect (the count still runs).
function wxNow(X, S) {
  if (!S.weather) return '';
  for (const side of [0, 1]) {
    const m = activeOf(S, side);
    if (m && m.hp > 0) { const a = staticInfo(X, m).ability; if (a === 'ABILITY_CLOUD_NINE' || a === 'ABILITY_AIR_LOCK') return ''; }
  }
  return S.weather;
}
// W1-W3: a weather move. The same weather fails, except Hail over permanent hail (effect_script_0164.s:5); otherwise it
// replaces any weather for 5 turns, + the matching rock's param (3).
function setWeatherByMove(X, S, u, w) {
  if (S.weather === w && !(w === 'hail' && S.weatherTurns === 0)) return false;
  let turns = 5;
  if (u.item && holdEffect(X, u.item) === WEATHER_ROCK[w]) turns += itemParam(X, u.item);
  S.weather = w; S.weatherTurns = turns; S.wxDirty = true;
  return true;
}

// ---------------------------------------------------------------------------------------------
// Decision context (one per decision; caches)

function cheapHash(str) {
  let h = 0x811c9dc5;
  for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 0x01000193); }
  return h >>> 0;
}

const battleStates = new WeakMap();

function mirrorFor(battle, trainer, name) {
  let per = battleStates.get(battle);
  if (!per) { per = new Map(); battleStates.set(battle, per); }
  let st = per.get(name);
  if (!st) {
    // A private mirror of the AI's memory, rebuilt from the public log by the same processLog the
    // real AI uses. Its RNG is a throwaway stream (only its 4 initial speedRand draws use it).
    const mirror = createAIState(battle, { trainer, aiSide: 'p2', rng: new AIRng(0) });
    const seedBase = parseInt(createHash('sha256').update(`${Array.isArray(battle.prngSeed) ? battle.prngSeed.join(',') : String(battle.prngSeed)}|${name}`).digest('hex').slice(0, 8), 16) >>> 0;
    st = { mirror, seedBase };
    per.set(name, st);
  }
  return st;
}

function staticInfo(X, m) {
  let s = X.static.get(m.ref);
  if (!s) {
    const moves = m.ref.moveSlots.map((slot) => ({ id: slot.id, rec: moveInfo(X.gd, slot.id) }));
    const types = m.ref.getTypes();
    const ability = ENUMS.abilities[m.ref.getAbility().num] ?? 'ABILITY_NONE';
    let bestPhysical = 0, bestSpecial = 0;
    for (const mv of moves) {
      if (!mv.rec || mv.rec.power <= 1) continue;
      if (mv.rec.category === 'CLASS_PHYSICAL') bestPhysical = Math.max(bestPhysical, mv.rec.power);
      if (mv.rec.category === 'CLASS_SPECIAL') bestSpecial = Math.max(bestSpecial, mv.rec.power);
    }
    s = { moves, types, ability, physical: bestPhysical > bestSpecial };
    X.static.set(m.ref, s);
  }
  return s;
}
const itemConst = (X, sdItem) => {
  if (!sdItem) return 'ITEM_NONE';
  const it = X.battle.dex.items.get(sdItem);
  return ENUMS.items[it.num] ?? 'ITEM_NONE';
};
const holdEffect = (X, sdItem) => (sdItem ? X.gd.itemByConst.get(itemConst(X, sdItem))?.hold_effect ?? '' : '');
const itemParam = (X, sdItem) => (sdItem ? X.gd.itemByConst.get(itemConst(X, sdItem))?.effect_param ?? 0 : 0);

// ---------------------------------------------------------------------------------------------
// Shadow battle (hypothetical state materialised over the live objects; never writes to them)

function shadowBattle(X, S) {
  const real = X.battle;
  const b = Object.create(real);
  const sides = [0, 1].map((i) => Object.create(real.sides[i]));
  sides.forEach((sh, i) => {
    const ss = S.sides[i];
    const mons = ss.mons.map((m) => {
      const p = Object.create(m.ref);
      const active = ss.active === m.idx;
      p.side = sh;
      p.hp = m.hp;
      p.fainted = m.hp <= 0;
      p.status = m.status;
      p.statusState = { ...m.ref.statusState, time: m.slp, stage: m.tox };
      p.boosts = active ? { ...m.boosts } : { atk: 0, def: 0, spa: 0, spd: 0, spe: 0, accuracy: 0, evasion: 0 };
      const vol = active && !m.fresh ? { ...m.ref.volatiles } : {};
      if (!m.recharge) delete vol.mustrecharge; else vol.mustrecharge = vol.mustrecharge ?? { id: 'mustrecharge' };
      if (dhOn(X) && active) { // 041: the model's seed, root and ring (the adapter reads them: sim/ai/adapter.mjs:493-520)
        if (!m.seeded) delete vol.leechseed; else if (!vol.leechseed) vol.leechseed = { id: 'leechseed', source: real.sides[1 - i].active[0] };
        if (!m.rooted) delete vol.ingrain; else vol.ingrain = vol.ingrain ?? { id: 'ingrain' };
        if (!m.ring) delete vol.aquaring; else vol.aquaring = vol.aquaring ?? { id: 'aquaring' };
      }
      p.volatiles = vol;
      // Pokemon.getTypes() runs the 'Type' event; in gen 4 only Roost changes it (Showdown
      // data/mods/gen4 conditions). Without Roost the result is the stored types, so answer that
      // directly (a large share of the AI's cost on hypothetical states).
      if (!vol.roost) { const types = m.ref.types; p.getTypes = () => types.slice(); }
      p.isActive = active;
      p.position = 0;
      p.moveSlots = m.ref.moveSlots.map((s, j) => ({ ...s, pp: m.pp[j] ?? s.pp }));
      p.item = m.item;
      p.lastMove = m.lastMoveId ? real.dex.moves.get(m.lastMoveId) : null;
      p.moveLastTurnResult = m.lastMoveOk;
      p.activeTurns = m.activeTurns;
      return p;
    });
    sh.pokemon = mons;
    sh.active = [ss.active >= 0 ? mons[ss.active] : null];
    const sc = { ...real.sides[i].sideConditions };
    delete sc.reflect; delete sc.lightscreen;
    if (ss.sc.reflect) sc.reflect = { id: 'reflect', duration: ss.sc.reflect };
    if (ss.sc.lightscreen) sc.lightscreen = { id: 'lightscreen', duration: ss.sc.lightscreen };
    if (hzOn(X)) { // 042: the predicted hazards (the AI reads hazards only on the player's side; written for a consistent view)
      delete sc.stealthrock; delete sc.toxicspikes;
      if (ss.sc.rocks) sc.stealthrock = { id: 'stealthrock' };
      if (ss.sc.tspikes) sc.toxicspikes = { id: 'toxicspikes', layers: ss.sc.tspikes };
    }
    sh.sideConditions = sc;
    if (dhOn(X)) { // 041: the predicted wish in the position's slot conditions
      const live = real.sides[i].slotConditions || [{}];
      if (!!live[0]?.wish !== !!ss.sc.wish || (ss.sc.wish && live[0].wish.duration !== ss.sc.wish)) {
        const slot0 = { ...(live[0] || {}) };
        delete slot0.wish;
        if (ss.sc.wish) slot0.wish = { id: 'wish', duration: ss.sc.wish };
        sh.slotConditions = [slot0, ...live.slice(1)];
      }
    }
    sh.pokemonLeft = mons.filter((x) => x.hp > 0).length;
  });
  sides[0].foe = sides[1];
  sides[1].foe = sides[0];
  b.sides = sides; // Battle.p1 / p2 are getters over this.sides
  b.turn = S.turn;
  if (S.wxDirty) { // 040: the model changed the weather in this branch
    const f = Object.create(real.field);
    f.weather = S.weather ? SD_WEATHER[S.weather] : '';
    f.weatherState = S.weather ? { id: f.weather, duration: S.weatherTurns } : { id: '' };
    b.field = f;
  }
  return b;
}

const partyOrderOf = (b) => {
  const order = (side) => {
    const mons = side.pokemon.slice();
    if (mons.every((p) => Number.isInteger(p.platsimSlot))) mons.sort((a, c) => a.platsimSlot - c.platsimSlot);
    return mons;
  };
  return { p1: order(b.p1), p2: order(b.p2) };
};

// A view = {battle, ai adapter} for a state: the live battle at the root, a shadow elsewhere.
function viewOf(X, S) {
  if (S === X.root) return X.rootView;
  const key = signature(S);
  let v = X.views.get(key);
  if (!v) {
    const b = shadowBattle(X, S);
    const ai = createAdapter(b, { aiSide: 'p2', partyOrder: partyOrderOf(b), speedRand: (i) => X.speedRand[i] });
    v = { battle: b, ai, key };
    X.views.set(key, v);
  }
  return v;
}

// ---------------------------------------------------------------------------------------------
// Speed / order

const FASTER = 0; // COMPARE_SPEED_FASTER, include/constants/battle.h:163
function speedInfo(X, S) {
  STATS.speedInfo++;
  const v = viewOf(X, S);
  if (v.speed) return v.speed;
  const mem = { monSpeedValues: [0, 0, 0, 0] };
  let pFirst = 0.5;
  const a = activeOf(S, 0), o = activeOf(S, 1);
  if (a && o && a.hp > 0 && o.hp > 0) {
    const claw = (m) => X.opts.quickClaw !== false && !!m.item && holdEffect(X, m.item) === 'HOLD_EFFECT_SOMETIMES_PRIORITY';
    if (claw(a) || claw(o)) {
      // 036: a Quick Claw moves its holder first on a 20% draw (battle_lib.c:1278); the game's comparison runs once per claw outcome
      // (speedRand 0 triggers, 1 does not) and the results are weighted; a speed tie counts 0.5 only when speed decides.
      const saved = [X.speedRand[0], X.speedRand[1]];
      const outs = (m) => (claw(m) ? [[true, 0.2], [false, 0.8]] : [[null, 1]]);
      pFirst = 0;
      for (const [ca, wa] of outs(a)) {
        for (const [co, wo] of outs(o)) {
          if (ca !== null) X.speedRand[0] = ca ? 0 : 1;
          if (co !== null) X.speedRand[1] = co ? 0 : 1;
          const m2 = { monSpeedValues: [0, 0, 0, 0] };
          // the direct comparison: the per-decision speed-pair memo (017) would keep the first claw reading
          const r = compareBattlerSpeedDirect({ ai: v.ai, mem: m2, rand: () => 0 }, 0, 1);
          let p = r === FASTER ? 1 : 0;
          if (!!ca === !!co && m2.monSpeedValues[0] === m2.monSpeedValues[1]) p = 0.5;
          pFirst += wa * wo * p;
          mem.monSpeedValues = m2.monSpeedValues;
        }
      }
      [X.speedRand[0], X.speedRand[1]] = saved;
    } else {
      const r = compareBattlerSpeed({ ai: v.ai, mem, rand: () => 0 }, 0, 1);
      pFirst = r === FASTER ? 1 : 0;
      if (mem.monSpeedValues[0] === mem.monSpeedValues[1]) pFirst = 0.5;
    }
  }
  v.speed = { pFirst, speeds: mem.monSpeedValues };
  return v.speed;
}

// ---------------------------------------------------------------------------------------------
// Damage

function variablePower(X, S, u, t, rec, uRef, tRef) {
  const e = eff(rec);
  switch (e) {
    case 'POWER_BASED_ON_FRIENDSHIP': return returnPower(uRef.happiness ?? 0); // TAI:3018-3021 (024: shared formula)
    case 'POWER_BASED_ON_LOW_FRIENDSHIP': return frustrationPower(uRef.happiness ?? 0); // TAI:3023-3026
    case 'INCREASE_POWER_WITH_WEIGHT': return weightTierPower(speciesWeightHg(ENUMS.species[tRef.species.num])); // TAI:3055-3072
    case 'RANDOM_POWER_BASED_ON_IVS': { // TAI:2973-2993 (power part)
      const iv = uRef.set.ivs;
      const p = ((iv.hp & 2) >> 1) | ((iv.atk & 2) >> 0) | ((iv.def & 2) << 1) | ((iv.spe & 2) << 2) | ((iv.spa & 2) << 3) | ((iv.spd & 2) << 4);
      return Math.trunc(p * 40 / 63) + 30;
    }
    case 'POWER_BASED_ON_LOW_SPEED': { // TAI:2995-3003
      const { speeds } = speedInfo(X, S);
      const a = speeds[u.side === 0 ? 0 : 1], d = speeds[u.side === 0 ? 1 : 0];
      return gyroBallPower(a, d); // 024: shared formula (0 when a is 0)
    }
    default: return undefined;
  }
}
function hiddenPowerType(uRef) { // TAI:2973-2993 (type part)
  const iv = uRef.set.ivs;
  let type = ((iv.hp & 1) >> 0) | ((iv.atk & 1) << 1) | ((iv.def & 1) << 2) | ((iv.spe & 1) << 3) | ((iv.spa & 1) << 4) | ((iv.spd & 1) << 5);
  type = Math.trunc(type * 15 / 63) + 1;
  const mystery = ENUMS.types.indexOf('TYPE_MYSTERY');
  if (type >= mystery) type++;
  return ENUMS.types[type];
}

// 038 I: the damage-table memo key. Every part is listed here, once: the attacker and target slots, the move, both sides' five
// stat stages (atk, def, spa, spd, spe; each -6..6), both statuses, the attacker's pinch state, both items, the target side's
// Reflect and Light Screen, both fresh flags, and the Metronome count when the attacker remembers a move. The numeric parts
// (stages base 13, one bit per flag, the two slots) are packed into one exact integer (dmgKey, below 2^53), and the rest is a short
// string (dmgKeyRest): X.dmg maps the number to a Map from the string (measured: 3.0% faster than one long string, interleaved
// A/B). PLATSIM_X2_CHECK=1 checks per decision that the pair makes exactly the distinctions of today's string (dmgKeyReference),
// in both directions.
function dmgKey(S, u, t, rec, pinch) {
  const a = u.boosts, b = t.boosts, sc = S.sides[t.side].sc;
  let n = (a.atk + 6) + 13 * ((a.def + 6) + 13 * ((a.spa + 6) + 13 * ((a.spd + 6) + 13 * (a.spe + 6))));
  n = n * 371293 + ((b.atk + 6) + 13 * ((b.def + 6) + 13 * ((b.spa + 6) + 13 * ((b.spd + 6) + 13 * (b.spe + 6))))); // 371293 = 13^5
  n = n * 32 + (pinch | (sc.reflect ? 2 : 0) | (sc.lightscreen ? 4 : 0) | (u.fresh ? 8 : 0) | (t.fresh ? 16 : 0));
  return n * 144 + ((u.side * 6 + u.idx) * 12 + t.side * 6 + t.idx); // below 2^53: 13^10 x 32 x 144 is about 6.3e14
}
function dmgKeyRest(u, t, rec, wx = '', ig = '') {
  return `${rec.key}|${u.status}|${t.status}|${u.item}|${t.item}${u.metMove ? `|${u.metCount}` : ''}${wx ? `|w${wx}` : ''}${ig ? `|I${ig}` : ''}`;
}
// Today's key (before 038), the control mode's reference.
function dmgKeyReference(S, u, t, rec, pinch, wx = '', ig = '') {
  return `${ig ? `I${ig}:` : ''}${wx ? `w${wx}:` : ''}${u.side}${u.idx}>${t.side}${t.idx}:${rec.key}:${BOOST_KEYS.slice(0, 5).map((k) => u.boosts[k]).join('.')}/${BOOST_KEYS.slice(0, 5).map((k) => t.boosts[k]).join('.')}:${u.status}:${t.status}:${pinch}:${u.item}:${t.item}:${S.sides[t.side].sc.reflect ? 1 : 0}${S.sides[t.side].sc.lightscreen ? 1 : 0}:${u.fresh ? 1 : 0}${t.fresh ? 1 : 0}${u.metMove ? `:n${u.metCount}` : ''}`;
}
function dmgKeyCheck(X, key, ref) {
  X2_CHECK_STATS.keyChecks++;
  X.keyFwd ??= new Map(); X.keyBack ??= new Map();
  const r = X.keyFwd.get(key), k = X.keyBack.get(ref);
  if (r !== undefined && r !== ref) x2Mismatch(`dmg key ${key} maps to ${r} and ${ref}`);
  if (k !== undefined && k !== key) x2Mismatch(`dmg key ${ref} has ${k} and ${key}`);
  X.keyFwd.set(key, ref); X.keyBack.set(ref, key);
}
export const _dmgKeyForTest = { dmgKey, dmgKeyRest, dmgKeyReference, dmgKeyCheck };

// Damage table for u's move `slot` on t: {fixed} or {rolls, crolls, critP}; null if no damage.
function damageTable(X, S, u, t, rec) {
  const e = eff(rec);
  const sInfo = staticInfo(X, u);
  const tInfo = staticInfo(X, t);
  const pinch = u.hp * 3 <= u.maxhp ? 1 : 0;
  // 040: a branch whose weather the model changed keys its damage by that weather (W8 to W11 go through the damage code)
  const wx = S.wxDirty ? (S.weather || 'none') : '';
  // 041 L2d: a rooted Pokemon is grounded (Levitate and Magnet Rise lose their Ground immunity: damage.mjs:267, :619); the root
  // enters the key only when one side is rooted (knob on)
  const ig = dhOn(X) && (u.rooted || t.rooted) ? `${u.rooted ? 1 : 0}${t.rooted ? 1 : 0}` : '';
  const knum = dmgKey(S, u, t, rec, pinch), rest = dmgKeyRest(u, t, rec, wx, ig);
  if (X2_CHECK) dmgKeyCheck(X, `${knum}#${rest}`, dmgKeyReference(S, u, t, rec, pinch, wx, ig));
  let memo = X.dmg.get(knum);
  if (!memo) X.dmg.set(knum, (memo = new Map()));
  const key = rest;
  let d = memo.get(key);
  if (d !== undefined) return d;
  d = null;
  const num = rec.id;
  let fixed;
  if (e === 'LEVEL_DAMAGE_FLAT') fixed = u.ref.level;
  else if (e === '40_DAMAGE_FLAT') fixed = 40;
  else if (e === '20_DAMAGE_FLAT') fixed = 20;
  else if (e === 'HALVE_HP') fixed = -1; // computed at use time from t.hp
  let power, type;
  if (fixed === undefined && rec.power <= 1) {
    power = variablePower(X, S, u, t, rec, u.ref, t.ref);
    if (power === undefined || power <= 0) { memo.set(key, null); return null; }
    if (e === 'RANDOM_POWER_BASED_ON_IVS') type = hiddenPowerType(u.ref);
  }
  // 017: the live-Pokemon conversions come from the root adapter's per-decision memo (015 damageInput, identical to
  // fromShowdown for the current live state; dropped by beginDecision() in makeContext). The structs are shared and
  // read-only, so fix() below works on shallow copies; `stages` and `types` are replaced, never mutated.
  const di = X.rootView.ai.damageInput(u.ref, t.ref, num, { power, type, powerMul: 10 });
  const base = { attacker: { ...di.attacker }, defender: { ...di.defender }, move: di.move, field: { ...di.field }, crit: false };
  if (S.wxDirty) base.field.weather = S.weather; // 040
  const fix = (bt, m, info) => {
    bt.stages = { atk: m.boosts.atk, def: m.boosts.def, spa: m.boosts.spa, spd: m.boosts.spd };
    bt.hp = m.hp;
    bt.status = m.status;
    bt.item = itemConst(X, m.item);
    if (m.fresh) {
      bt.flashFire = false; bt.charge = false; bt.helpingHand = false; bt.metronomeTurns = 0; bt.foresight = false;
      bt.magnetRise = false; bt.ingrain = false; bt.roosting = false; bt.miracleEye = false; bt.focusEnergy = false;
      bt.abilitySuppressed = false; bt.embargo = false; bt.types = info.types.map((x) => `TYPE_${x.toUpperCase()}`);
      if (bt.types.length === 1) bt.types.push(bt.types[0]);
    }
    if (dhOn(X)) bt.ingrain = !!m.rooted; // 041 L2d: the predicted root grounds its Pokemon
  };
  fix(base.attacker, u, sInfo);
  fix(base.defender, t, tInfo);
  if (u.metMove) base.attacker.metronomeTurns = u.metCount; // 035: the model's count (battle_script.c:1350)
  const sc = S.sides[t.side].sc;
  base.field.defenderSide = { ...base.field.defenderSide, reflect: !!sc.reflect, lightScreen: !!sc.lightscreen };
  const fieldAb = (bt) => (bt.abilitySuppressed ? 'ABILITY_NONE' : bt.ability);
  base.field.abilitiesOnField = [fieldAb(base.attacker), fieldAb(base.defender)].filter((x, i) => (i === 0 ? u.hp > 0 : t.hp > 0));
  base.field.attackerSideAbilities = [fieldAb(base.attacker)];
  base.field.defenderSideAbilities = [fieldAb(base.defender)];
  const nc = calcDamage(base);
  if (nc.immune) { memo.set(key, null); return null; }
  if (fixed !== undefined) {
    d = { fixed };
  } else {
    const cr = calcDamage({ ...base, crit: true });
    const stage = /HIGH_CRITICAL/.test(e) ? 1 : 0;
    // 029: the hit's super-effectiveness and its type after Normalize, for the resist berries (damageOutcomes)
    const mtype = base.attacker.ability === 'ABILITY_NORMALIZE' ? 'TYPE_NORMAL' : (type ?? rec.type);
    d = { rolls: nc.rolls, crolls: cr.rolls, critP: critChance(base, stage), se: !!(nc.moveStatusMask & MOVE_STATUS.SUPER_EFFECTIVE), mtype };
  }
  memo.set(key, d);
  return d;
}

// 030: the move effects that can flinch (decomp BATTLE_EFFECT_*; all single-hit moves).
const FLINCH_EFFECTS = new Set(['FLINCH_HIT', 'FLINCH_BURN_HIT', 'FLINCH_FREEZE_HIT', 'FLINCH_PARALYZE_HIT',
  'FLINCH_DOUBLE_DAMAGE_FLY_OR_BOUNCE', 'FLINCH_MINIMIZE_DOUBLE_HIT', 'CHARGE_TURN_HIGH_CRIT_FLINCH', 'ALWAYS_FLINCH_FIRST_TURN_ONLY']);

// 030: the chance that this landing hit flinches its target (subscript_flinch_mon.s; battle_script.c:8369 Serene
// Grace). Zero unless the target still moves this turn (foeMovesLater: the owner's rule, a Pokemon that has moved
// cannot be flinched), survived, is not behind a substitute and lacks Inner Focus (Mold Breaker gets through).
function flinchChance(X, S, side, rec, e, foeMovesLater) {
  if (!X.opts.flinch || !foeMovesLater || !FLINCH_EFFECTS.has(e)) return 0;
  // 030 diagnosis knob: 'attack' = only the player's flinch moves, 'defend' = only the foe's (default true = both)
  if ((X.opts.flinch === 'attack' && side !== 0) || (X.opts.flinch === 'defend' && side !== 1)) return 0;
  const u = activeOf(S, side), t = activeOf(S, 1 - side);
  if (!u || !t || t.hp <= 0) return 0;
  if (!t.fresh && t.ref.volatiles && t.ref.volatiles.substitute) return 0;
  const ua = staticInfo(X, u).ability;
  if (staticInfo(X, t).ability === 'ABILITY_INNER_FOCUS' && ua !== 'ABILITY_MOLD_BREAKER') return 0;
  const c = Math.min(100, (rec.effect_chance || 0) * (ua === 'ABILITY_SERENE_GRACE' ? 2 : 1)) / 100;
  return side === 0 && X.opts.flinchAtk !== undefined ? c * X.opts.flinchAtk : c; // 030 diagnosis: weight on the player's own flinch odds
}

// 030: a flinched Pokemon loses its move (battle_controller_player.c:2528); Steadfast +1 Speed (subscript_flinched.s).
// Its turn still ends through ClearFlags, which clears its move-hit record (battle_controller_player.c:4389; the live
// AI tracker does the same on `|cant|`, sim/ai/opponent.mjs): without this the trainer-AI prediction after a flinch
// sees a hit that the game has already cleared and predicts switches the game never makes (030 diagnosis).
function flinchStop(X, S, side, u) {
  S.moveHit[side] = 0;
  u.flinched = false;
  u.lastMoveOk = false;
  if (staticInfo(X, u).ability === 'ABILITY_STEADFAST') u.boosts.spe = clampStage(u.boosts.spe + 1);
}

const HITS = { MULTI_HIT: [[2, 3 / 8], [3, 3 / 8], [4, 1 / 8], [5, 1 / 8]], HIT_TWICE: [[2, 1]], POISON_MULTI_HIT: [[2, 1]] };

// 029: a type-resist berry (HOLD_EFFECT_WEAKEN_SE_<TYPE>; FIGHTING is spelled FIGHT) halves a super-effective hit of its type,
// Chilan (HOLD_EFFECT_WEAKEN_NORMAL) any Normal hit; the game halves the HP change (integer) after the final damage, first hit
// only, then removes the berry (res/battle/scripts/subscripts/subscript_type_resist_berry.s, from subscript_update_hp.s:10).
function resistBerryApplies(X, t, d) {
  if (X.opts.resistBerries === false || !t.item || !d || !d.mtype) return false;
  const h = holdEffect(X, t.item);
  if (h === 'HOLD_EFFECT_WEAKEN_NORMAL') return d.mtype === 'TYPE_NORMAL';
  if (!h.startsWith('HOLD_EFFECT_WEAKEN_SE_') || !d.se) return false;
  const ty = h.slice('HOLD_EFFECT_WEAKEN_SE_'.length);
  return d.mtype === `TYPE_${ty === 'FIGHT' ? 'FIGHTING' : ty}`;
}

// Outcome buckets [{p, dmg}] of one hit of `rec` (given it hits) against t's current HP.
function damageOutcomes(X, S, u, t, rec) {
  const d = damageTable(X, S, u, t, rec);
  if (!d) return null;
  if (d.fixed !== undefined) {
    const dmg = d.fixed < 0 ? Math.max(1, Math.floor(t.hp / 2)) : d.fixed;
    return [{ p: 1, dmg }];
  }
  const hits = HITS[eff(rec)] ?? [[1, 1]];
  const berry = resistBerryApplies(X, t, d); // 029: the first hit is halved (integer), the rest as rolled
  const total = (r, n) => (berry ? Math.floor(r / 2) + (n - 1) * r : r * n);
  const ws = [];
  for (const [n, pn] of hits) {
    for (let i = 0; i < 16; i++) {
      ws.push([total(d.rolls[i], n), (1 - d.critP) / 16 * pn]);
      if (d.critP > 0) ws.push([total(d.crolls[i], n), d.critP / 16 * pn]);
    }
  }
  let pKO = 0;
  const non = [];
  for (const [dmg, w] of ws) {
    if (dmg >= t.hp) pKO += w; else non.push([dmg, w]);
  }
  const out = [];
  if (pKO > 0) out.push({ p: pKO, dmg: t.hp, berry });
  if (non.length) {
    non.sort((a, b) => a[0] - b[0]);
    const tot = non.reduce((s, x) => s + x[1], 0);
    const lo = non[0][0], hi = non[non.length - 1][0];
    if (hi - lo <= Math.max(2, t.maxhp * 0.06)) {
      out.push({ p: tot, dmg: Math.round(non.reduce((s, x) => s + x[0] * x[1], 0) / tot), berry });
    } else {
      let acc = 0, s1 = 0, w1 = 0, s2 = 0, w2 = 0;
      for (const [dmg, w] of non) {
        if (acc + w / 2 <= tot / 2) { s1 += dmg * w; w1 += w; } else { s2 += dmg * w; w2 += w; }
        acc += w;
      }
      if (w1 > 0) out.push({ p: w1, dmg: Math.round(s1 / w1), berry });
      if (w2 > 0) out.push({ p: w2, dmg: Math.round(s2 / w2), berry });
    }
  }
  return out;
}

// battle_controller_player.c:2865-2960 BattleControllerPlayer_CheckMoveHitAccuracy, as P(hit).
function hitChance(X, S, u, t, rec, targetMoved = false) {
  if (rec.accuracy === 0) return 1; // :2900-2903
  const e = eff(rec);
  if (e === 'BYPASS_ACCURACY' || e === 'PRIORITY_NEG_1_BYPASS_ACCURACY') return 1;
  const ua = staticInfo(X, u).ability, ta = staticInfo(X, t).ability;
  const moldBreaker = ua === 'ABILITY_MOLD_BREAKER';
  let accStages = u.boosts.accuracy;
  let evaStages = -t.boosts.evasion;
  if (ua === 'ABILITY_SIMPLE') accStages *= 2;
  if (ta === 'ABILITY_SIMPLE' && !moldBreaker) evaStages *= 2;
  if (ta === 'ABILITY_UNAWARE' && !moldBreaker) accStages = 0;
  if (ua === 'ABILITY_UNAWARE') evaStages = 0;
  if (!t.fresh && t.ref.volatiles?.foresight && evaStages < 0) evaStages = 0;
  const sum = Math.max(0, Math.min(12, 6 + evaStages + accStages));
  let hitRate = rec.accuracy;
  if (wxOn(X)) { // 040 W12 (battle_controller_player.c:2915, 3024-3031)
    const w = wxNow(X, S);
    if (e === 'THUNDER' && w === 'rain') return 1;
    if (e === 'BLIZZARD' && w === 'hail') return 1;
    if (e === 'THUNDER' && w === 'sun') hitRate = 50;
  }
  const [num, den] = HIT_RATE_BY_STAGE[sum];
  hitRate = Math.floor((hitRate * num) / den);
  if (ua === 'ABILITY_COMPOUND_EYES') hitRate = Math.floor(hitRate * 130 / 100);
  const noCloudNine = ![ua, ta].some((a) => a === 'ABILITY_CLOUD_NINE' || a === 'ABILITY_AIR_LOCK');
  if (noCloudNine) {
    if (S.weather === 'sand' && ta === 'ABILITY_SAND_VEIL' && !moldBreaker) hitRate = Math.floor(hitRate * 80 / 100);
    if (S.weather === 'hail' && ta === 'ABILITY_SNOW_CLOAK' && !moldBreaker) hitRate = Math.floor(hitRate * 80 / 100);
  }
  if (ua === 'ABILITY_HUSTLE' && rec.category === 'CLASS_PHYSICAL') hitRate = Math.floor(hitRate * 80 / 100);
  if (holdEffect(X, t.item) === 'HOLD_EFFECT_ACC_REDUCE') hitRate = Math.floor(hitRate * (100 - itemParam(X, t.item)) / 100);
  if (holdEffect(X, u.item) === 'HOLD_EFFECT_ACCURACY_UP') hitRate = Math.floor(hitRate * (100 + itemParam(X, u.item)) / 100);
  if (targetMoved && X.opts.zoomLens !== false && holdEffect(X, u.item) === 'HOLD_EFFECT_ACCURACY_UP_SLOWER') {
    hitRate = Math.floor(hitRate * (100 + itemParam(X, u.item)) / 100); // 036: Zoom Lens
  }
  return Math.min(100, hitRate) / 100; // miss iff (rand % 100) + 1 > hitRate (:2949)
}

// ---------------------------------------------------------------------------------------------
// Turn resolution

function addBoosts(m, b) {
  for (const k of Object.keys(b)) m.boosts[k] = clampStage(m.boosts[k] + b[k]);
}

function afterHpLoss(X, m) {
  if (m.hp > 0 && m.item && holdEffect(X, m.item) === 'HOLD_EFFECT_HP_PCT_RESTORE' && m.hp * 2 <= m.maxhp) {
    m.hp = Math.min(m.maxhp, m.hp + Math.floor(m.maxhp * itemParam(X, m.item) / 100));
    m.item = '';
  }
}

function doSwitch(X, S, side, idx) {
  const sd = S.sides[side];
  const old = activeOf(S, side);
  if (old) {
    old.boosts = { atk: 0, def: 0, spa: 0, spd: 0, spe: 0, accuracy: 0, evasion: 0 };
    old.fresh = true; old.recharge = false; old.charging = -1; old.yawn = 0; old.protectOk = 1;
    if (old.status === 'tox') old.tox = 0;
    old.lastMoveId = null;
    old.choiceSlot = -1; // 034: leaving the field ends a Choice lock
    old.metMove = null; old.metCount = 0; // 035: a switch forgets the Metronome move
    old.seeded = false; old.rooted = false; old.ring = false; // 041 L1f: leaving the field ends the seed, root and ring
  }
  sd.active = idx;
  const m = sd.mons[idx];
  m.choiceSlot = -1;
  m.metMove = null; m.metCount = 0;
  m.fresh = true; m.activeTurns = 0; m.lastMoveId = null; m.lastMoveOk = true;
  m.boosts = { atk: 0, def: 0, spa: 0, spd: 0, spe: 0, accuracy: 0, evasion: 0 };
  S.moveHit[side === 0 ? 0 : 1] = 0;
  if (hzOn(X)) { // 042: the hazards act before entry abilities (H3b); a Pokemon they KO has no entry ability
    entryHazards(X, S, side, m);
    m.entered = true;
    if (m.hp <= 0) return;
  }
  if (staticInfo(X, m).ability === 'ABILITY_INTIMIDATE') {
    const foe = activeOf(S, 1 - side);
    if (foe && foe.hp > 0) addBoosts(foe, { atk: -1 });
  }
  // 040 W6 (battle_lib.c:3739-3780): a weather ability on entry sets permanent weather unless it is already up permanently
  const ew = wxOn(X) ? WEATHER_ABILITY[staticInfo(X, m).ability] : undefined;
  if (ew && !(S.weather === ew && S.weatherTurns === 0)) { S.weather = ew; S.weatherTurns = 0; S.wxDirty = true; }
}

// 042 H1b (battle_script.c:8302-8345): Rock's matchup picks the divisor (x4: 2, x2: 4, x1: 8, x0.5: 16, x0.25: 32);
// BattleSystem_Divide (battle_lib.c:3598-3618): floor, minimum 1.
function rockDamage(X, m) {
  let d = 8;
  for (const ty of new Set(staticInfo(X, m).types)) {
    const mul = ROCK_MUL.get(`TYPE_${ty.toUpperCase()}`);
    if (mul === 20) d /= 2; else if (mul === 5) d *= 2; // TYPE_MULTI_SUPER_EFF / NOT_VERY_EFF (Rock is never immune)
  }
  return Math.max(1, Math.floor(m.maxhp / d));
}
// 042 H2c (subscript_hazards_check.s:6-11): Levitate and the Flying type skip Toxic Spikes (Gravity, Iron Ball, Magnet Rise:
// none in these battles)
const grounded = (info) => !info.types.includes('Flying') && info.ability !== 'ABILITY_LEVITATE';
// 042: the hazards on `side` act on its entering Pokemon `m`, in the game's order (subscript_hazards_check.s: Magic Guard skips
// all; Toxic Spikes, then Stealth Rock)
function entryHazards(X, S, side, m) {
  const sc = S.sides[side].sc;
  if (m.hp <= 0 || !(sc.rocks || sc.tspikes)) return; // H1e
  const info = staticInfo(X, m);
  if (info.ability === 'ABILITY_MAGIC_GUARD') return; // H1c, H2d
  if (sc.tspikes && grounded(info)) {
    if (info.types.includes('Poison')) sc.tspikes = 0; // H2d: a grounded Poison type removes the layers
    else if (!m.status) { // H2b, H2e-H2g: 1 layer poisons, 2 badly poison (counter 0); Steel, Immunity, Leaf Guard in sun: none
      const st = sc.tspikes >= 2 ? 'tox' : 'psn';
      if (!statusImmune(X, m, st, S)) { m.status = st; m.tox = 0; lumCure(X, m); }
    }
  }
  if (sc.rocks) { m.hp = Math.max(0, m.hp - rockDamage(X, m)); afterHpLoss(X, m); } // H1b
}

// 033: Lum Berry cures a major status the moment the model sets it (the game cures after the move's effects and in the
// end-of-turn pass after Yawn: battle_controller_player.c:3745, :1683/:1701) and is used up. Confusion and side-effect
// statuses are not modelled, so those uses of the berry are not foreseen.
// 034: the Choice items' hold effects (battle_lib.c:2307); each locks its holder to the first move it uses.
const CHOICE_EFFECTS = new Set(['HOLD_EFFECT_CHOICE_ATK', 'HOLD_EFFECT_CHOICE_SPATK', 'HOLD_EFFECT_CHOICE_SPEED']);

function lumCure(X, m) {
  if (X.opts.lum === false || !m.status || !m.item || holdEffect(X, m.item) !== 'HOLD_EFFECT_STATUS_RESTORE') return;
  m.status = ''; m.slp = 0; m.tox = 0; m.item = '';
}

const statusImmune = (X, t, status, S = null) => {
  const info = staticInfo(X, t);
  const types = info.types;
  const a = info.ability;
  if (S && a === 'ABILITY_LEAF_GUARD' && wxOn(X) && wxNow(X, S) === 'sun') return true; // 040 W17
  if (status === 'slp') return a === 'ABILITY_INSOMNIA' || a === 'ABILITY_VITAL_SPIRIT';
  if (status === 'par') return a === 'ABILITY_LIMBER';
  if (status === 'psn' || status === 'tox') return a === 'ABILITY_IMMUNITY' || types.includes('Poison') || types.includes('Steel');
  if (status === 'brn') return a === 'ABILITY_WATER_VEIL' || types.includes('Fire');
  return false;
};

// One branch = {p, S}. Returns the branches after `side` uses `act`.
function doMove(X, br, side, act, foeAct, foeMovesLater) {
  const S = br.S;
  const u = activeOf(S, side), t = activeOf(S, 1 - side);
  if (!u || u.hp <= 0) return [br];
  if (u.recharge) { u.recharge = false; return [br]; }
  const rec = act.rec;
  if (!rec) return [br];
  // pre-move status checks
  const pre = [];
  if (u.status === 'slp') {
    u.slp -= staticInfo(X, u).ability === 'ABILITY_EARLY_BIRD' ? 2 : 1;
    if (u.slp > 0) { u.lastMoveOk = false; return [br]; }
    u.status = ''; u.slp = 0;
    if (u.flinched) { flinchStop(X, S, side, u); return [br]; } // 030: the game checks flinch after sleep
    pre.push(br);
  } else if (u.status === 'frz') {
    const thaw = { p: br.p * 0.2, S: cloneState(S) };
    activeOf(thaw.S, side).status = '';
    br.p *= 0.8;
    return [br, ...doMove(X, thaw, side, act, foeAct, foeMovesLater)];
  } else if (u.flinched) { // 030: after sleep and freeze, before paralysis (the game's status-check order)
    flinchStop(X, S, side, u);
    return [br];
  } else if (u.status === 'par') {
    const moves = { p: br.p * 0.75, S: cloneState(S) };
    br.p *= 0.25;
    u.lastMoveOk = false;
    pre.push(moves);
    return [br, ...pre.flatMap((b) => execMove(X, b, side, act, foeAct, foeMovesLater))];
  } else {
    pre.push(br);
  }
  return pre.flatMap((b) => execMove(X, b, side, act, foeAct, foeMovesLater));
}

function execMove(X, br, side, act, foeAct, foeMovesLater) {
  const S = br.S;
  const u = activeOf(S, side), t = activeOf(S, 1 - side);
  const rec = act.rec;
  const e = eff(rec);
  if (act.slot >= 0 && u.pp[act.slot] > 0) {
    const pressure = t && t.hp > 0 && staticInfo(X, t).ability === 'ABILITY_PRESSURE';
    u.pp[act.slot] = Math.max(0, u.pp[act.slot] - (pressure ? 2 : 1));
  }
  u.lastMoveId = act.id;
  u.lastMoveOk = true;
  // 034: a Choice holder is locked to an announced move (a miss or a failure counts; sleep, freeze, flinch and full
  // paralysis return before this point; Struggle, slot -1, never locks)
  if (X.opts.choiceLock !== false && act.slot >= 0 && u.item && CHOICE_EFFECTS.has(holdEffect(X, u.item))) u.choiceSlot = act.slot;
  // 035: a Metronome holder's count: +1 (at most 10) on the same move as last time, else 0 and the move remembered
  const met = X.opts.metronome !== false && u.item && holdEffect(X, u.item) === 'HOLD_EFFECT_BOOST_REPEATED';
  if (met) { u.metCount = u.metMove === act.id ? Math.min(10, u.metCount + 1) : 0; u.metMove = act.id; }
  const wasProtecting = u.protectOk;
  if (e !== 'PROTECT') u.protectOk = 1;
  // charge turn
  const sunNow = wxOn(X) ? wxNow(X, S) === 'sun' : S.weather === 'sun'; // 040: Cloud Nine suppresses the skip (W7)
  if (CHARGE_EFFECTS.has(e) && u.charging !== act.slot && !(e === 'SKIP_CHARGE_TURN_IN_SUN' && sunNow)) {
    u.charging = act.slot;
    return [br];
  }
  u.charging = -1;
  // 030: Fake Out works only on its user's first turn out (battle_lib.c:3558). Showdown counts activeTurns at the start of
  // each turn (a lead's first decision reads 1; a replacement reads 0 or 1), and endOfTurn here adds 1: more than 1 = a later turn.
  if (e === 'ALWAYS_FLINCH_FIRST_TURN_ONLY' && X.opts.flinch && u.activeTurns > 1) { u.lastMoveOk = false; return [br]; }
  // 036: the target already used its move this turn (we move second against a move), for Zoom Lens
  const targetMoved = !foeMovesLater && foeAct && foeAct.kind === 'move';
  if (rec.category === 'CLASS_STATUS') return statusMove(X, br, side, act, e, wasProtecting, foeMovesLater, targetMoved);
  if (!t || t.hp <= 0) { u.lastMoveOk = false; return [br]; }
  if (t.protecting && rec.flags.includes('MOVE_FLAG_CAN_PROTECT')) { u.lastMoveOk = false; return [br]; }
  // 041 L5 (effect_script_0008.s:4-5): Dream Eater fails unless the target is asleep when it executes (knob off: plain damage)
  if (e === 'RECOVER_DAMAGE_SLEEP' && dhOn(X) && t.status !== 'slp') { u.lastMoveOk = false; return [br]; }
  if (e === 'HIT_FIRST_IF_TARGET_ATTACKING' && !(foeMovesLater && foeAct.kind === 'move' && foeAct.rec && foeAct.rec.category !== 'CLASS_STATUS')) {
    u.lastMoveOk = false; return [br];
  }
  let outcomes;
  if (e === 'COUNTER' || e === 'MIRROR_COAT') {
    const taken = S.taken[side][e === 'COUNTER' ? 'phys' : 'spec'];
    if (!taken) { u.lastMoveOk = false; return [br]; }
    outcomes = [{ p: 1, dmg: Math.min(t.hp, taken * 2) }];
  } else {
    outcomes = damageOutcomes(X, S, u, t, rec);
  }
  if (!outcomes) { // an immunity: no effect
    u.lastMoveOk = false;
    if (met && u.metCount > 0) u.metCount--; // 035: the game takes back this turn's rise (battle_lib.c:6181)
    return selfKO(X, br, side, e);
  }
  const hc = hitChance(X, S, u, t, rec, targetMoved);
  const out = [];
  if (hc < 1) {
    const miss = { p: br.p * (1 - hc), S: cloneState(S) };
    activeOf(miss.S, side).lastMoveOk = false;
    if (met && activeOf(miss.S, side).metCount > 0) activeOf(miss.S, side).metCount--; // 035: a miss takes back the rise
    out.push(...selfKO(X, miss, side, e));
  }
  outcomes.forEach((o, i) => {
    const last = i === outcomes.length - 1;
    const b = last ? { p: br.p * hc * o.p, S } : { p: br.p * hc * o.p, S: cloneState(S) };
    applyHit(X, b.S, side, rec, e, o.dmg, o.berry);
    const pf = o.dmg > 0 ? flinchChance(X, b.S, side, rec, e, foeMovesLater) : 0; // 030
    if (pf > 0) {
      if (pf < 1) out.push(...selfKO(X, { p: b.p * (1 - pf), S: cloneState(b.S) }, side, e));
      b.p *= pf;
      activeOf(b.S, 1 - side).flinched = true;
    }
    out.push(...selfKO(X, b, side, e));
  });
  return out;
}

function selfKO(X, br, side, e) {
  if (e === 'HALVE_DEFENSE') { const u = activeOf(br.S, side); u.hp = 0; } // Explosion / Self-Destruct
  return [br];
}

function applyHit(X, S, side, rec, e, dmgIn, berry = false) {
  const u = activeOf(S, side), t = activeOf(S, 1 - side);
  if (berry) t.item = ''; // 029: the resist berry halved this hit (damageOutcomes) and is used up
  let dmg = Math.min(dmgIn, t.hp);
  if (dmg >= t.hp && t.hp === t.maxhp && t.item && itemConst(X, t.item) === 'ITEM_FOCUS_SASH') { dmg = t.hp - 1; t.item = ''; }
  t.hp -= dmg;
  S.taken[1 - side][rec.category === 'CLASS_PHYSICAL' ? 'phys' : 'spec'] += dmg;
  S.moveHit[1 - side] = rec.id; // battleCtx->moveHit[defender] (opponent.mjs processLog)
  S.moveHitBattler[1 - side] = side;
  S.moveHit[side] = 0;
  afterHpLoss(X, t);
  const ua = staticInfo(X, u).ability;
  if (RECOIL[e] && dmg > 0 && ua !== 'ABILITY_ROCK_HEAD' && ua !== 'ABILITY_MAGIC_GUARD') {
    u.hp = Math.max(0, u.hp - Math.max(1, Math.floor(dmg / RECOIL[e])));
  }
  if (e === 'RECOVER_HALF_DAMAGE_DEALT' && dmg > 0) {
    let heal = Math.max(1, Math.floor(dmg / 2));
    // 037: Big Root, heal x(100 + param)/100 rounded down after the halving (subscript_drain_half_damage_dealt.s; param 30)
    if (u.item && X.opts.bigRoot !== false && holdEffect(X, u.item) === 'HOLD_EFFECT_LEECH_BOOST') {
      heal = Math.floor((heal * (100 + itemParam(X, u.item))) / 100);
    }
    u.hp = Math.min(u.maxhp, u.hp + heal);
  }
  // 041 L5 (subscript_dream_eater.s:6-13): half the damage dealt (capped at the target's HP), minimum 1, then Big Root
  if (e === 'RECOVER_DAMAGE_SLEEP' && dhOn(X) && dmg > 0) u.hp = Math.min(u.maxhp, u.hp + bigRootHeal(X, u, Math.max(1, Math.floor(dmg / 2))));
  if (dmg > 0 && u.item && holdEffect(X, u.item) === 'HOLD_EFFECT_HP_DRAIN_ON_ATK' && ua !== 'ABILITY_MAGIC_GUARD') {
    u.hp = Math.max(0, u.hp - Math.max(1, Math.floor(u.maxhp / 10)));
  }
  // 028: Shell Bell heals the holder by the HP the target lost / the item's param (8), at least 1, while the holder is below
  // max HP and still standing (battle_controller_player.c AFTER_MOVE_HIT_STATE_SHELL_BELL :4738; BattleSystem_Divide
  // battle_lib.c:3599); on by default, off for the reference arm `expectimax2-v4?shellBell=0` (gauntlet.mjs).
  if (X.opts.shellBell !== false && dmg > 0 && u.item && u.hp > 0 && u.hp < u.maxhp
      && holdEffect(X, u.item) === 'HOLD_EFFECT_HP_RESTORE_ON_DMG') {
    u.hp = Math.min(u.maxhp, u.hp + Math.max(1, Math.floor(dmg / (itemParam(X, u.item) || 8))));
  }
  if (USER_DROPS_ON_HIT[e]) addBoosts(u, USER_DROPS_ON_HIT[e]);
  if (e === 'RECHARGE_AFTER' && t.hp > 0) u.recharge = true;
  afterHpLoss(X, u);
}

function statusMove(X, br, side, act, e, protectOk, foeMovesLater, targetMoved = false) {
  const S = br.S;
  const u = activeOf(S, side), t = activeOf(S, 1 - side);
  const rec = act.rec;
  if (e === 'PROTECT') {
    if (!foeMovesLater) { u.protectOk = 1; u.lastMoveOk = false; return [br]; }
    const ok = { p: br.p * protectOk, S: cloneState(S) };
    const m = activeOf(ok.S, side);
    m.protecting = true; m.protectOk = protectOk * 0.5;
    br.p *= 1 - protectOk;
    u.protectOk = 1; u.lastMoveOk = false;
    return protectOk >= 1 ? [ok] : [ok, br];
  }
  if (SELF_BOOSTS[e]) { addBoosts(u, SELF_BOOSTS[e]); return [br]; }
  if (e === 'MAX_ATK_LOSE_HALF_MAX_HP') {
    if (u.hp > Math.floor(u.maxhp / 2)) { u.hp -= Math.floor(u.maxhp / 2); u.boosts.atk = 6; }
    return [br];
  }
  if (e === 'HEAL_HALF_MORE_IN_SUN' && wxOn(X)) { // 040 W14 (battle_script.c:5966-5978): 2/3 in sun, 1/4 in other weather
    const w = wxNow(X, S);
    const heal = w === 'sun' ? Math.max(1, Math.floor(u.maxhp * 20 / 30)) : w ? Math.max(1, Math.floor(u.maxhp / 4)) : Math.floor(u.maxhp / 2);
    u.hp = Math.min(u.maxhp, u.hp + heal); return [br];
  }
  if (HEAL_HALF.has(e)) { u.hp = Math.min(u.maxhp, u.hp + Math.floor(u.maxhp / 2)); return [br]; }
  if (e === 'REST') {
    if (u.hp < u.maxhp && staticInfo(X, u).ability !== 'ABILITY_INSOMNIA') { u.hp = u.maxhp; u.status = 'slp'; u.slp = 3; u.tox = 0; lumCure(X, u); }
    return [br];
  }
  // 040: Light Clay (HOLD_EFFECT_EXTEND_SCREENS, param 3) makes a screen last 8 turns (knob on)
  const clay = wxOn(X) && u.item && holdEffect(X, u.item) === 'HOLD_EFFECT_EXTEND_SCREENS' ? itemParam(X, u.item) : 0;
  if (e === 'SET_REFLECT') { if (!S.sides[side].sc.reflect) S.sides[side].sc.reflect = 5 + clay; return [br]; }
  if (e === 'SET_LIGHT_SCREEN') { if (!S.sides[side].sc.lightscreen) S.sides[side].sc.lightscreen = 5 + clay; return [br]; }
  if (WEATHER_MOVES[e] && wxOn(X)) { if (!setWeatherByMove(X, S, u, WEATHER_MOVES[e])) u.lastMoveOk = false; return [br]; } // 040
  if (dhOn(X)) { // 041 (research R1)
    if (e === 'STATUS_LEECH_SEED') return leechSeed(X, br, side, rec, targetMoved);
    if (e === 'GROUND_TRAP_USER_CONTINUOUS_HEAL') { if (u.rooted) u.lastMoveOk = false; else u.rooted = true; return [br]; } // L2b
    if (e === 'RESTORE_HP_EVERY_TURN') { if (u.ring) u.lastMoveOk = false; else u.ring = true; return [br]; } // L3
    if (e === 'HEAL_IN_3_TURNS') { const sc = S.sides[side].sc; if (sc.wish) u.lastMoveOk = false; else sc.wish = 2; return [br]; } // L4
  }
  if (hzOn(X) && (e === 'STEALTH_ROCK' || e === 'TOXIC_SPIKES')) { // 042 H1a, H2a: the opponent's side; no target, Protect or accuracy
    const fsc = S.sides[1 - side].sc;
    if (e === 'STEALTH_ROCK') { if (fsc.rocks) u.lastMoveOk = false; else fsc.rocks = true; }
    else if ((fsc.tspikes ?? 0) >= 2) u.lastMoveOk = false;
    else fsc.tspikes = (fsc.tspikes ?? 0) + 1;
    return [br];
  }
  const targeted = FOE_DROPS[e] || STATUS_OF[e] || e === 'STATUS_SLEEP_NEXT_TURN';
  if (!targeted) return [br]; // unmodelled status move: no effect (conservative)
  if (!t || t.hp <= 0) { u.lastMoveOk = false; return [br]; }
  if (t.protecting && rec.flags.includes('MOVE_FLAG_CAN_PROTECT')) { u.lastMoveOk = false; return [br]; }
  const status = STATUS_OF[e];
  if (status || e === 'STATUS_SLEEP_NEXT_TURN') {
    if (t.status || (status && statusImmune(X, t, status, S)) || (e === 'STATUS_SLEEP_NEXT_TURN' && (t.yawn || statusImmune(X, t, 'slp', S)))) {
      u.lastMoveOk = false; return [br];
    }
    // Thunder Wave and other Electric status moves do not affect Ground types (type chart).
    if (rec.type === 'TYPE_ELECTRIC' && staticInfo(X, t).types.includes('Ground')) { u.lastMoveOk = false; return [br]; }
  }
  const hc = hitChance(X, S, u, t, rec, targetMoved);
  const hitBr = hc < 1 ? { p: br.p * hc, S: cloneState(S) } : br;
  const tt = activeOf(hitBr.S, 1 - side);
  if (FOE_DROPS[e]) addBoosts(tt, FOE_DROPS[e]);
  else if (e === 'STATUS_SLEEP_NEXT_TURN') tt.yawn = 2;
  else {
    tt.status = status;
    if (status === 'slp') tt.slp = 3;
    if (status === 'tox') tt.tox = 0;
    lumCure(X, tt); // 033
  }
  if (hc >= 1) return [hitBr];
  br.p *= 1 - hc;
  u.lastMoveOk = false;
  return [hitBr, br];
}

// 041 L1a (subscript_leech_seed_start.s:5-11): fails with no target, through Protect, on a Grass type or one already seeded;
// accuracy 90 otherwise.
function leechSeed(X, br, side, rec, targetMoved) {
  const S = br.S;
  const u = activeOf(S, side), t = activeOf(S, 1 - side);
  if (!t || t.hp <= 0 || t.seeded || staticInfo(X, t).types.includes('Grass')
      || (t.protecting && rec.flags.includes('MOVE_FLAG_CAN_PROTECT'))) { u.lastMoveOk = false; return [br]; }
  const hc = hitChance(X, S, u, t, rec, targetMoved);
  const hitBr = hc < 1 ? { p: br.p * hc, S: cloneState(S) } : br;
  activeOf(hitBr.S, 1 - side).seeded = true;
  if (hc >= 1) return [hitBr];
  br.p *= 1 - hc;
  u.lastMoveOk = false;
  return [hitBr, br];
}

function endOfTurn(X, S) {
  // 040 W4 (battle_controller_player.c:1113-1211): the weather step comes before the per-Pokemon residuals. A timed weather
  // counts down; at 0 it ends, and that turn has no weather damage or weather-ability effect. Knob off: today's reading
  // (the live weather, never ending).
  // 041 L4/L6 (battle_controller_player.c:1085-1101): Wish, in the field step before the weather; it heals the Pokemon in the
  // position when it lands, half of that Pokemon's max HP (minimum 1), if its HP is above 0; no Big Root
  const dh = dhOn(X);
  if (dh) {
    for (const side of [0, 1]) {
      const sc = S.sides[side].sc;
      if (sc.wish && --sc.wish === 0) {
        const m = activeOf(S, side);
        if (m && m.hp > 0) m.hp = Math.min(m.maxhp, m.hp + Math.max(1, Math.floor(m.maxhp / 2)));
      }
    }
  }
  let wNow = S.weather;
  const wx = wxOn(X);
  if (wx) {
    if (S.weather && S.weatherTurns > 0 && --S.weatherTurns === 0) { S.weather = ''; S.wxDirty = true; }
    wNow = wxNow(X, S);
  }
  for (const side of [0, 1]) {
    const m = activeOf(S, side);
    if (!m || m.hp <= 0) continue;
    const info = staticInfo(X, m);
    const magicGuard = info.ability === 'ABILITY_MAGIC_GUARD';
    if (!magicGuard) {
      if (wNow === 'sand' && !info.types.some((x) => x === 'Rock' || x === 'Ground' || x === 'Steel') && info.ability !== 'ABILITY_SAND_VEIL') {
        m.hp = Math.max(0, m.hp - Math.max(1, Math.floor(m.maxhp / 16)));
      }
      if (wNow === 'hail' && !info.types.includes('Ice') && info.ability !== 'ABILITY_ICE_BODY' && !(wx && info.ability === 'ABILITY_SNOW_CLOAK')) {
        m.hp = Math.max(0, m.hp - Math.max(1, Math.floor(m.maxhp / 16)));
      }
    }
    // 040 W17 (battle_script.c:5588-5624): the weather abilities' residuals, in the weather step (before Leftovers)
    if (wx && m.hp > 0 && wNow) {
      const a = info.ability;
      const gain = (d) => { if (m.hp < m.maxhp) m.hp = Math.min(m.maxhp, m.hp + Math.max(1, Math.floor(m.maxhp / d))); };
      const lose = (d) => { if (!magicGuard) m.hp = Math.max(0, m.hp - Math.max(1, Math.floor(m.maxhp / d))); };
      if (a === 'ABILITY_ICE_BODY' && wNow === 'hail') gain(16);
      else if (a === 'ABILITY_RAIN_DISH' && wNow === 'rain') gain(16);
      else if (a === 'ABILITY_DRY_SKIN' && wNow === 'rain') gain(8);
      else if (a === 'ABILITY_DRY_SKIN' && wNow === 'sun') lose(8);
      else if (a === 'ABILITY_SOLAR_POWER' && wNow === 'sun') lose(8);
    }
    // 041 L2a/L3/L6 (battle_controller_player.c:1311-1349): Ingrain, then Aqua Ring, 1/16 (minimum 1) with Big Root, skipped
    // at full HP; before Leftovers
    if (dh && m.hp > 0) {
      for (const on of [m.rooted, m.ring]) {
        if (on && m.hp < m.maxhp) m.hp = Math.min(m.maxhp, m.hp + bigRootHeal(X, m, Math.max(1, Math.floor(m.maxhp / 16))));
      }
    }
    if (m.hp > 0 && m.item && holdEffect(X, m.item) === 'HOLD_EFFECT_HP_RESTORE_GRADUAL') m.hp = Math.min(m.maxhp, m.hp + Math.max(1, Math.floor(m.maxhp / 16)));
    // 036: Black Sludge: a Poison type below full HP heals 1/16; any other type loses 1/8 unless Magic Guard (battle_lib.c:4939)
    if (m.hp > 0 && m.item && X.opts.blackSludge !== false && holdEffect(X, m.item) === 'HOLD_EFFECT_HP_RESTORE_PSN_TYPE') {
      if (info.types.includes('Poison')) { if (m.hp < m.maxhp) m.hp = Math.min(m.maxhp, m.hp + Math.max(1, Math.floor(m.maxhp / 16))); }
      else if (!magicGuard) m.hp = Math.max(0, m.hp - Math.max(1, Math.floor(m.maxhp / 8)));
    }
    // 041 L1b-L1e (battle_controller_player.c:1379-1383; subscript_leech_seed_effect.s): after Leftovers / Black Sludge, before
    // poison and burn. max(1, maxHP/8) capped at the seeded Pokemon's HP goes to the Pokemon in the seeder's position (Big Root
    // on that Pokemon's heal); skipped if that Pokemon has 0 HP or the seeded has Magic Guard; Liquid Ooze on the seeded: the
    // recipient loses the (boosted) amount instead, unless it has Magic Guard.
    if (dh && m.seeded && m.hp > 0 && !magicGuard) {
      const r = activeOf(S, 1 - side);
      if (r && r.hp > 0) {
        const amt = Math.min(m.hp, Math.max(1, Math.floor(m.maxhp / 8)));
        m.hp -= amt;
        const heal = bigRootHeal(X, r, amt);
        if (info.ability === 'ABILITY_LIQUID_OOZE') {
          if (staticInfo(X, r).ability !== 'ABILITY_MAGIC_GUARD') { r.hp = Math.max(0, r.hp - heal); afterHpLoss(X, r); }
        } else r.hp = Math.min(r.maxhp, r.hp + heal);
      }
    }
    if (m.hp > 0 && !magicGuard) {
      if (m.status === 'brn') m.hp = Math.max(0, m.hp - Math.max(1, Math.floor(m.maxhp / (info.ability === 'ABILITY_HEATPROOF' ? 16 : 8))));
      else if (m.status === 'psn' && info.ability !== 'ABILITY_POISON_HEAL') m.hp = Math.max(0, m.hp - Math.max(1, Math.floor(m.maxhp / 8)));
      else if (m.status === 'tox' && info.ability !== 'ABILITY_POISON_HEAL') {
        m.tox = Math.min(15, m.tox + 1);
        m.hp = Math.max(0, m.hp - Math.max(1, Math.floor(m.maxhp * m.tox / 16)));
      }
    }
    afterHpLoss(X, m);
    if (m.yawn) {
      m.yawn--;
      if (m.yawn === 0 && !m.status && m.hp > 0 && !(wx && info.ability === 'ABILITY_LEAF_GUARD' && wNow === 'sun')) { m.status = 'slp'; m.slp = 3; lumCure(X, m); } // 040: Leaf Guard (subscript_yawn.s:9)
    }
    m.protecting = false;
    m.flinched = false; // 030: flinch lasts the turn (battle_lib.c:2234)
    m.activeTurns++;
  }
  for (const sd of S.sides) {
    if (sd.sc.reflect) sd.sc.reflect--;
    if (sd.sc.lightscreen) sd.sc.lightscreen--;
  }
  S.turn++;
  S.taken = [{ phys: 0, spec: 0 }, { phys: 0, spec: 0 }];
}

const priorityOf = (act) => (act.kind === 'move' && act.rec ? act.rec.priority : 0);

// 017: `speedOf` is a lazy thunk for speedInfo(X, S) that the callers share across every (action, opponent action)
// pair on the same S (S is never written here: S0 is the clone), so the state's turn-order facts are looked up once.
function resolveTurn(X, S, pa, oa, speedOf = () => speedInfo(X, S)) {
  STATS.turns++;
  const S0 = cloneState(S);
  if (pa.kind === 'switch') doSwitch(X, S0, 0, pa.idx);
  if (oa.kind === 'switch') doSwitch(X, S0, 1, oa.idx);
  if (oa.kind === 'item') {
    const m = activeOf(S0, 1);
    m.hp = m.maxhp; m.status = ''; m.slp = 0; m.tox = 0;
    S0.items = { ...oa.items, trainerItems: oa.items.trainerItems.slice() };
    S0.moveHit[1] = 0;
  }
  const movers = [];
  if (pa.kind === 'move') movers.push(0);
  if (oa.kind === 'move') movers.push(1);
  let orders;
  if (movers.length === 2) {
    const p0 = priorityOf(pa), p1 = priorityOf(oa);
    if (p0 !== p1) orders = [[p0 > p1 ? [0, 1] : [1, 0], 1]];
    else {
      const f = speedOf().pFirst; // turn order is fixed at the start of the turn
      orders = f === 1 ? [[[0, 1], 1]] : f === 0 ? [[[1, 0], 1]] : [[[0, 1], 0.5], [[1, 0], 0.5]];
    }
  } else orders = [[movers, 1]];
  const out = [];
  orders.forEach(([ord, po], oi) => {
    let branches = [{ p: po, S: oi === orders.length - 1 ? S0 : cloneState(S0) }];
    ord.forEach((side, k) => {
      const act = side === 0 ? pa : oa;
      const foeAct = side === 0 ? oa : pa;
      const foeMovesLater = k === 0 && ord.length === 2;
      branches = branches.flatMap((b) => {
        // 046 (knob hitClear; off in v1/v2/v4, part of v5): every action ends in MoveEnd, whose ClearFlags clears the actor's
        // move-hit record (battle_controller_player.c:3962-3986, :4389), whatever path the action took (a landed hit, a miss, a
        // status move, a failure, a turn lost to sleep, freeze, paralysis or flinch, a recharge or charge turn). A battler that is
        // not alive takes no action (doMove's first line), as in the game.
        const acts = X.opts.hitClear === true && activeOf(b.S, side)?.hp > 0;
        const res = doMove(X, b, side, act, foeAct, foeMovesLater);
        if (acts) for (const r of res) r.S.moveHit[side] = 0;
        return res;
      });
    });
    for (const b of branches) { endOfTurn(X, b.S); out.push(b); }
  });
  // merge identical end states
  if (!X2_CHECK) return mergeBranches(out);
  const ref = mergeReference(out); // before mergeBranches adds weights into the first branch of each group
  const res = mergeBranches(out);
  X2_CHECK_STATS.mergeChecks++;
  if (res.length !== ref.length) x2Mismatch(`merge length ${res.length} vs ${ref.length}`);
  for (let i = 0; i < res.length; i++) {
    if (res[i] !== ref[i].b || res[i].p !== ref[i].p) x2Mismatch(`merge entry ${i}`);
  }
  return res;
}

// Today's merge (before 038), kept as the control mode's reference. It does not write: it returns each group's first branch and
// the group's weight, summed in branch order exactly as the old code added them into the first branch.
function mergeReference(out) {
  const merged = new Map();
  for (const b of out) {
    if (b.p <= 0) continue;
    const k = signature(b.S);
    const m = merged.get(k);
    if (m) m.p += b.p; else merged.set(k, { b, p: b.p });
  }
  return [...merged.values()];
}

// 038 F: equal full signatures imply equal pre-keys (the turn, each side's active index, and the active mons' HP and status are all
// in signature()), so only branches whose pre-key repeats within this call can merge; the others pass through without building a
// signature. The output order and the order in which weights are summed are today's: first appearance over the live branches.
function preKey(S) {
  let k = `${S.turn}`;
  for (const side of S.sides) {
    const m = side.active >= 0 ? side.mons[side.active] : null;
    k += m ? `|${side.active},${m.hp},${m.status}` : `|${side.active}`;
  }
  return k;
}
function mergeBranches(out) {
  let live = 0, only = null;
  for (const b of out) if (b.p > 0) { live++; only = b; }
  if (live <= 1) return live ? [only] : [];
  const keys = new Array(out.length);
  const count = new Map();
  for (let i = 0; i < out.length; i++) {
    if (out[i].p <= 0) continue;
    const k = preKey(out[i].S);
    keys[i] = k;
    count.set(k, (count.get(k) ?? 0) + 1);
  }
  const res = [];
  const full = new Map();
  for (let i = 0; i < out.length; i++) {
    const b = out[i];
    if (b.p <= 0) continue;
    if (count.get(keys[i]) === 1) { res.push(b); continue; }
    const k = signature(b.S);
    const m = full.get(k);
    if (m) m.p += b.p; else { full.set(k, b); res.push(b); }
  }
  return res;
}
export const _mergeForTest = { mergeBranches, mergeReference, preKey, signature }; // 038 tests

// ---------------------------------------------------------------------------------------------
// Opponent prediction with the game's AI

// Returns [{p, act}] where act = {kind:'move', slot, id, rec} | {kind:'switch', idx} | {kind:'item', items} | {kind:'none'}.
function predictOpponent(X, S, depthTag, K) {
  const key = `${depthTag}|${signature(S)}`;
  const hit = X.pred.get(key);
  if (hit) return hit;
  const o = activeOf(S, 1);
  let res;
  if (!o) res = [{ p: 1, act: { kind: 'none' } }];
  else if (o.hp > 0 && o.recharge) res = [{ p: 1, act: { kind: 'none' } }];
  else if (o.hp > 0 && o.charging >= 0) res = [{ p: 1, act: moveAct(X, o, o.charging) }];
  else if (S === X.root && o.ref.getLockedMove && o.ref.getLockedMove()) {
    const id = o.ref.getLockedMove();
    const slot = o.ref.moveSlots.findIndex((s) => s.id === id);
    res = [{ p: 1, act: slot >= 0 ? moveAct(X, o, slot) : { kind: 'none' } }];
  } else {
    const tv = performance.now();
    const view = viewOf(X, S);
    STATS.viewMs += performance.now() - tv;
    const counts = new Map();
    // 030 (diagnosis, option `crn`): below the root, every state of one decision draws the trainer AI's samples from the same
    // stream (common random numbers), so two sibling states differ in prediction only through the state, not through a reseed.
    const h = X.opts.crn && depthTag !== 'root' ? cheapHash(depthTag) : cheapHash(key);
    for (let k = 0; k < K; k++) {
      const seed = (X.seedBase ^ Math.imul(h, 0x9e3779b1) ^ Math.imul(k + 1, 0x85ebca6b)) >>> 0;
      const ta = performance.now();
      const rng = new AIRng(seed);
      const act = aiDecide(X, S, view, rng);
      STATS.aiMs += performance.now() - ta;
      STATS.aiDraws += rng.draws; // every trainer-AI draw of this sample (015 replay test, FR-003)
      const ak = act.kind === 'move' ? `m${act.slot}` : act.kind === 'switch' ? `s${act.idx}` : act.kind;
      const c = counts.get(ak);
      if (c) c.n++; else counts.set(ak, { n: 1, act });
    }
    res = [...counts.values()].map((c) => ({ p: c.n / K, act: c.act }));
  }
  X.pred.set(key, res);
  return res;
}

function moveAct(X, m, slot) {
  const id = m.ref.moveSlots[slot]?.id;
  return { kind: 'move', slot, id, rec: id ? moveInfo(X.gd, id) : null };
}

function aiDecide(X, S, view, rng) {
  STATS.aiCalls++;
  const { ai, battle } = view;
  const mir = X.mirror;
  const st = {
    battle, aiSide: 'p2', prog: mir.prog, rng,
    knowledge: {
      battlerMoves: X.knowledge.battlerMoves.map((r) => r.slice()),
      battlerAbilities: X.knowledge.battlerAbilities.slice(),
      battlerHeldItems: X.knowledge.battlerHeldItems.slice(),
    },
    speedRand: X.speedRand.slice(),
    moveHit: S.moveHit.slice(), moveHitBattler: S.moveHitBattler.slice(),
    aiSwitchedPartySlot: [6, 6, 6, 6],
    items: { ...S.items, trainerItems: S.items.trainerItems.slice() },
    thinkingMask: mir.thinkingMask,
    ai,
  };
  const side = battle.p2;
  const o = activeOf(S, 1);
  const toIdx = (gameSlot) => {
    const mon = partyOrderOf(battle).p2[gameSlot];
    return side.pokemon.indexOf(mon);
  };
  if (o.hp <= 0) {
    const idx = toIdx(replacementSlot(st, 1));
    return idx >= 0 && S.sides[1].mons[idx].hp > 0 ? { kind: 'switch', idx } : { kind: 'none' };
  }
  st.monSpeedValues = speedValuesNow(ai);
  st.mem = { monSpeedValues: st.monSpeedValues };
  const cmd = pickCommand(st, 1);
  if (cmd.command === 'party') {
    const idx = toIdx(cmd.slot);
    const trapped = S === X.root ? !!X.oppTrapped : false;
    if (!trapped && idx >= 0 && idx !== S.sides[1].active && S.sides[1].mons[idx].hp > 0) return { kind: 'switch', idx };
  } else if (cmd.command === 'item') {
    return { kind: 'item', items: st.items };
  }
  const STRUGGLING_ALL = 0xf; // include/constants/battle.h:137
  if ((checkInvalidMoves(ai, 1, 0, ~0) & STRUGGLING_ALL) === STRUGGLING_ALL) return { kind: 'none' };
  const med = ai.moveEffectsData(1);
  if (med.encoredMove) {
    const slot = ai.moves(1).indexOf(med.encoredMove);
    return slot >= 0 ? moveAct(X, o, slot) : { kind: 'none' };
  }
  const r = trainerAIMain(st, 1);
  let slot = r.slot;
  if (!(o.pp[slot] > 0)) { // the live decide() substitutes the best enabled move
    let best = -1;
    for (let i = 0; i < 4; i++) if (o.pp[i] > 0 && (best < 0 || r.scores[i] > r.scores[best])) best = i;
    slot = best;
  }
  return slot >= 0 ? moveAct(X, o, slot) : { kind: 'none' };
}

// ---------------------------------------------------------------------------------------------
// Leaf evaluation

function frUsable(S) { // TAI:4092 slot rule, TAI:4099-4104 Full Restore only
  const alive = aliveCount(S, 1);
  const it = S.items;
  let n = 0;
  for (let i = 0; i < 4; i++) {
    if (!it.trainerItems[i]) continue;
    if (i === 0 || alive <= it.trainerItemCounts - i + 1) n++;
  }
  return n;
}

function statusPenalty(X, m) {
  switch (m.status) {
    case 'slp': return 0.25;
    case 'frz': return 0.40;
    case 'par': return 0.15;
    case 'brn': return staticInfo(X, m).physical ? 0.30 : 0.15;
    case 'psn': return 0.08;
    case 'tox': return 0.12;
    default: return 0;
  }
}
function boostValue(m) {
  const b = m.boosts;
  const v = 0.10 * Math.max(b.atk, b.spa) + 0.05 * b.spe + 0.04 * (b.def + b.spd) + 0.06 * b.evasion + 0.03 * b.accuracy;
  return v * (m.hp / m.maxhp);
}

// 042 R4 (clarify, owner 2026-12-05): with hazards on `side`, each Pokemon there that has not entered will enter once: its rock
// damage, and its poisoning unless a grounded Poison type that has not entered (and would remove the layers) remains. No weight;
// the retune may add one. Re-entries and Full Restore are not counted ahead. Returns null without hazards, else a function giving
// {hp, pen} for a Pokemon that has not entered (null when the hazards would not touch it).
function pendingHazards(X, S, side) {
  const sc = S.sides[side].sc;
  if (!sc.rocks && !sc.tspikes) return null;
  const absorb = sc.tspikes && S.sides[side].mons.some((o) => o.hp > 0 && !o.entered && staticInfo(X, o).types.includes('Poison')
    && grounded(staticInfo(X, o)) && staticInfo(X, o).ability !== 'ABILITY_MAGIC_GUARD');
  return (m) => {
    const info = staticInfo(X, m);
    if (info.ability === 'ABILITY_MAGIC_GUARD') return null;
    let status = m.status;
    if (sc.tspikes && !absorb && !status && grounded(info)) {
      const st = sc.tspikes >= 2 ? 'tox' : 'psn';
      if (!statusImmune(X, m, st, S)) status = st;
    }
    const hp = sc.rocks ? Math.max(0, m.hp - rockDamage(X, m)) : m.hp;
    if (hp === m.hp && status === m.status) return null;
    return { hp, pen: statusPenalty(X, { ref: m.ref, status }) };
  };
}

// 048 (knob horizonAttack; off in v1/v2/v4, v5 retune R2b): one Pokemon's attack in a horizon step. Its best expected damage
// against t: the model's hit chance (hitChance) times the mean of the model's damage outcomes (damageOutcomes, each capped at t's
// HP), floored. Usable moves: PP left, only the locked slot under a Choice lock, Struggle when nothing has PP. Two-turn moves (a
// charge turn, doMove's CHARGE_EFFECTS without the sun skip in sun; RECHARGE_AFTER's recharge turn) count half per turn; the
// user-KO effect (HALVE_DEFENSE, Explosion / Self-Destruct) counts nothing. Status moves have no damage table and count 0.
function horizonDamage(X, S, u, t, sunNow) {
  const slots = u.choiceSlot >= 0 ? [u.choiceSlot] : u.pp.map((_, i) => i);
  const recs = slots.filter((i) => u.pp[i] > 0).map((i) => moveAct(X, u, i).rec).filter(Boolean);
  if (!u.pp.some((pp) => pp > 0)) recs.push(moveInfo(X.gd, 'struggle'));
  let best = 0;
  for (const rec of recs) {
    const e = eff(rec);
    if (e === 'HALVE_DEFENSE') continue;
    const outs = damageOutcomes(X, S, u, t, rec);
    if (!outs) continue;
    let mean = 0;
    for (const o of outs) mean += o.p * o.dmg;
    let v = mean * hitChance(X, S, u, t, rec);
    if ((CHARGE_EFFECTS.has(e) && !(e === 'SKIP_CHARGE_TURN_IN_SUN' && sunNow)) || e === 'RECHARGE_AFTER') v /= 2;
    if (v > best) best = v;
  }
  return Math.floor(best);
}

// 048: the attack half of a horizon step: the faster active (the player when pFirst >= 0.5, the speed order taken once per leaf)
// hits first; the slower one hits back only if it is still alive.
function horizonAttacks(X, S, playerFirst) {
  const a = activeOf(S, 0), o = activeOf(S, 1);
  if (!a || !o || a.hp <= 0 || o.hp <= 0) return;
  const sunNow = wxOn(X) ? wxNow(X, S) === 'sun' : S.weather === 'sun';
  const [f, g] = playerFirst ? [a, o] : [o, a];
  g.hp = Math.max(0, g.hp - horizonDamage(X, S, f, g, sunNow));
  if (g.hp > 0) f.hp = Math.max(0, f.hp - horizonDamage(X, S, g, f, sunNow));
}

export function leafValue(X, S) {
  STATS.leaves++;
  // 049 (knob matchW; 0 in v1/v2/v4, v5 retune R3a): score the position after the post-KO replacements (the opponent's by the
  // trainer AI's PostKOSwitchIn prediction, then our best counter: replaceFainted, as the second ply does) and add
  // matchW x clamp(race of the two actives, -1, 1). koStop ends a first-ply KO line at the leaf, so without this the model never
  // sees who the trainer sends in (049 diagnosis: Weavile's KO of Lucian's Mr. Mime brings Gallade in). On a copy; the search
  // state is unchanged. The term is added at every leaf (clarify Q1), so KO and non-KO lines are scored alike.
  const mw = X.opts.matchW ?? 0;
  if (mw > 0 && !terminal(S)) {
    S = cloneState(S);
    replaceFainted(X, S);
    S = rollHorizon(X, S); // 047's horizon runs on the position after the replacements; the term reads the final actives
    return leafScore(X, S) + matchTerm(X, S, mw);
  }
  return leafScore(X, rollHorizon(X, S));
}

function matchTerm(X, S, mw) {
  const a = activeOf(S, 0), o = activeOf(S, 1);
  if (!a || a.hp <= 0 || !o || o.hp <= 0) return 0;
  return mw * Math.max(-1, Math.min(1, race(X, S, a, o)));
}

function rollHorizon(X, S) {
  // 047 (knob horizon; 0 in v1/v2/v4, v5 retune R2, method A): score the position after H more end-of-turn steps with no moves,
  // by the model's own decomp-checked endOfTurn (Wish, weather and its damage, Ingrain, Aqua Ring, Leftovers / Black Sludge, Leech
  // Seed, poison, burn, Toxic, Yawn, screen countdowns; battle_controller_player.c:1085-1211 and the 040-042 citations there). It
  // draws no random numbers and works on a copy, so the search state is unchanged; it stops early at a terminal position.
  const H = X.opts.horizon ?? 0;
  if (H > 0 && !terminal(S)) {
    const two = X.opts.horizonAttack === true; // 048: each step also has both actives' attacks
    const playerFirst = two ? speedInfo(X, S).pFirst >= 0.5 : false;
    S = cloneState(S);
    let steps = H;
    if (X.opts.hzCap != null) { // 053: no more steps than the damage race lasts, at least 1
      const a = activeOf(S, 0), o = activeOf(S, 1);
      if (a && a.hp > 0 && o && o.hp > 0) {
        const t = Math.min(koTurns(X, S, a, o), koTurns(X, S, o, a));
        if (Number.isFinite(t)) steps = Math.max(1, Math.min(H, Math.floor(t) + X.opts.hzCap));
      }
    }
    for (let i = 0; i < steps && !terminal(S); i++) {
      if (two) horizonAttacks(X, S, playerFirst);
      if (!terminal(S)) endOfTurn(X, S);
    }
  }
  return S;
}

function leafScore(X, S) {
  const P = PARAMS;
  const myAlive = aliveCount(S, 0), oppAlive = aliveCount(S, 1);
  let v = 0;
  if (oppAlive === 0) v += P.WIN;
  if (myAlive === 0) v -= P.WIN;
  let fr = oppAlive > 0 ? frUsable(S) : 0;
  const oa = activeOf(S, 1);
  const wAlive = X.opts.wAlive ?? P.W_ALIVE;
  const hz = hzOn(X) ? [pendingHazards(X, S, 0), pendingHazards(X, S, 1)] : null; // 042 R4
  for (const m of S.sides[0].mons) {
    if (m.hp <= 0) continue;
    if (hz?.[0] && !m.entered) { const f = hz[0](m); if (f) { if (f.hp > 0) v += wAlive + f.hp / m.maxhp - f.pen; continue; } }
    v += wAlive + m.hp / m.maxhp - statusPenalty(X, m);
  }
  for (const m of S.sides[1].mons) {
    if (m.hp <= 0) continue;
    let frac = m.hp / m.maxhp;
    let pen = statusPenalty(X, m);
    if (hz?.[1] && !m.entered) { const f = hz[1](m); if (f) { if (f.hp <= 0) continue; frac = f.hp / m.maxhp; pen = f.pen; } }
    if (m === oa && fr > 0 && m.hp < Math.trunc(m.maxhp / 4)) { frac = 1; pen = 0; fr--; }
    v -= wAlive + frac - pen;
  }
  v -= (X.opts.wFR ?? P.W_FR) * fr;
  const ma = activeOf(S, 0);
  if (ma && ma.hp > 0) { v += boostValue(ma); if (ma.recharge) v -= 0.1; }
  if (oa && oa.hp > 0) { v -= boostValue(oa); if (oa.recharge) v += 0.1; }
  v += 0.05 * ((S.sides[0].sc.reflect ?? 0) + (S.sides[0].sc.lightscreen ?? 0)) / 5;
  v -= 0.05 * ((S.sides[1].sc.reflect ?? 0) + (S.sides[1].sc.lightscreen ?? 0)) / 5;
  return v;
}

// ---------------------------------------------------------------------------------------------
// Search

function playerMoveActs(X, S) {
  const m = activeOf(S, 0);
  if (!m || m.hp <= 0) return [];
  if (m.recharge) return [{ kind: 'none' }];
  if (m.charging >= 0) return [moveAct(X, m, m.charging)];
  if (m.choiceSlot >= 0) { // 034: locked: that move while it has PP, else Struggle
    return [m.pp[m.choiceSlot] > 0 ? moveAct(X, m, m.choiceSlot) : { kind: 'move', slot: -1, id: 'struggle', rec: moveInfo(X.gd, 'struggle') }];
  }
  const acts = [];
  m.ref.moveSlots.forEach((s, i) => { if (m.pp[i] > 0 && i < 4) acts.push(moveAct(X, m, i)); });
  return acts.length ? acts : [{ kind: 'none' }];
}

// 034 (FR-001a, research R4b): the second ply's options. A locked Choice holder may also switch to each healthy bench member
// (a human player would rather than stay stuck); every other Pokemon keeps moves only, as before.
function ply2Acts(X, S) {
  const acts = playerMoveActs(X, S);
  const m = activeOf(S, 0);
  if (!m || m.hp <= 0 || !(m.choiceSlot >= 0) || (dhOn(X) && m.rooted)) return acts; // 041 L2b: rooted, no switch
  S.sides[0].mons.forEach((b, i) => { if (i !== S.sides[0].active && b.hp > 0) acts.push({ kind: 'switch', idx: i }); });
  return acts;
}

// Best expected damage fraction race: used to pick our replacement inside the search.
function matchupScore(X, S, m) {
  const foe = activeOf(S, 1);
  if (!foe || foe.hp <= 0) return m.hp / m.maxhp;
  const T = cloneState(S);
  T.sides[0].active = m.idx;
  const mm = activeOf(T, 0);
  mm.fresh = true;
  mm.boosts = { atk: 0, def: 0, spa: 0, spd: 0, spe: 0, accuracy: 0, evasion: 0 };
  return race(X, T, mm, activeOf(T, 1));
}

// 049 (factored out of matchupScore, unchanged): the damage race of our `mm` against their `foe` on state T, each side's best
// expected damage fraction per turn over the other's remaining HP fraction (floored at 0.05), dealt minus taken.
// 053: expected turns until u knocks t out with its best damaging move (expected damage x accuracy, PP left); Infinity if none.
function koTurns(X, T, u, t) {
  let bst = 0;
  staticInfo(X, u).moves.forEach((mv, i) => {
    if (!mv.rec || !(u.pp[i] > 0) || mv.rec.category === 'CLASS_STATUS') return;
    const outs = damageOutcomes(X, T, u, t, mv.rec);
    if (!outs) return;
    bst = Math.max(bst, outs.reduce((s, o) => s + o.p * o.dmg, 0) * hitChance(X, T, u, t, mv.rec));
  });
  return bst > 0 ? t.hp / bst : Infinity;
}

function race(X, T, mm, foe) {
  const best = (u, t) => {
    let bst = 0;
    staticInfo(X, u).moves.forEach((mv, i) => {
      if (!mv.rec || !(u.pp[i] > 0)) return;
      const outs = mv.rec.category === 'CLASS_STATUS' ? null : damageOutcomes(X, T, u, t, mv.rec);
      if (!outs) return;
      const e = outs.reduce((s, o) => s + o.p * o.dmg, 0) * hitChance(X, T, u, t, mv.rec);
      bst = Math.max(bst, e / t.maxhp);
    });
    return bst;
  };
  const dealt = best(mm, foe);
  const taken = best(foe, mm);
  return dealt / Math.max(0.05, foe.hp / foe.maxhp) - taken / Math.max(0.05, mm.hp / mm.maxhp);
}

function replaceFainted(X, S) {
  // the opponent's replacement first (the AI's BattleAI_PostKOSwitchIn), then ours.
  const o = activeOf(S, 1);
  if (o && o.hp <= 0 && aliveCount(S, 1) > 0) {
    const pred = predictOpponent(X, S, 'repl', 1);
    const act = pred[0].act;
    if (act.kind === 'switch') doSwitch(X, S, 1, act.idx);
  }
  const m = activeOf(S, 0);
  if (m && m.hp <= 0 && aliveCount(S, 0) > 0) {
    let best = -1, bs = -Infinity;
    for (const c of S.sides[0].mons) {
      if (c.hp <= 0 || c.idx === m.idx) continue;
      const sc = matchupScore(X, S, c);
      if (sc > bs) { bs = sc; best = c.idx; }
    }
    if (best >= 0) doSwitch(X, S, 0, best);
  }
}

const terminal = (S) => aliveCount(S, 0) === 0 || aliveCount(S, 1) === 0;

// Value of a state at the start of a turn (ply 2): max over our moves of E[leaf].
function valuePly2(X, S) {
  if (terminal(S)) return leafValue(X, S);
  X.nodes++;
  replaceFainted(X, S);
  if (terminal(S)) return leafValue(X, S);
  const opp = predictOpponent(X, S, 'p2', X.opts.kPly2 ?? PARAMS.K_PLY2); // 018: per-version budget
  let sp;
  const speedOf = () => (sp ??= speedInfo(X, S)); // 017: once per state
  let best = -Infinity;
  for (const a of ply2Acts(X, S)) {
    let q = 0;
    for (const { p, act } of opp) {
      for (const br of resolveTurn(X, S, a, act, speedOf)) q += p * br.p * leafValue(X, br.S);
    }
    if (q > best) best = q;
  }
  return best;
}

// koStop (v2, HORIZON): a ply-1 branch in which an active member fainted ends the line there.
const activeFainted = (S) => { const a = activeOf(S, 0), o = activeOf(S, 1); return !a || a.hp <= 0 || !o || o.hp <= 0; };
function qValue(X, S, a, opp) {
  let q = 0;
  let sp;
  const speedOf = () => (sp ??= speedInfo(X, S)); // 017: once per state
  const floor = X.opts.floor ?? 0; // 018: branches below this weight are leaf-valued (weight kept)
  for (const { p, act } of opp) {
    for (const br of resolveTurn(X, S, a, act, speedOf)) {
      const w = p * br.p;
      const ko = X.opts.koStop && activeFainted(br.S);
      if (!ko && w < floor) { STATS.floored++; q += w * leafValue(X, br.S); continue; }
      q += w * (ko ? leafValue(X, br.S) : valuePly2(X, br.S));
    }
  }
  return q;
}

function rootState(X) {
  const { battle } = X;
  const sides = battle.sides.map((side, si) => ({
    active: side.active[0] ? side.pokemon.indexOf(side.active[0]) : -1,
    sc: { reflect: side.sideConditions.reflect ? (side.sideConditions.reflect.duration ?? 5) : 0,
      lightscreen: side.sideConditions.lightscreen ? (side.sideConditions.lightscreen.duration ?? 5) : 0,
      ...(dhOn(X) && side.slotConditions?.[0]?.wish ? { wish: side.slotConditions[0].wish.duration ?? 1 } : {}), // 041 L4
      ...(hzOn(X) && side.sideConditions.stealthrock ? { rocks: true } : {}), // 042
      ...(hzOn(X) && side.sideConditions.toxicspikes ? { tspikes: side.sideConditions.toxicspikes.layers ?? 1 } : {}) },
    mons: side.pokemon.map((p, i) => {
      const m = monFromReal(p, si, i);
      if (X.opts.choiceLock === false) m.choiceSlot = -1; // 034: the knob off ignores a live lock too (the player as before 034)
      if (X.opts.metronome === false) { m.metMove = null; m.metCount = 0; } // 035: the knob off: today's player (live count only)
      if (hzOn(X)) m.entered = p.previouslySwitchedIn > 0; // 042: Showdown counts switch-ins, leads included
      if (dhOn(X) && p.isActive) { // 041: the live seed, root and ring
        const v = p.volatiles || {};
        m.seeded = !!v.leechseed; m.rooted = !!v.ingrain; m.ring = !!v.aquaring;
      }
      return m;
    }),
  }));
  return {
    turn: battle.turn, weather: WEATHER[battle.field.weather] ?? '',
    // 040: turns left (0 = permanent, Gen 4 ability weather; Showdown's duration 0 or missing), and whether the model changed
    // the weather in this branch (the signature, the damage key and the shadow field carry weather only then)
    weatherTurns: battle.field.weather ? (battle.field.weatherState?.duration ?? 0) : 0, wxDirty: false,
    sides,
    items: { ...X.items, trainerItems: X.items.trainerItems.slice() },
    moveHit: X.moveHit.slice(), moveHitBattler: X.moveHitBattler.slice(),
    taken: [{ phys: 0, spec: 0 }, { phys: 0, spec: 0 }],
  };
}

/** Builds the decision context. Reads the live battle; never writes it. */
export function makeContext({ gd, battle, side, trainer }, opts = V1_OPTS, name = EXPECTIMAX2) {
  if (side.id !== 'p1') throw new Error('expectimax2: the policy plays p1');
  const ms = mirrorFor(battle, trainer, opts.seedName ?? name); // 018: candidates seed from their base name
  const mirror = ms.mirror;
  // The mirror's adapter lives for the whole battle; a new decision starts here (015, adapter-api.md).
  mirror.ai.beginDecision();
  // Catch the private mirror's AI memory up with the public log (same mapping as the real AI).
  processLog(mirror);
  const real = stateFor(battle);
  const items = real ? real.items : mirror.items; // remaining trainer items are public information
  const X = {
    gd, battle, trainer, mirror,
    seedBase: (ms.seedBase ^ Math.imul(battle.turn + 1, 0x27d4eb2d)) >>> 0,
    knowledge: mirror.knowledge,
    speedRand: (real ? real.speedRand : mirror.speedRand).slice(),
    moveHit: mirror.moveHit.slice(), moveHitBattler: mirror.moveHitBattler.slice(),
    items: { ...items, trainerItems: items.trainerItems.slice() },
    static: new Map(), dmg: new Map(), pred: new Map(), views: new Map(),
    nodes: 0, opts,
  };
  X.oppTrapped = !!battle.p2.activeRequest?.active?.[0]?.trapped; // the opponent's pending request (read only)
  X.root = rootState(X);
  X.rootView = { battle, ai: mirror.ai, key: 'root' };
  return X;
}

/** Scores of every legal action of `request` (exported for tests). */
export function scoreActions(ctx, opts = V1_OPTS, name = EXPECTIMAX2) {
  const { side, request } = ctx;
  const X = makeContext(ctx, opts, name);
  const S = X.root;
  const acts = [];
  if (request.forceSwitch) {
    side.pokemon.forEach((p, i) => { if (!p.isActive && !p.fainted && p.hp > 0) acts.push({ kind: 'switch', idx: i, choice: `switch ${i + 1}` }); });
    const scores = acts.map((a) => {
      const T = cloneState(S);
      doSwitch(X, T, 0, a.idx);
      return valuePly2(X, T);
    });
    return { X, acts, scores };
  }
  const active = request.active[0];
  const mon = side.active[0];
  const aligned = active.moves.length === mon.moveSlots.length;
  active.moves.forEach((m, i) => {
    if (m.disabled) return;
    if (!aligned) { acts.push({ kind: 'move', slot: -1, id: m.id, rec: moveInfo(X.gd, m.id), choice: `move ${i + 1}` }); return; }
    acts.push({ ...moveAct(X, activeOf(S, 0), i), choice: `move ${i + 1}` });
  });
  const switches = [];
  if (!active.trapped) {
    side.pokemon.forEach((p, i) => { if (!p.isActive && !p.fainted && p.hp > 0) switches.push({ kind: 'switch', idx: i, choice: `switch ${i + 1}` }); });
  }
  // Switch beam: only the PARAMS.SWITCH_BEAM best switch targets by the damage-race heuristic are
  // searched (the others are scored -Infinity). Ties keep party order.
  const ranked = switches.map((a) => ({ a, r: matchupScore(X, S, S.sides[0].mons[a.idx]) }))
    .sort((x, y) => y.r - x.r).slice(0, X.opts.beam ?? PARAMS.SWITCH_BEAM).map((x) => x.a); // 018: per-version beam
  const searched = new Set(ranked);
  acts.push(...switches);
  if (acts.length <= 1) return { X, acts, scores: acts.map(() => 0) };
  const opp = X.battle.p2.requestState === 'move' ? predictOpponent(X, S, 'root', X.opts.kRoot ?? PARAMS.K_ROOT) : [{ p: 1, act: { kind: 'none' } }]; // 018: per-version root samples
  const scores = acts.map((a) => (a.kind === 'switch' && !searched.has(a) ? -Infinity : qValue(X, S, a, opp)));
  return { X, acts, scores, opp };
}

/** 023 Shift: values of staying and of each bench switch once the announced foe (p2 party index
 * `foeIdx`) is on the field, by the forced-switch branch's valuation (`valuePly2` on the cloned root).
 * Our member is placed first, then the foe (the game's entry order), so the foe's Intimidate hits our
 * incoming member in the model; our member's Intimidate on the new foe is not modelled (doSwitch only
 * hits a standing foe). The search's model of later turns is unchanged: the rule is answered here, not
 * modelled inside the lookahead (spec clarification 1). Samples: kPly2 per valuation, seeded statelessly
 * per state signature, so no other decision's draws move. Exported for sim/test/shift.test.mjs. */
export function scoreShift(ctx, opts, name, foeIdx) {
  const X = makeContext(ctx, opts, name);
  const S = X.root;
  const stayT = cloneState(S);
  doSwitch(X, stayT, 1, foeIdx);
  const stay = valuePly2(X, stayT);
  const candidates = [];
  ctx.side.pokemon.forEach((p, i) => {
    if (p.isActive || p.fainted || p.hp <= 0) return;
    const T = cloneState(S);
    doSwitch(X, T, 0, i);
    doSwitch(X, T, 1, foeIdx);
    candidates.push({ idx: i, v: valuePly2(X, T) });
  });
  return { X, stay, candidates };
}

// Internals exported for sim/test/expectimax2.test.mjs (read-only use).
export const _internal = { race, replaceFainted, horizonDamage, hitChance, endOfTurn, playerMoveActs, ply2Acts, leafValue, speedInfo, damageTable, cloneState, viewOf, aiDecide, predictOpponent, resolveTurn, signature, shadowBattle, doSwitch, valuePly2, rootState, applyHit, damageOutcomes, flinchChance, moveAct };

/** A player policy object for one version: `name` also seeds its private AI sample streams. */
export function makeExpectimax2(name, opts) {
  return {
    name,
    choose(ctx) {
      const { request } = ctx;
      if (!request || request.wait || request.teamPreview) return 'default';
      if (!request.forceSwitch && !request.active?.[0]) return 'default';
      const t0 = performance.now();
      const { acts, scores } = scoreActions(ctx, opts, name);
      STATS.decisions++;
      STATS.ms += performance.now() - t0;
      if (!acts.length) return 'default';
      let bi = 0;
      for (let i = 1; i < scores.length; i++) if (scores[i] > scores[bi]) bi = i;
      return acts[bi].choice;
    },
    // 023 Shift: switch when the best bench value strictly beats staying (ties stay, party order).
    shiftChoice(ctx, incoming) {
      const foeIdx = ctx.battle.sides[1].pokemon.indexOf(incoming);
      if (foeIdx < 0) return { choice: null, reason: 'unknown foe' };
      const t0 = performance.now();
      const { stay, candidates } = scoreShift(ctx, opts, name, foeIdx);
      STATS.decisions++;
      STATS.ms += performance.now() - t0;
      let best = null;
      for (const c of candidates) if (!best || c.v > best.v) best = c;
      const who = (i) => ctx.side.pokemon[i].species.name;
      if (best && best.v > stay) {
        return { choice: `switch ${best.idx + 1}`, reason: `stay ${stay.toFixed(3)} < ${who(best.idx)} ${best.v.toFixed(3)} vs ${incoming.species.name}` };
      }
      return { choice: null, reason: `stay ${stay.toFixed(3)} >= best switch ${best ? best.v.toFixed(3) : 'none'} vs ${incoming.species.name}` };
    },
  };
}

export const expectimax2 = makeExpectimax2(EXPECTIMAX2, V1_OPTS); // kept for recorded results
export const expectimax2v2 = makeExpectimax2(EXPECTIMAX2_V2, V2_OPTS); // the default strong player (the reference for v4)
export const expectimax2v4 = makeExpectimax2(EXPECTIMAX2_V4, V4_OPTS); // 018: the cheaper player, validated reference-first
export const expectimax2v5 = makeExpectimax2(EXPECTIMAX2_V5, V5_OPTS); // 050: the v5 retune, a named player (v4 stays the default)
