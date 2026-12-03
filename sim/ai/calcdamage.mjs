// T043: the trainer AI's damage estimator.
//
// Ports, from pokeplatinum/src/battle/trainer_ai/trainer_ai.c (TAI below, @ c248fb3f):
//   TAI:31-45     sNoDamageCalcMoveEffects            -> NO_DAMAGE_CALC_EFFECTS (parsed from the C)
//   TAI:48-60     sAltPowerMoveEffects                -> ALT_POWER_EFFECTS      (parsed from the C)
//   TAI:236-241   TrainerAI_Init damage rolls         -> drawMoveDamageRolls()
//   TAI:2799-2849 TrainerAI_CalcAllDamage             -> calcAllDamage()
//   TAI:2868-3112 TrainerAI_CalcDamage                -> calcDamage()
//   TAI:3127-3247 TrainerAI_MoveType                  -> moveType()
//   TAI:3560-3598 AI_HasSuperEffectiveMove (singles)  -> hasSuperEffectiveMove()
// over sim/damage.mjs (T037), which ports BattleSystem_CalcMoveDamage (battle_lib.c:6601-7079)
// and BattleSystem_ApplyTypeChart (battle_lib.c:2560-2679). Since feature 016 the CalcMoveDamage + ApplyTypeChart
// part of TrainerAI_CalcDamage (TAI:3081-3103) and the type-chart plan are memoised per decision in the adapter
// (`ai.preVariance`, `ai.typeChartPlan`), shared by the K samples on one state; the variance step stays here.
//
// The AI path differs from a real hit (sim/damage.mjs header): critical multiplier 1, NO
// BattleScript_CalcMoveDamage post-multipliers (Life Orb, Metronome, Me First), the type chart
// applied straight after CalcMoveDamage, then `BattleSystem_Divide(damage * variance, 100)`
// (TAI:3109) instead of BattleSystem_CalcDamageVariance.
//
// Every function takes `env` = { ai, rand, mem }:
//   ai   - the adapter (sim/ai/adapter.mjs); ai.defender is AI_CONTEXT.defender.
//   rand - BattleSystem_RandNext (u16). Drawn only by Psywave (TAI:3015) and Magnitude (TAI:3030).
//   mem  - AI_CONTEXT memory: moveDamageRolls[4] (ai_context.h:24), and monSpeedValues[4]
//          (battleCtx->monSpeedValues, battle_context.h:259, u32), which is NOT AI memory: the game
//          writes it as a side effect of every BattleSystem_CompareBattlerSpeed call
//          (battle_lib.c:1372-1373: the AI's IfSpeedCompareEqualTo and the engine's turn ordering).
//          Only Gyro Ball reads it (TAI:2996). The caller must keep it current.
// A ctx from interp.mjs's makeCtx satisfies `env` directly.
import { readFileSync } from 'node:fs';
import { WEIGHT_TO_POWER, frustrationPower, gyroBallPower, returnPower, speciesWeightHg, weightTierPower } from '../variable_power.mjs';
import { join } from 'node:path';
import { DECOMP_ROOT, hoisted, readList } from './constants.mjs';
import { replayTypeChart, battleDivide, MOVE_STATUS, ENUMS } from '../damage.mjs';

const TAI_PATH = 'src/battle/trainer_ai/trainer_ai.c';
const taiLines = readFileSync(join(DECOMP_ROOT, TAI_PATH), 'utf8').split('\n');
const idiv = (a, b) => Math.trunc(a / b);

// ---------- tables parsed from the decomp ----------

// `static const u16 <name>[] = { A, B, ..., 0xFFFF };` -> ['A', 'B', ...] (terminator dropped).
function parseU16Table(name) {
  const start = taiLines.findIndex((l) => l.startsWith(`static const u16 ${name}[]`));
  if (start < 0) throw new Error(`calcdamage: ${name} not found in ${TAI_PATH}`);
  const out = [];
  for (let i = start + 1; i < taiLines.length; i++) {
    const t = taiLines[i].trim();
    if (t.startsWith('};')) break;
    const m = t.match(/^([A-Z0-9_x]+),?$/);
    if (!m) throw new Error(`calcdamage: unexpected line in ${name} at ${TAI_PATH}:${i + 1}: ${t}`);
    if (m[1] === '0xFFFF') return { names: out, line: start + 1 };
    out.push(m[1]);
  }
  throw new Error(`calcdamage: ${name} has no 0xFFFF terminator`);
}
export const NO_DAMAGE_CALC_EFFECTS = parseU16Table('sNoDamageCalcMoveEffects'); // TAI:31
export const ALT_POWER_EFFECTS = parseU16Table('sAltPowerMoveEffects'); // TAI:48

