// 049 (v5 retune R3a): with matchW = w > 0, every non-terminal leaf is scored on a copy of the position after the post-KO
// replacements (the opponent's from the trainer AI's PostKOSwitchIn prediction, then the player's best counter by the damage race),
// plus w x clamp(race(player's active, opponent's active), -1, 1). w = 0 (v1/v2/v4) is today's leaf.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { B, gd, leagueBattle } from './ai_fixtures.mjs';
import { _internal, makeContext, V1_OPTS, V2_OPTS, V4_OPTS } from '../policy/expectimax2.mjs';
import { playerPolicyFor } from '../gauntlet.mjs';

const { leafValue, endOfTurn, cloneState, signature, damageOutcomes, hitChance, moveAct, predictOpponent, race, replaceFainted } = _internal;
const BRONZONG = () => B('bronzong', 60, ['flash_cannon', 'protect', 'rest', 'hypnosis'], 'ABILITY_LEVITATE');
const VAPOREON = () => B('vaporeon', 60, ['surf', 'ice_beam', 'wish', 'protect'], 'ABILITY_WATER_ABSORB');
const TORTERRA = () => B('torterra', 60, ['earthquake', 'wood_hammer', 'crunch', 'stone_edge'], 'ABILITY_OVERGROW');
const PARTY = () => [BRONZONG(), VAPOREON(), TORTERRA()];

// A position against Flint (lead Houndoom); `setup` edits the model state T.
function pos(opts, setup, party = PARTY()) {
  const x = leagueBattle('elite_four_flint', party);
  const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, opts);
  const T = cloneState(X.root);
  const me = T.sides[0].mons[T.sides[0].active], foe = T.sides[1].mons[T.sides[1].active];
  if (setup) setup({ T, me, foe });
  return { X, T, me, foe, battle: x.battle };
}
const W = (w, extra = {}) => ({ ...V4_OPTS, matchW: w, ...extra });
const act = (S, side) => S.sides[side].mons[S.sides[side].active];

// An independent reference of the damage race, written from the spec (research R2), not by calling race().
function refRace(X, S, u, t) {
  const best = (a, b) => {
    let bst = 0;
    for (let i = 0; i < a.pp.length; i++) {
      if (!(a.pp[i] > 0)) continue;
      const rec = moveAct(X, a, i).rec;
      if (!rec || rec.category === 'CLASS_STATUS') continue;
      const outs = damageOutcomes(X, S, a, b, rec);
      if (!outs) continue;
      bst = Math.max(bst, outs.reduce((s, o) => s + o.p * o.dmg, 0) * hitChance(X, S, a, b, rec) / b.maxhp);
    }
    return bst;
  };
  return best(u, t) / Math.max(0.05, t.hp / t.maxhp) - best(t, u) / Math.max(0.05, u.hp / u.maxhp);
}
const clamp = (v) => Math.max(-1, Math.min(1, v));

const CASES = {
  'both alive': null,
  'both alive, the player boosted': ({ me }) => { me.boosts.spa = 2; },
  'the foe fainted': ({ foe }) => { foe.hp = 0; },
  'the player fainted': ({ me }) => { me.hp = 0; },
  'both fainted': ({ me, foe }) => { me.hp = 0; foe.hp = 0; },
  'the foe at a quarter': ({ foe }) => { foe.hp = Math.floor(foe.maxhp / 5); },
};
const allFoesOut = ({ T }) => { for (const m of T.sides[1].mons) m.hp = 0; };

test('matchW: w = 0 (and v1, v2, v4) is today\'s leaf, exactly', () => {
  for (const setup of [...Object.values(CASES), allFoesOut]) {
    for (const base of [V1_OPTS, V2_OPTS, V4_OPTS]) {
      const a = pos(base, setup), b = pos({ ...base, matchW: 0 }, setup);
      assert.equal(leafValue(b.X, b.T), leafValue(a.X, a.T));
    }
  }
});

for (const [name, setup] of Object.entries(CASES)) {
  test(`matchW: ${name}: the leaf is today's leaf after the replacements plus w x clamp(race)`, () => {
    for (const w of [0.1, 0.25, 0.5, 1]) {
      const { X, T } = pos(W(w), setup);
      const r = pos(V4_OPTS, setup);
      const R = cloneState(r.T);
      replaceFainted(r.X, R);
      const me = act(R, 0), foe = act(R, 1);
      const term = me && me.hp > 0 && foe && foe.hp > 0 ? w * clamp(refRace(r.X, R, me, foe)) : 0;
      assert.ok(Math.abs(leafValue(X, T) - (leafValue(r.X, R) + term)) < 1e-12, `w = ${w}`);
    }
  });
}

