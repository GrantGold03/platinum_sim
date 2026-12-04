// 040: weather in the battle player. Part 1: the battle engine against the game (spec story 2, FR-006; research R1). Part 2: the
// player's model (story 1, FR-001 to FR-004). The game's rules and references: specs/040-weather-in-player/research.md R1 (W1 to W18).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { B, gd, trainerByKey } from './ai_fixtures.mjs';
import { newBattle, opponentMembers, playerMember } from '../team.mjs';
import { RequestError, playerPolicyFor } from '../gauntlet.mjs';
import { _internal, makeContext, V4_OPTS } from '../policy/expectimax2.mjs';
import { calcDamage } from '../damage.mjs';

const dedupe = (lines) => lines.filter((l, i, a) => l !== a[i - 1]);
const seedN = (n) => 'sodium,' + n.toString(16).padStart(32, '0');

function battleVs(trainerKey, lead, playerBuilds, { seed = 'sodium,' + '1'.repeat(32) } = {}) {
  const t = structuredClone(trainerByKey(trainerKey));
  const i = t.party.findIndex((m) => m.species === lead);
  assert.ok(i >= 0, `${trainerKey} has ${lead}`);
  t.party.unshift(...t.party.splice(i, 1));
  const battle = newBattle(gd, { seed, player: playerBuilds.map((b, k) => playerMember(gd, b, k)), opponent: opponentMembers(gd, t) });
  battle.makeRequest();
  return { battle, trainer: t, p1: battle.sides[0], p2: battle.sides[1] };
}
const slotOf = (mon, id) => { const s = mon.moveSlots.findIndex((m) => m.id === id); assert.ok(s >= 0, `${mon.name} knows ${id}`); return s + 1; };
function turn(x, p1choice, p2id) {
  const before = x.battle.log.length;
  x.battle.choose('p1', p1choice);
  if (x.battle.p2.requestState === 'move') x.battle.choose('p2', `move ${slotOf(x.p2.active[0], p2id)}`);
  return dedupe(x.battle.log.slice(before));
}
const heal = (x) => { for (const m of [x.p1.active[0], x.p2.active[0]]) if (m && m.hp > 0) m.sethp(m.maxhp); };
const field = (x) => ({ weather: x.battle.field.weather, duration: x.battle.field.weatherState?.duration });

// A bulky Lv 100 Blissey that can stall (every weather move is in its build; legality is not checked here).
const BLISSEY = (item = null, moves = ['sunny_day', 'sandstorm', 'softboiled', 'protect']) => B('blissey', 100, moves, 'ABILITY_NATURAL_CURE', item);

// ---- part 1: the engine ----------------------------------------------------------------------------------------------
test('engine W1/W3: a weather move lasts 5 turns counting its own (4 left after its turn), 8 with the rock', () => {
  const x = battleVs('elite_four_flint', 'SPECIES_HOUNDOOM', [BLISSEY()]);
  turn(x, `move ${slotOf(x.p1.active[0], 'sandstorm')}`, 'darkpulse');
  assert.deepEqual(field(x), { weather: 'sandstorm', duration: 4 });
  const y = battleVs('elite_four_flint', 'SPECIES_HOUNDOOM', [BLISSEY('smooth_rock')]);
  turn(y, `move ${slotOf(y.p1.active[0], 'sandstorm')}`, 'darkpulse');
  assert.deepEqual(field(y), { weather: 'sandstorm', duration: 7 });
});

test('engine W1: the same weather fails; a different one replaces it with fresh turns', () => {
  const x = battleVs('elite_four_flint', 'SPECIES_HOUNDOOM', [BLISSEY()]);
  turn(x, `move ${slotOf(x.p1.active[0], 'sunnyday')}`, 'darkpulse');
  heal(x);
  const again = turn(x, `move ${slotOf(x.p1.active[0], 'sunnyday')}`, 'darkpulse');
  assert.ok(again.some((l) => l.startsWith('|-fail|p1a')), 'the same weather fails');
  assert.deepEqual(field(x), { weather: 'sunnyday', duration: 3 });
  heal(x);
  turn(x, `move ${slotOf(x.p1.active[0], 'sandstorm')}`, 'darkpulse');
  assert.deepEqual(field(x), { weather: 'sandstorm', duration: 4 });
});