// The Judgment switch inside TrainerAI_CalcDamage (TAI:2897-2970): HOLD_EFFECT_ARCEUS_* -> TYPE_*.
function parseJudgmentSwitch() {
  const fn = taiLines.findIndex((l) => l.startsWith('static s32 TrainerAI_CalcDamage('));
  const start = taiLines.findIndex((l, i) => i > fn && l.trim() === 'case MOVE_JUDGMENT:');
  const out = [];
  for (let i = start + 1; i < taiLines.length; i++) {
    const t = taiLines[i].trim();
    if (t === 'default:') break;
    const c = t.match(/^case (HOLD_EFFECT_\w+):$/);
    if (c) {
      const ty = taiLines[i + 1].trim().match(/^type = (TYPE_\w+);$/);
      if (!ty) throw new Error(`calcdamage: Judgment case without type at ${TAI_PATH}:${i + 2}`);
      out.push([c[1], ty[1]]);
    }
  }
  if (out.length !== 16) throw new Error(`calcdamage: expected 16 Judgment cases, got ${out.length}`);
  return out;
}
export const JUDGMENT_TYPES = parseJudgmentSwitch();

// 024: the weight table and the species weights live in sim/variable_power.mjs (one source of truth with the
// strong player and the screening player); re-exported here for the tests and older imports.
export { WEIGHT_TO_POWER, speciesWeightHg };

// STAT_* order (generated/pokemon_stats.txt:1-6): HP, ATTACK, DEFENSE, SPEED, SPECIAL_ATTACK, SPECIAL_DEFENSE.
const STATS = readList('pokemon_stats').map((e) => {
  if (!/^STAT_\w+$/.test(e.raw)) throw new Error(`calcdamage: unexpected generated/pokemon_stats.txt:${e.line}: ${e.raw}`);
  return e.raw;
});
const STAT_INDEX = Object.fromEntries(STATS.map((n, i) => [n, i]));
const STAT = new Proxy(STAT_INDEX, {
  get(t, k) { if (!(k in t)) throw new Error(`calcdamage: unknown stat ${String(k)}`); return t[k]; },
});


// ---------- helpers over the adapter ----------

const K = (ai, n) => ai.constants.get(n);
// 015 (FR-006): a parsed name table resolved once per constants instance into the Set of its values, so a
// table check is one Set.has instead of resolving every name per call. `effectSet(ai, T).has(x)` is
// exactly `T.names.some((n) => K(ai, n) === x)`: membership of x among the resolved values.
const RESOLVED = new WeakMap(); // table -> WeakMap<Constants, Set<number>>
export function effectSet(ai, table) {
  let per = RESOLVED.get(table);
  if (!per) { per = new WeakMap(); RESOLVED.set(table, per); }
  let set = per.get(ai.constants);
  if (!set) { set = new Set(table.names.map((n) => ai.constants.get(n))); per.set(ai.constants, set); }
  return set;
}
const effectIn = (ai, table, effect) => effectSet(ai, table).has(effect);
const typeName = (t) => (t === 0 ? undefined : (ENUMS.types[t] ?? `TYPE_INVALID_${t}`));

// BattleSystem_GetItemData(item, ITEM_PARAM_*) for the params used here.
function itemParam(ai, item, which) {
  const d = ai.itemData(item);
  if (!d) throw new Error(`calcdamage: no item data for item id ${item}`);
  if (which === 'holdEffect') return d.holdEffect;
  if (which === 'naturalGiftPower') return d.naturalGiftPower;
  // naturalGiftType: `null` in the JSON is stored as (u8)~0 truncated to 5 bits = 31
  // (tools/dataproc/src/itemproc.c:194-199).
  if (which === 'naturalGiftType') return d.naturalGiftType === undefined ? 31 : d.naturalGiftType;
  throw new Error(`calcdamage: unknown item param ${which}`);
}
// Battler_HeldItem (battle_lib.c:5352-5363): ITEM_NONE under Klutz or Embargo.
function battlerHeldItem(ai, b) {
  if (ai.battlerAbility(b) === K(ai, 'ABILITY_KLUTZ')) return K(ai, 'ITEM_NONE');
  if (ai.moveEffectsData(b).embargoTurns) return K(ai, 'ITEM_NONE');
  return ai.heldItem(b);
}
function judgmentType(ai, holdEffect) {
  for (const [he, ty] of JUDGMENT_TYPES) if (K(ai, he) === holdEffect) return K(ai, ty);
  return K(ai, 'TYPE_NORMAL');
}

