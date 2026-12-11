// 048 (v5 retune R2b): with horizonAttack on, each horizon step of the leaf (047) first has both actives deal their best expected
// damage (the model's hitChance x the mean of damageOutcomes, floored; two-turn moves half, Explosion 0), faster first, the slower
// only if still alive; then the model's endOfTurn. Off (v1/v2/v4, and 047's one-sided horizon) the leaf is unchanged.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { B, gd, leagueBattle } from './ai_fixtures.mjs';
import { _internal, makeContext, V1_OPTS, V2_OPTS, V4_OPTS } from '../policy/expectimax2.mjs';

const { leafValue, endOfTurn, cloneState, signature, damageOutcomes, hitChance, speedInfo, moveAct } = _internal;
const BRONZONG = (moves = ['flash_cannon', 'protect', 'rest', 'hypnosis'], item = null) => B('bronzong', 60, moves, 'ABILITY_LEVITATE', item);
const CROBAT = (moves = ['brave_bird', 'cross_poison', 'roost', 'u_turn']) => B('crobat', 60, moves, 'ABILITY_INNER_FOCUS');
const SNORLAX = (moves) => B('snorlax', 60, moves, 'ABILITY_THICK_FAT');

function pos(opts, build = BRONZONG(), setup) {
  const x = leagueBattle('elite_four_flint', [build]);
  const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, opts);
  const T = cloneState(X.root);
  const me = T.sides[0].mons[T.sides[0].active], foe = T.sides[1].mons[T.sides[1].active];
  if (setup) setup({ T, me, foe });
  return { X, T, me, foe };
}
const on = (h) => ({ ...V4_OPTS, horizon: h, horizonAttack: true });
const one = (h) => ({ ...V4_OPTS, horizon: h });

// An independent reference of research R1, written from the spec (not by calling horizonDamage).
const CHARGE = new Set(['SKIP_CHARGE_TURN_IN_SUN', 'FLY', 'DIG', 'DIVE', 'BOUNCE', 'SHADOW_FORCE', 'CHARGE_TURN_DEF_UP', 'CHARGE_TURN_HIGH_CRIT', 'CHARGE_TURN_HIGH_CRIT_FLINCH']);
function refDamage(X, S, u, t) {
  let best = 0;
  for (let i = 0; i < u.pp.length; i++) {
    if (u.pp[i] <= 0 || (u.choiceSlot >= 0 && i !== u.choiceSlot)) continue;
    const rec = moveAct(X, u, i).rec;
    const e = rec.effect.replace(/^BATTLE_EFFECT_/, '');
    if (e === 'HALVE_DEFENSE') continue;
    const outs = damageOutcomes(X, S, u, t, rec);
    if (!outs) continue;
    let v = outs.reduce((s, o) => s + o.p * o.dmg, 0) * hitChance(X, S, u, t, rec);
    if ((CHARGE.has(e) && !(e === 'SKIP_CHARGE_TURN_IN_SUN' && S.weather === 'sun')) || e === 'RECHARGE_AFTER') v /= 2;
    best = Math.max(best, v);
  }
  return Math.floor(best);
}
function refLeaf(X, T, h) {
  const first = speedInfo(X, T).pFirst >= 0.5;
  const R = cloneState(T);
  for (let i = 0; i < h; i++) {
    const a = R.sides[0].mons[R.sides[0].active], o = R.sides[1].mons[R.sides[1].active];
    if (a.hp <= 0 || o.hp <= 0) break;
    const [f, g] = first ? [a, o] : [o, a];
    g.hp = Math.max(0, g.hp - refDamage(X, R, f, g));
    if (g.hp > 0) f.hp = Math.max(0, f.hp - refDamage(X, R, g, f));
    if (a.hp <= 0 || o.hp <= 0) break;
    endOfTurn(X, R);
  }
  return leafValue({ ...X, opts: { ...X.opts, horizon: 0 } }, R);
}

test('two-sided: knob off is 047\'s leaf exactly (H = 1, 2, 4)', () => {
  for (const h of [1, 2, 4]) {
    const a = pos(one(h)), b = pos({ ...one(h), horizonAttack: false });
    assert.equal(leafValue(b.X, b.T), leafValue(a.X, a.T));
  }
});