test('engine W2 (ledger mech-hail-vs-snow-warning, accepted): Hail fails against Snow Warning hail; the game turns it into 5-turn hail', () => {
  const x = battleVs('elite_four_flint', 'SPECIES_HOUNDOOM', [B('abomasnow', 100, ['hail', 'protect', 'ice_shard', 'leech_seed'], 'ABILITY_SNOW_WARNING')]);
  assert.deepEqual(field(x), { weather: 'hail', duration: 0 }, 'Snow Warning: permanent hail (gen 4)');
  const l = turn(x, `move ${slotOf(x.p1.active[0], 'hail')}`, 'darkpulse');
  assert.ok(l.some((s) => s.startsWith('|-fail|p1a')), 'the engine fails it (the game: effect_script_0164.s:5 checks only temporary hail)');
});

test('engine W4: on the turn a weather ends there is no sand damage; before it, there is', () => {
  const x = battleVs('elite_four_flint', 'SPECIES_HOUNDOOM', [BLISSEY()]);
  const logs = [];
  logs.push(turn(x, `move ${slotOf(x.p1.active[0], 'sandstorm')}`, 'darkpulse'));
  for (let k = 0; k < 4; k++) { heal(x); logs.push(turn(x, `move ${slotOf(x.p1.active[0], 'protect')}`, 'darkpulse')); }
  const chip = (l) => l.some((s) => /\|-damage\|.*\[from\] Sandstorm/.test(s));
  assert.deepEqual(logs.map(chip), [true, true, true, true, false]);
  assert.ok(logs[4].some((s) => s.startsWith('|-weather|none')));
  assert.equal(x.battle.field.weather, '');
});

test('engine W6: Sand Stream on entry replaces move weather and is permanent', () => {
  const x = battleVs('elite_four_bertha', 'SPECIES_WHISCASH', [BLISSEY(), B('hippowdon', 80, ['earthquake', 'yawn', 'slack_off', 'crunch'], 'ABILITY_SAND_STREAM')]);
  turn(x, `move ${slotOf(x.p1.active[0], 'sunnyday')}`, 'earthpower');
  assert.equal(x.battle.field.weather, 'sunnyday');
  heal(x);
  turn(x, 'switch 2', 'earthpower');
  assert.deepEqual(field(x), { weather: 'sandstorm', duration: 0 });
});

test('engine W12: Thunder never misses in rain; hits about half the time in sun', () => {
  let rainMiss = 0, sunHit = 0, sunN = 0;
  for (let n = 1; n <= 40; n++) {
    for (const w of ['raindance', 'sunnyday']) {
      const x = battleVs('elite_four_flint', 'SPECIES_HOUNDOOM', [B('raichu', 100, ['thunder', 'rain_dance', 'sunny_day', 'protect'], 'ABILITY_STATIC')], { seed: seedN(n) });
      turn(x, `move ${slotOf(x.p1.active[0], w)}`, 'darkpulse');
      heal(x);
      const l = turn(x, `move ${slotOf(x.p1.active[0], 'thunder')}`, 'darkpulse');
      const missed = l.some((s) => s.startsWith('|-miss|p1a'));
      if (w === 'raindance') rainMiss += missed ? 1 : 0; else { sunN++; sunHit += missed ? 0 : 1; }
    }
  }
  assert.equal(rainMiss, 0);
  assert.ok(sunHit > 8 && sunHit < 32, `sun Thunder hit ${sunHit}/${sunN} (50%)`);
});

test('engine W14: Synthesis heals 2/3 in sun and 1/4 in sand, like the game', () => {
  for (const [w, frac] of [['sunnyday', (h) => Math.floor(h * 20 / 30)], ['sandstorm', (h) => Math.floor(h / 4)]]) {
    const x = battleVs('elite_four_flint', 'SPECIES_HOUNDOOM', [B('leafeon', 100, ['synthesis', 'sunny_day', 'sandstorm', 'protect'], 'ABILITY_LEAF_GUARD')]);
    turn(x, `move ${slotOf(x.p1.active[0], w)}`, 'darkpulse');
    const me = x.p1.active[0];
    me.sethp(1);
    turn(x, `move ${slotOf(me, 'synthesis')}`, 'darkpulse');
    // Houndoom's Dark Pulse may land after the heal: read the heal line itself
    const healLine = x.battle.log.find((s, i) => i > 0 && s.startsWith('|-heal|p1a'));
    assert.ok(healLine, `a heal line in ${w}`);
    assert.equal(+healLine.split('|')[3].split('/')[0], 1 + frac(me.maxhp), `${w}: 1 + heal`);
  }
});