// The two battlers' Pokemon objects and the damage-port move options for the game's inPower (u16,
// battle_lib.c:6606) / inType (0 = TYPE_NORMAL = "use move data"). The adapter builds and caches the inputs
// (015) and memoises the plan and pre-variance damage on them (016).
function battlerPair(ai, attacker, defender) {
  const att = ai.pokemon(attacker);
  const def = ai.pokemon(defender);
  if (!att || !def) throw new Error(`calcdamage: battler ${att ? defender : attacker} is empty`);
  return [att, def];
}
const portOpts = (power, type) => ({ power: power & 0xffff, type: typeName(type), powerMul: 10 });

// Eligibility used by FlagMoveDamageScore (TAI:1023-1036) and IfCurrentMoveKills (TAI:1538-1553):
// alt-power effect, or power > 1 and not a no-damage-calc effect.
export function damageCheckApplies(ai, move) {
  const md = ai.moveData(move);
  return effectIn(ai, ALT_POWER_EFFECTS, md.effect) || (md.power > 1 && !effectIn(ai, NO_DAMAGE_CALC_EFFECTS, md.effect));
}

// TrainerAI_Init, TAI:236-241: one roll per move slot, `100 - RandNext() % 16` (u8), drawn for all
// four slots in slot order, whether or not the move is valid.
export function drawMoveDamageRolls(rand) {
  const rolls = [];
  for (let i = 0; i < 4; i++) rolls.push((100 - (rand() % 16)) & 0xff);
  return rolls;
}