test('matchW with horizon: the horizon runs after the replacements and the term reads the rolled actives', () => {
  for (const setup of Object.values(CASES)) {
    for (const h of [1, 2]) {
      const { X, T } = pos(W(0.5, { horizon: h }), setup);
      const r = pos(V4_OPTS, setup);
      const R = cloneState(r.T);
      replaceFainted(r.X, R);
      for (let i = 0; i < h && R.sides.every((s) => s.mons.some((m) => m.hp > 0)); i++) endOfTurn(r.X, R);
      const me = act(R, 0), foe = act(R, 1);
      const term = me && me.hp > 0 && foe && foe.hp > 0 ? 0.5 * clamp(refRace(r.X, R, me, foe)) : 0;
      assert.ok(Math.abs(leafValue(X, T) - (leafValue(r.X, R) + term)) < 1e-12, `H = ${h}`);
    }
  }
});

test('matchW: the race is the damage race of the actives as they are (boosts count), and the term is clamped', () => {
  const p = pos(W(1), CASES['both alive']);
  const q = pos(W(1), CASES['both alive, the player boosted']);
  assert.equal(race(p.X, p.T, p.me, p.foe), refRace(p.X, p.T, p.me, p.foe));
  assert.equal(race(q.X, q.T, q.me, q.foe), refRace(q.X, q.T, q.me, q.foe));
  assert.ok(race(q.X, q.T, q.me, q.foe) > race(p.X, p.T, p.me, p.foe), 'a +2 Sp. Atk player does better in the race');
  // Damage outcomes are capped at the target's HP, so the race of ordinary moves stays in [-1, 1]. A fixed-damage move is not
  // capped (Seismic Toss deals the level): Chansey's against a Houndoom at 10 HP leaves [-1, 1], and the leaf adds exactly w x 1.
  const party = [B('chansey', 60, ['seismic_toss'], 'ABILITY_NATURAL_CURE'), BRONZONG()];
  const tenHP = ({ foe }) => { foe.hp = 10; };
  const low = pos(W(1), tenHP, party);
  const raw = race(low.X, low.T, low.me, low.foe);
  assert.ok(raw > 1, `the raw race (${raw}) leaves [-1, 1] here, so the clamp is exercised`);
  const ref = pos(V4_OPTS, tenHP, party);
  assert.ok(Math.abs(leafValue(low.X, low.T) - leafValue(ref.X, ref.T) - 1) < 1e-12);
});

test('matchW: the opponent\'s replacement is the trainer AI\'s PostKOSwitchIn prediction, then the player\'s best counter', () => {
  const { X, T } = pos(W(0.5), CASES['both fainted']);
  const R = cloneState(T);
  const pred = predictOpponent(X, R, 'repl', 1);
  assert.equal(pred.length, 1);
  assert.equal(pred[0].act.kind, 'switch');
  replaceFainted(X, R);
  assert.equal(R.sides[1].active, pred[0].act.idx);
  assert.notEqual(R.sides[0].active, T.sides[0].active, 'the fainted player active is replaced');
});

test('matchW: terminal positions are today\'s leaf', () => {
  const a = pos(V4_OPTS, allFoesOut), b = pos(W(1), allFoesOut);
  assert.equal(leafValue(b.X, b.T), leafValue(a.X, a.T));
});

test('matchW: the search state is unchanged and no battle or AI random number is drawn', () => {
  for (const setup of Object.values(CASES)) {
    const { X, T, battle } = pos(W(1), setup);
    const sig = signature(T), hp = JSON.stringify(T.sides.map((s) => [s.active, s.mons.map((m) => m.hp)]));
    const prng = JSON.stringify(battle.prng.seed ?? battle.prng.getSeed?.());
    leafValue(X, T);
    assert.equal(signature(T), sig);
    assert.equal(JSON.stringify(T.sides.map((s) => [s.active, s.mons.map((m) => m.hp)])), hp);
    assert.equal(JSON.stringify(battle.prng.seed ?? battle.prng.getSeed?.()), prng);
  }
});

test('matchW: positive control: an active the foe\'s replacement out-races scores a lower term', () => {
  // The same foe-fainted position with Torterra (Grass, weak to Flint's Fire) or Vaporeon (Water) as the player's active.
  const term = (party) => {
    const { X, T } = pos(W(1), CASES['the foe fainted'], party);
    const r = pos(V4_OPTS, CASES['the foe fainted'], party);
    const R = cloneState(r.T);
    replaceFainted(r.X, R);
    return leafValue(X, T) - leafValue(r.X, R);
  };
  assert.ok(term([TORTERRA(), BRONZONG()]) < term([VAPOREON(), BRONZONG()]));
});

test('matchW: the candidate key parses decimals 0 to 2 in steps of 0.05 and rejects anything else', () => {
  for (const v of ['0', '0.1', '0.25', '0.5', '1', '1.95', '2']) assert.ok(playerPolicyFor(`expectimax2-v4?matchW=${v}`), v);
  for (const v of ['-1', '2.05', '0.12', 'x', '', '1e-1', '.5']) assert.throws(() => playerPolicyFor(`expectimax2-v4?matchW=${v}`), v);
});