test('engine W17: Rest works through Leaf Guard in sun, as in the game (subscript_rest.s checks no Leaf Guard)', () => {
  const x = battleVs('elite_four_flint', 'SPECIES_HOUNDOOM', [B('leafeon', 100, ['rest', 'sunny_day', 'synthesis', 'protect'], 'ABILITY_LEAF_GUARD')]);
  turn(x, `move ${slotOf(x.p1.active[0], 'sunnyday')}`, 'darkpulse');
  x.p1.active[0].sethp(10);
  turn(x, `move ${slotOf(x.p1.active[0], 'rest')}`, 'darkpulse');
  assert.equal(x.p1.active[0].status, 'slp');
});

// W9 (ledger mech-solar-beam-weather-rounding, accepted): the game halves Solar Beam's damage in rain, sand or hail
// (battle_lib.c:7058); the engine halves its base power. Measured through the game's formula: the two methods' rolls.
test('W9: Solar Beam in sand, damage halved (game) against power halved (engine): rolls differ by at most 2 HP', () => {
  const x = battleVs('elite_four_flint', 'SPECIES_RAPIDASH', [BLISSEY(), B('garchomp', 60, ['earthquake', 'dragon_claw', 'protect', 'swords_dance'], 'ABILITY_SAND_VEIL'), B('floatzel', 60, ['surf', 'protect', 'aqua_jet', 'bulk_up'], 'ABILITY_SWIFT_SWIM')]);
  const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, V4_OPTS);
  const sb = gd.moves[gd.fromSdMove.get('solarbeam')];
  let worst = 0;
  for (const target of x.p1.pokemon) {
    const di = X.rootView.ai.damageInput(x.p2.active[0], target, sb.id, { powerMul: 10 });
    const game = calcDamage({ attacker: di.attacker, defender: { ...di.defender, types: ['TYPE_NORMAL', 'TYPE_NORMAL'] }, move: di.move, field: { ...di.field, weather: 'sand' }, crit: false }).rolls;
    const engine = calcDamage({ attacker: di.attacker, defender: { ...di.defender, types: ['TYPE_NORMAL', 'TYPE_NORMAL'] }, move: { ...di.move, power: sb.power / 2 }, field: { ...di.field, weather: '' }, crit: false }).rolls;
    game.forEach((g, i) => { worst = Math.max(worst, Math.abs(g - engine[i])); });
  }
  assert.ok(worst <= 2, `largest roll difference ${worst} HP`);
});

// ---- part 2: the player's model --------------------------------------------------------------------------------------
const ON = { ...V4_OPTS, weather: true };
const OFF = { ...V4_OPTS, weather: false }; // the reference arm (v4's default is on since T013)
function ctx(trainerKey, lead, builds, opts = ON, setup) {
  const x = battleVs(trainerKey, lead, builds);
  if (setup) setup(x);
  const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, opts);
  const T = _internal.cloneState(X.root);
  return { x, X, T };
}
const meOf = (S) => S.sides[0].mons[S.sides[0].active];
const foeOf = (S) => S.sides[1].mons[S.sides[1].active];
const act = (X, m, id) => { const s = m.ref.moveSlots.findIndex((q) => q.id === id); assert.ok(s >= 0, `${m.ref.name} knows ${id}`); return _internal.moveAct(X, m, s); };
const flint = (builds = [BLISSEY()], opts = ON, setup) => ctx('elite_four_flint', 'SPECIES_HOUNDOOM', builds, opts, setup);

test('knob: weather=0 and weather=1 parse; other values are invalid_policy', () => {
  assert.ok(playerPolicyFor('expectimax2-v4?weather=0'));
  assert.ok(playerPolicyFor('expectimax2-v4?weather=1'));
  const invalid = (e) => e instanceof RequestError && e.kind === 'invalid_policy';
  assert.throws(() => playerPolicyFor('expectimax2-v4?weather=2'), invalid);
  assert.throws(() => playerPolicyFor('expectimax2-v4?weather'), invalid);
});

