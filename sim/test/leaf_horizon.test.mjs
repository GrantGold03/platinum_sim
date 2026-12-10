// 047 (v5 retune R2, method A): the leaf with horizon H scores the position after H of the model's own end-of-turn steps
// (endOfTurn: Wish, the weather and its damage, Ingrain, Aqua Ring, Leftovers / Black Sludge, Leech Seed, poison, burn, Toxic,
// Yawn, the screen countdowns; each cited to the decomp in 040 to 042), with no moves. H = 0 (v1/v2/v4) is today's leaf.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { B, gd, leagueBattle } from './ai_fixtures.mjs';
import { _internal, makeContext, V1_OPTS, V2_OPTS, V4_OPTS } from '../policy/expectimax2.mjs';

const { leafValue, endOfTurn, cloneState, signature } = _internal;
const BRONZONG = () => B('bronzong', 60, ['flash_cannon', 'protect', 'rest', 'hypnosis'], 'ABILITY_LEVITATE');

// A position against Flint's lead Houndoom; `setup` edits the model state T.
function pos(opts, setup, build = BRONZONG()) {
  const x = leagueBattle('elite_four_flint', [build]);
  const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, opts);
  const T = cloneState(X.root);
  const me = T.sides[0].mons[T.sides[0].active], foe = T.sides[1].mons[T.sides[1].active];
  if (setup) setup({ T, me, foe });
  return { X, T };
}
// The leaf of the state after h explicit end-of-turn steps (the reference the horizon must equal).
function rolled(X, T, h) {
  const R = cloneState(T);
  for (let i = 0; i < h; i++) endOfTurn(X, R);
  return leafValue(X, R);
}
const withH = (h) => ({ ...V4_OPTS, horizon: h });

const CASES = {
  'a badly poisoned foe (counter 2)': ({ foe }) => { foe.status = 'tox'; foe.tox = 2; },
  'a poisoned player': ({ me }) => { me.status = 'psn'; },
  'a burned player': ({ me }) => { me.status = 'brn'; },
  'a seeded foe': ({ foe, me }) => { foe.seeded = true; me.hp = Math.floor(me.maxhp / 2); },
  'a rooted, ringed player at half HP': ({ me }) => { me.rooted = true; me.ring = true; me.hp = Math.floor(me.maxhp / 2); },
  'Leftovers at half HP': ({ me }) => { me.item = 'leftovers'; me.hp = Math.floor(me.maxhp / 2); },
  'a pending Wish': ({ T, me }) => { T.sides[0].sc.wish = 2; me.hp = Math.floor(me.maxhp / 3); },
  'sandstorm (5 turns) on a non-Rock foe': ({ T }) => { T.weather = 'sand'; T.weatherTurns = 5; },
  'a 2-turn Reflect': ({ T }) => { T.sides[0].sc.reflect = 2; },
  'a foe Toxic-ed toward a quarter with Full Restores in the bag': ({ foe }) => { foe.status = 'tox'; foe.tox = 3; foe.hp = Math.floor(foe.maxhp * 0.4); },
};

test('horizon: H = 0 is today\'s leaf, exactly', () => {
  for (const setup of Object.values(CASES)) {
    const a = pos(V4_OPTS, setup), b = pos(withH(0), setup);
    assert.equal(leafValue(b.X, b.T), leafValue(a.X, a.T));
  }
});

for (const [name, setup] of Object.entries(CASES)) {
  test(`horizon: ${name}: the leaf with H equals the leaf after H end-of-turn steps (H = 1, 2, 4, 8)`, () => {
    for (const h of [1, 2, 4, 8]) {
      const { X, T } = pos(withH(h), setup);
      const ref = pos(V4_OPTS, setup);
      assert.equal(leafValue(X, T), rolled(ref.X, ref.T, h), `H = ${h}`);
    }
  });
}

test('horizon: the effects are seen (positive controls: the direction of each change)', () => {
  const v = (h, setup) => { const { X, T } = pos(withH(h), setup); return leafValue(X, T); };
  assert.ok(v(4, CASES['a badly poisoned foe (counter 2)']) > v(0, CASES['a badly poisoned foe (counter 2)']), 'Toxic on the foe helps us');
  assert.ok(v(4, CASES['a poisoned player']) < v(0, CASES['a poisoned player']), 'poison on us hurts');
  assert.ok(v(2, CASES['a pending Wish']) > v(0, CASES['a pending Wish']), 'the Wish lands');
  assert.ok(v(4, CASES['a rooted, ringed player at half HP']) > v(0, CASES['a rooted, ringed player at half HP']), 'roots and rings heal');
  assert.ok(v(4, CASES['a seeded foe']) > v(0, CASES['a seeded foe']), 'the seed drains the foe');
  assert.ok(v(2, CASES['a 2-turn Reflect']) < v(0, CASES['a 2-turn Reflect']), 'the screen runs out');
});

test('horizon: a residual knockout inside the horizon removes the alive weight', () => {
  const low = ({ foe }) => { foe.status = 'tox'; foe.tox = 4; foe.hp = 1; };
  const { X, T } = pos(withH(1), low);
  const zero = pos(V4_OPTS, low);
  const R = cloneState(zero.T); endOfTurn(zero.X, R);
  assert.equal(R.sides[1].mons[R.sides[1].active].hp, 0, 'the residual knocks the foe out');
  assert.equal(leafValue(X, T), leafValue(zero.X, R));
  assert.ok(leafValue(X, T) > leafValue(zero.X, zero.T));
});

test('horizon: scoring never changes the state the search continues from; the value is deterministic', () => {
  for (const setup of Object.values(CASES)) {
    const { X, T } = pos(withH(8), setup);
    const before = signature(T);
    const a = leafValue(X, T), b = leafValue(X, T);
    assert.equal(signature(T), before);
    assert.equal(a, b);
  }
});

test('horizon: absent in v1, v2 and v4', () => {
  for (const o of [V1_OPTS, V2_OPTS, V4_OPTS]) assert.ok(!o.horizon);
});