// ---------- TrainerAI_CalcDamage (TAI:2868-3112) ----------
// args: { move, heldItem, ivs[6] (STAT_* order), attacker, ability, embargoTurns, variance (u8) }.
// The defender is always AI_CONTEXT.defender (TAI:2878). heldItem/ability/embargoTurns are used
// only by Natural Gift and Judgment here; BattleSystem_CalcMoveDamage and ApplyTypeChart read the
// attacker's real battle state (battle_lib.c:6635-6668, 2577-2582).
export function calcDamage(env, { move, heldItem, ivs, attacker, ability, embargoTurns, variance }) {
  const KR = hoisted(env.ai.constants, calcdamageConsts); // 039 D: hot constant names, resolved once per table
  const { ai } = env;
  const defender = ai.defender;
  let damage = 0;
  let power = 0;
  let type = 0;
  const mv = (n) => K(ai, n);

  switch (move) {
    case KR.MOVE_NATURAL_GIFT: // TAI:2885-2895
      if (ability !== KR.ABILITY_KLUTZ && embargoTurns === 0) {
        power = itemParam(ai, heldItem, 'naturalGiftPower');
        type = power ? itemParam(ai, heldItem, 'naturalGiftType') : KR.TYPE_NORMAL;
      }
      break;
    case KR.MOVE_JUDGMENT: // TAI:2897-2971
      if (ability !== KR.ABILITY_KLUTZ && embargoTurns === 0) {
        power = 0;
        type = judgmentType(ai, itemParam(ai, heldItem, 'holdEffect'));
      }
      break;
    case KR.MOVE_HIDDEN_POWER: { // TAI:2973-2993
      const iv = (s) => ivs[STAT[s]] & 0xff;
      power = ((iv('STAT_HP') & 2) >> 1)
        | ((iv('STAT_ATTACK') & 2) >> 0)
        | ((iv('STAT_DEFENSE') & 2) << 1)
        | ((iv('STAT_SPEED') & 2) << 2)
        | ((iv('STAT_SPECIAL_ATTACK') & 2) << 3)
        | ((iv('STAT_SPECIAL_DEFENSE') & 2) << 4);
      type = ((iv('STAT_HP') & 1) >> 0)
        | ((iv('STAT_ATTACK') & 1) << 1)
        | ((iv('STAT_DEFENSE') & 1) << 2)
        | ((iv('STAT_SPEED') & 1) << 3)
        | ((iv('STAT_SPECIAL_ATTACK') & 1) << 4)
        | ((iv('STAT_SPECIAL_DEFENSE') & 1) << 5);
      power = idiv(power * 40, 63) + 30;
      type = idiv(type * 15, 63) + 1;
      if (type >= KR.TYPE_MYSTERY) type++;
      break;
    }
    case KR.MOVE_GYRO_BALL: { // TAI:2995-3003; monSpeedValues is u32[4] (battle_context.h:259)
      const sv = env.mem?.monSpeedValues;
      const d = sv?.[defender];
      const a = sv?.[attacker];
      if (d === undefined || a === undefined) throw new Error('calcdamage: Gyro Ball needs mem.monSpeedValues (battleCtx->monSpeedValues)');
      if ((a >>> 0) === 0) throw new Error('calcdamage: Gyro Ball with monSpeedValues[attacker] == 0 (division by zero in the game)');
      power = gyroBallPower(a >>> 0, d >>> 0); // 024: the shared formula; 25*d cannot reach the u32 wrap for speed values
      type = KR.TYPE_NORMAL;
      break;
    }
    case KR.MOVE_DRAGON_RAGE: // TAI:3005-3007
      damage = 40;
      break;
    case KR.MOVE_SEISMIC_TOSS: // TAI:3009-3012
    case KR.MOVE_NIGHT_SHADE:
      damage = ai.level(attacker);
      break;
    case KR.MOVE_PSYWAVE: // TAI:3014-3016 (draws RNG)
      damage = idiv(ai.level(attacker) * ((env.rand() % 11) + 5), 10);
      break;
    case KR.MOVE_RETURN: // TAI:3018-3021
      power = returnPower(ai.friendship(attacker)); // 024: shared formula
      type = KR.TYPE_NORMAL;
      break;
    case KR.MOVE_FRUSTRATION: // TAI:3023-3026
      power = frustrationPower(ai.friendship(attacker)); // 024: shared formula
      type = KR.TYPE_NORMAL;
      break;
    case KR.MOVE_MAGNITUDE: // TAI:3028-3049 (draws RNG)
      power = env.rand() % 100;
      if (power < 5) power = 10;
      else if (power < 15) power = 30;
      else if (power < 35) power = 50;
      else if (power < 65) power = 70;
      else if (power < 85) power = 90;
      else if (power < 95) power = 110;
      else power = 150;
      type = KR.TYPE_NORMAL;
      break;
    case KR.MOVE_SONIC_BOOM: // TAI:3051-3053
      damage = 20;
      break;
    case KR.MOVE_LOW_KICK: // TAI:3055-3072
    case KR.MOVE_GRASS_KNOT: {
      power = weightTierPower(speciesWeightHg(ENUMS.species[ai.species(defender)])); // 024: shared formula
      break;
    }
    default: // TAI:3074-3078
      power = 0;
      type = KR.TYPE_NORMAL;
      break;
  }

  // TAI:3081-3103 (memoised per decision in the adapter, feature 016): BattleSystem_CalcMoveDamage(..., criticalMul
  // 1) when `damage` is still 0, then BattleSystem_ApplyTypeChart, with SYSCTL_IGNORE_TYPE_CHECKS set for fixed
  // damage (TAI:3093, cleared again at TAI:3104). Side/field conditions are the defender side's and the field's.
  const [att, def] = battlerPair(ai, attacker, defender);
  const r = ai.preVariance(att, def, move, portOpts(power, type), damage);
  damage = r.damage | 0;
  if (r.moveStatusMask & MOVE_STATUS.IMMUNE) damage = 0; // TAI:3106-3107
  else damage = battleDivide((damage * (variance & 0xff)) | 0, 100); // TAI:3109
  return damage;
}