test('player W1/W4: the foe\'s Sunny Day sets sun for 5 turns (4 left after the turn); the knob off ignores it', () => {
  const c = flint();
  const r = _internal.resolveTurn(c.X, c.T, act(c.X, meOf(c.T), 'protect'), act(c.X, foeOf(c.T), 'sunnyday'));
  assert.ok(r.length > 0);
  for (const b of r) { assert.equal(b.S.weather, 'sun'); assert.equal(b.S.weatherTurns, 4); assert.ok(b.S.wxDirty); }
  assert.ok(_internal.signature(r[0].S).includes('|wsun4'));
  const off = flint([BLISSEY()], OFF);
  const r2 = _internal.resolveTurn(off.X, off.T, act(off.X, meOf(off.T), 'protect'), act(off.X, foeOf(off.T), 'sunnyday'));
  for (const b of r2) { assert.equal(b.S.weather, ''); assert.ok(!_internal.signature(b.S).includes('|w')); }
});

test('player W1/W3: the same weather fails and only counts down; the rock gives 8', () => {
  const c = flint();
  c.T.weather = 'sun'; c.T.weatherTurns = 3;
  const r = _internal.resolveTurn(c.X, c.T, act(c.X, meOf(c.T), 'protect'), act(c.X, foeOf(c.T), 'sunnyday'));
  for (const b of r) { assert.equal(b.S.weather, 'sun'); assert.equal(b.S.weatherTurns, 2); assert.ok(!b.S.wxDirty); }
  const d = flint([BLISSEY('smooth_rock')]);
  const r2 = _internal.resolveTurn(d.X, d.T, act(d.X, meOf(d.T), 'sandstorm'), act(d.X, foeOf(d.T), 'darkpulse'));
  for (const b of r2) { assert.equal(b.S.weather, 'sand'); assert.equal(b.S.weatherTurns, 7); }
});

test('player W4: weather with one turn left ends, and that turn has no sand chip; the knob off chips and never ends', () => {
  const run = (opts) => {
    const c = flint([BLISSEY()], opts);
    c.T.weather = 'sand'; c.T.weatherTurns = 1;
    const me = meOf(c.T); me.hp = me.maxhp;
    const S = _internal.cloneState(c.T);
    _internal.endOfTurn(c.X, S);
    return { S, me: meOf(S) };
  };
  const on = run(ON), off = run(OFF);
  assert.equal(on.S.weather, ''); assert.equal(on.me.hp, on.me.maxhp); assert.ok(on.S.wxDirty);
  assert.equal(off.S.weather, 'sand'); assert.equal(off.me.hp, off.me.maxhp - Math.floor(off.me.maxhp / 16));
});

test('player W6: a predicted switch-in of Hippowdon sets permanent sand over Sunny Day; Hail over Snow Warning hail gets 5 turns', () => {
  const c = ctx('elite_four_bertha', 'SPECIES_WHISCASH', [BLISSEY()]);
  c.T.weather = 'sun'; c.T.weatherTurns = 4;
  const hip = c.T.sides[1].mons.findIndex((m) => m.ref.species.id === 'hippowdon');
  assert.ok(hip >= 0);
  _internal.doSwitch(c.X, c.T, 1, hip);
  assert.equal(c.T.weather, 'sand'); assert.equal(c.T.weatherTurns, 0); assert.ok(c.T.wxDirty);
  const d = flint([B('abomasnow', 100, ['hail', 'protect', 'ice_shard', 'leech_seed'], 'ABILITY_SNOW_WARNING')]);
  assert.equal(d.T.weather, 'hail'); assert.equal(d.T.weatherTurns, 0);
  const r = _internal.resolveTurn(d.X, d.T, act(d.X, meOf(d.T), 'hail'), act(d.X, foeOf(d.T), 'darkpulse'));
  for (const b of r) { assert.equal(b.S.weather, 'hail'); assert.equal(b.S.weatherTurns, 4); }
});

test('player W8: Flamethrower in predicted sun does 1.5x; the states never share a damage entry', () => {
  const c = flint();
  const ft = gd.moves[gd.fromSdMove.get('flamethrower')];
  const mean = (d) => d.rolls.reduce((s, x) => s + x, 0) / d.rolls.length;
  const plain = _internal.damageTable(c.X, c.T, foeOf(c.T), meOf(c.T), ft);
  const S = _internal.cloneState(c.T); S.weather = 'sun'; S.weatherTurns = 5; S.wxDirty = true;
  const sun = _internal.damageTable(c.X, S, foeOf(S), meOf(S), ft);
  assert.notEqual(sun, plain);
  const ratio = mean(sun) / mean(plain);
  assert.ok(ratio > 1.45 && ratio < 1.55, `ratio ${ratio}`);
  assert.equal(_internal.damageTable(c.X, c.T, foeOf(c.T), meOf(c.T), ft), plain, 'the plain entry is unchanged');
});