test('two-sided: knob on with H = 0 is today\'s leaf', () => {
  const a = pos(V4_OPTS), b = pos(on(0));
  assert.equal(leafValue(b.X, b.T), leafValue(a.X, a.T));
});

test('two-sided: a healthy pair equals the reference steps (H = 1, 2, 4), and both sides lose HP', () => {
  for (const h of [1, 2, 4]) {
    const { X, T } = pos(on(h));
    assert.equal(leafValue(X, T), refLeaf(X, T, h), `H = ${h}`);
  }
  const { X, T, me, foe } = pos(on(1));
  assert.ok(refDamage(X, T, me, foe) > 0 && refDamage(X, T, foe, me) > 0, 'both actives have a damaging move here');
});

test('two-sided: a Pokemon knocked out by the faster attack deals nothing', () => {
  // the faster player (Crobat) knocks out a 1-HP foe: the leaf equals a rolled state where only the foe lost HP
  const c = pos(on(1), CROBAT(), ({ foe }) => { foe.hp = 1; });
  assert.ok(speedInfo(c.X, c.T).pFirst >= 0.5, 'Crobat moves first');
  const R = cloneState(c.T); R.sides[1].mons[R.sides[1].active].hp = 0;
  assert.equal(leafValue(c.X, c.T), leafValue(pos(V4_OPTS).X, R));
  // the faster foe (Houndoom) knocks out a 1-HP Bronzong: Bronzong deals nothing
  const b = pos(on(1), BRONZONG(), ({ me }) => { me.hp = 1; });
  assert.ok(speedInfo(b.X, b.T).pFirst < 0.5, 'Houndoom moves first');
  const R2 = cloneState(b.T); R2.sides[0].mons[R2.sides[0].active].hp = 0;
  assert.equal(leafValue(b.X, b.T), leafValue(pos(V4_OPTS).X, R2));
});

test('two-sided: status-only and Choice-locked-to-status Pokemon deal 0; the player loses value', () => {
  const s = pos(on(1), BRONZONG(['protect', 'rest', 'hypnosis', 'reflect']));
  assert.equal(refDamage(s.X, s.T, s.me, s.foe), 0);
  assert.equal(_internal.horizonDamage(s.X, s.T, s.me, s.foe, false), 0);
  assert.equal(leafValue(s.X, s.T), refLeaf(s.X, s.T, 1));
  const off = pos(one(1), BRONZONG(['protect', 'rest', 'hypnosis', 'reflect']));
  assert.ok(leafValue(s.X, s.T) < leafValue(off.X, off.T), 'the foe\'s attack is now counted');
  const c = pos(on(1), BRONZONG(['hypnosis', 'flash_cannon', 'protect', 'rest'], 'choice_band'), ({ me }) => { me.choiceSlot = 0; });
  assert.equal(_internal.horizonDamage(c.X, c.T, c.me, c.foe, false), 0, 'locked into Hypnosis');
});

test('two-sided: Hyper Beam counts half; Explosion counts nothing', () => {
  const hb = pos(on(1), SNORLAX(['hyper_beam']));
  const outs = damageOutcomes(hb.X, hb.T, hb.me, hb.foe, moveAct(hb.X, hb.me, 0).rec);
  const full = outs.reduce((s, o) => s + o.p * o.dmg, 0) * hitChance(hb.X, hb.T, hb.me, hb.foe, moveAct(hb.X, hb.me, 0).rec);
  assert.equal(_internal.horizonDamage(hb.X, hb.T, hb.me, hb.foe, false), Math.floor(full / 2));
  const ex = pos(on(1), SNORLAX(['explosion']));
  assert.equal(_internal.horizonDamage(ex.X, ex.T, ex.me, ex.foe, false), 0);
});

test('two-sided: the state is not modified; the value is deterministic; absent in v1, v2 and v4', () => {
  const { X, T } = pos(on(8));
  const before = signature(T);
  const a = leafValue(X, T), b = leafValue(X, T);
  assert.equal(signature(T), before);
  assert.equal(a, b);
  for (const o of [V1_OPTS, V2_OPTS, V4_OPTS]) assert.ok(!o.horizonAttack);
});