// ---------- TrainerAI_CalcAllDamage (TAI:2799-2849) ----------
// Returns { max, damageVals }. `moves` is a u16[4] (0 = MOVE_NONE).
export function calcAllDamage(env, { attacker, moves, heldItem, ivs, ability, embargoTurns, varyDamage }) {
  const { ai } = env;
  const damageVals = [0, 0, 0, 0];
  for (let i = 0; i < 4; i++) {
    const m = moves[i] ?? 0;
    const md = ai.moveData(m);
    if (effectIn(ai, ALT_POWER_EFFECTS, md.effect)
        || (m !== 0 && !effectIn(ai, NO_DAMAGE_CALC_EFFECTS, md.effect) && md.power > 1)) {
      // TAI:2829-2833: `varyDamage == TRUE` (TRUE = 1)
      const roll = varyDamage === 1 ? env.mem.moveDamageRolls[i] & 0xff : 100;
      damageVals[i] = calcDamage(env, { move: m, heldItem, ivs, attacker, ability, embargoTurns, variance: roll });
    } else {
      damageVals[i] = 0;
    }
  }
  let max = 0; // TAI:2842-2846
  for (let i = 0; i < 4; i++) if (max < damageVals[i]) max = damageVals[i];
  return { max, damageVals };
}

// ---------- TrainerAI_MoveType (TAI:3127-3247) ----------
export function moveType(env, battler, move) {
  const KR = hoisted(env.ai.constants, calcdamageConsts); // 039 D: hot constant names, resolved once per table
  const { ai } = env;
  switch (move) {
    case KR.MOVE_NATURAL_GIFT: // Battler_NaturalGiftType, battle_lib.c:5471-5475
      return itemParam(ai, battlerHeldItem(ai, battler), 'naturalGiftType');
    case KR.MOVE_JUDGMENT: // Battler_HeldItemEffect, battle_lib.c:5438-5442
      return judgmentType(ai, itemParam(ai, battlerHeldItem(ai, battler), 'holdEffect'));
    case KR.MOVE_HIDDEN_POWER: { // TAI:3208-3220, the battler's own IVs
      const iv = ai.ivs(battler);
      const v = (s) => iv[STAT[s]] & 1;
      let r = (v('STAT_HP') >> 0) | (v('STAT_ATTACK') << 1) | (v('STAT_DEFENSE') << 2)
        | (v('STAT_SPEED') << 3) | (v('STAT_SPECIAL_ATTACK') << 4) | (v('STAT_SPECIAL_DEFENSE') << 5);
      r = idiv(r * 15, 63) + 1;
      if (r >= KR.TYPE_MYSTERY) r++;
      return r;
    }
    case KR.MOVE_WEATHER_BALL: { // TAI:3222-3240; NO_CLOUD_NINE, WEATHER_IS_* (battle/common.h:63-71)
      let result = KR.TYPE_NORMAL; // `result` is uninitialised in the C if no weather bit matches; see below
      const fc = ai.fieldConditionsMask();
      if (noCloudNine(ai) && (fc & KR.FIELD_CONDITION_WEATHER)) {
        let set = false;
        if (fc & KR.FIELD_CONDITION_RAINING) { result = KR.TYPE_WATER; set = true; }
        if (fc & KR.FIELD_CONDITION_SANDSTORM) { result = KR.TYPE_ROCK; set = true; }
        if (fc & KR.FIELD_CONDITION_SUNNY) { result = KR.TYPE_FIRE; set = true; }
        if (fc & KR.FIELD_CONDITION_HAILING) { result = KR.TYPE_ICE; set = true; }
        if (!set) throw new Error('calcdamage: Weather Ball type read uninitialised in the game (weather bit without rain/sand/sun/hail, e.g. fog)');
      } else {
        // C leaves `result` uninitialised here (TAI:3222-3240 has no else); the value the game
        // returns is whatever the register holds. UNVERIFIED; refuse rather than guess.
        throw new Error('calcdamage: Weather Ball type without weather is uninitialised in TrainerAI_MoveType (TAI:3222-3240)');
      }
      return result;
    }
    default:
      return KR.TYPE_NORMAL;
  }
}

// NO_CLOUD_NINE (battle/common.h:63-64): BattleSystem_CountAbility(COUNT_ALIVE_BATTLERS)
// (battle_lib.c:2952-2958) finds neither Cloud Nine nor Air Lock.
function noCloudNine(ai) {
  for (let b = 0; b < ai.maxBattlers; b++) {
    const a = ai.battlerAbility(b);
    if ((a === K(ai, 'ABILITY_CLOUD_NINE') || a === K(ai, 'ABILITY_AIR_LOCK')) && ai.curHP(b)) return false;
  }
  return true;
}