test('player W7/W12: Thunder sure-hit in rain, 50 in sun; Cloud Nine cancels', () => {
  const c = flint([B('raichu', 100, ['thunder', 'rain_dance', 'sunny_day', 'protect'], 'ABILITY_STATIC')]);
  const th = gd.moves[gd.fromSdMove.get('thunder')];
  const at = (w, opts = c) => { const S = _internal.cloneState(opts.T); S.weather = w; S.wxDirty = !!w; return _internal.hitChance(opts.X, S, meOf(S), foeOf(S), th); };
  assert.equal(at('rain'), 1);
  assert.equal(at('sun'), 0.5);
  assert.equal(at(''), 0.7);
  const g = flint([B('golduck', 100, ['thunder', 'rain_dance', 'surf', 'protect'], 'ABILITY_CLOUD_NINE')]);
  assert.equal(at('rain', g), 0.7);
  const off = flint([B('raichu', 100, ['thunder', 'rain_dance', 'sunny_day', 'protect'], 'ABILITY_STATIC')], OFF);
  assert.equal(at('rain', off), 0.7, 'knob off: today');
});

test('player W14: Synthesis heals 2/3 in sun, 1/4 in sand (then the sand chip), 1/2 without weather', () => {
  for (const [w, f] of [['sun', (h) => Math.floor(h * 20 / 30)], ['sand', (h) => Math.floor(h / 4) - Math.floor(h / 16)], ['', (h) => Math.floor(h / 2)]]) {
    const c = flint([B('leafeon', 100, ['synthesis', 'sunny_day', 'sandstorm', 'protect'], 'ABILITY_LEAF_GUARD')]);
    c.T.weather = w; c.T.weatherTurns = w ? 5 : 0;
    const me = meOf(c.T); me.hp = 1;
    // the foe switches, so only the heal (and the end of turn) changes Leafeon's HP
    const r = _internal.resolveTurn(c.X, c.T, act(c.X, me, 'synthesis'), { kind: 'switch', idx: 1 });
    for (const b of r) assert.equal(meOf(b.S).hp, 1 + f(me.maxhp), `${w || 'none'}`);
  }
});

test('player W17: Leaf Guard blocks Will-O-Wisp in predicted sun only', () => {
  const c = ctx('elite_four_flint', 'SPECIES_FLAREON', [B('leafeon', 100, ['synthesis', 'sunny_day', 'leaf_blade', 'protect'], 'ABILITY_LEAF_GUARD')]);
  const wow = (w) => {
    const S = _internal.cloneState(c.T); S.weather = w; S.weatherTurns = 5; S.wxDirty = true;
    const r = _internal.resolveTurn(c.X, S, act(c.X, meOf(S), 'synthesis'), act(c.X, foeOf(S), 'willowisp'));
    return r.some((b) => meOf(b.S).status === 'brn');
  };
  assert.equal(wow('sun'), false);
  assert.equal(wow('rain'), true);
});

test('player W18: Light Clay makes Reflect last 8 turns (7 after the turn); without it 5', () => {
  for (const [item, left] of [['light_clay', 7], [null, 4]]) {
    const c = flint([BLISSEY(item, ['reflect', 'light_screen', 'softboiled', 'protect'])]);
    const r = _internal.resolveTurn(c.X, c.T, act(c.X, meOf(c.T), 'reflect'), act(c.X, foeOf(c.T), 'darkpulse'));
    for (const b of r) assert.equal(b.S.sides[0].sc.reflect, left);
  }
});

test('player W16 / story 1 scenario 11: a predicted state\'s view reads the predicted weather; the root view the live one', () => {
  const c = flint();
  const S = _internal.cloneState(c.T); S.weather = 'rain'; S.weatherTurns = 5; S.wxDirty = true;
  const v = _internal.viewOf(c.X, S);
  assert.equal(v.battle.field.weather, 'raindance');
  assert.equal(v.battle.field.weatherState.duration, 5);
  assert.equal(c.X.battle.field.weather, '', 'the live battle is untouched');
  const plain = _internal.viewOf(c.X, _internal.cloneState(c.T));
  assert.notEqual(plain.key, v.key);
  assert.notEqual(v.ai.fieldConditionsMask(), plain.ai.fieldConditionsMask());
});