// BattleSystem_ApplyTypeChart(move, inType, attacker, defender, damage, &mask) with
// SYSCTL_IGNORE_TYPE_CHECKS clear. Returns { damage, moveStatusMask }.
export function applyTypeChart(env, { move, type, attacker, defender, damage }) {
  const [att, def] = battlerPair(env.ai, attacker, defender);
  const r = replayTypeChart(env.ai.typeChartPlan(att, def, move, portOpts(0, type)), damage); // 016: plan memoised per decision
  return { damage: r.damage, moveStatusMask: r.moveStatusMask };
}

// AI_HasSuperEffectiveMove(battler, flag) (TAI:3560-3598), singles only. The opposite slot
// (BattleSystem_GetBattlerType(battler) ^ 1) is battler ^ 1 in a single battle (battler ids equal
// battler types 0/1 there). With flag TRUE it draws no RNG.
export function hasSuperEffectiveMove(env, battler, flag) {
  const { ai } = env;
  if (ai.battleType() & K(ai, 'BATTLE_TYPE_DOUBLES')) throw new Error('calcdamage: AI_HasSuperEffectiveMove doubles branch not ported');
  const defender = battler ^ 1;
  if ((ai.battlersSwitchingMask() & (1 << defender)) === 0) {
    const moves = ai.moves(battler);
    for (let i = 0; i < 4; i++) {
      const move = moves[i];
      const type = moveType(env, battler, move); // TAI:3578: computed before the `if (move)` check
      if (move) {
        const { moveStatusMask } = applyTypeChart(env, { move, type, attacker: battler, defender, damage: 0 });
        if (moveStatusMask & K(ai, 'MOVE_STATUS_SUPER_EFFECTIVE')) {
          if (flag) return true;
          if (env.rand() % 10 !== 0) return true; // TAI:3588
        }
      }
    }
  }
  return false; // TAI:3597-3599 (not doubles)
}

// 039 D: the constant names the hot routines above compare against, resolved once per constants table
// (constants.mjs `hoisted`).
function calcdamageConsts(C) {
  return {
    ABILITY_KLUTZ: C.get('ABILITY_KLUTZ'),
    FIELD_CONDITION_HAILING: C.get('FIELD_CONDITION_HAILING'),
    FIELD_CONDITION_RAINING: C.get('FIELD_CONDITION_RAINING'),
    FIELD_CONDITION_SANDSTORM: C.get('FIELD_CONDITION_SANDSTORM'),
    FIELD_CONDITION_SUNNY: C.get('FIELD_CONDITION_SUNNY'),
    FIELD_CONDITION_WEATHER: C.get('FIELD_CONDITION_WEATHER'),
    MOVE_DRAGON_RAGE: C.get('MOVE_DRAGON_RAGE'),
    MOVE_FRUSTRATION: C.get('MOVE_FRUSTRATION'),
    MOVE_GRASS_KNOT: C.get('MOVE_GRASS_KNOT'),
    MOVE_GYRO_BALL: C.get('MOVE_GYRO_BALL'),
    MOVE_HIDDEN_POWER: C.get('MOVE_HIDDEN_POWER'),
    MOVE_JUDGMENT: C.get('MOVE_JUDGMENT'),
    MOVE_LOW_KICK: C.get('MOVE_LOW_KICK'),
    MOVE_MAGNITUDE: C.get('MOVE_MAGNITUDE'),
    MOVE_NATURAL_GIFT: C.get('MOVE_NATURAL_GIFT'),
    MOVE_NIGHT_SHADE: C.get('MOVE_NIGHT_SHADE'),
    MOVE_PSYWAVE: C.get('MOVE_PSYWAVE'),
    MOVE_RETURN: C.get('MOVE_RETURN'),
    MOVE_SEISMIC_TOSS: C.get('MOVE_SEISMIC_TOSS'),
    MOVE_SONIC_BOOM: C.get('MOVE_SONIC_BOOM'),
    MOVE_WEATHER_BALL: C.get('MOVE_WEATHER_BALL'),
    TYPE_FIRE: C.get('TYPE_FIRE'),
    TYPE_ICE: C.get('TYPE_ICE'),
    TYPE_MYSTERY: C.get('TYPE_MYSTERY'),
    TYPE_NORMAL: C.get('TYPE_NORMAL'),
    TYPE_ROCK: C.get('TYPE_ROCK'),
    TYPE_WATER: C.get('TYPE_WATER'),
  };
}
