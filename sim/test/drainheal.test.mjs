// 041: drains and over-time heals in the battle player. Part 1: the battle engine against the game (spec story 2, FR-009;
// research R1). Part 2: the player's model (story 1, FR-001 to FR-007). Rules and references:
// specs/041-drains-heals-in-player/research.md R1 (L1 to L7).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { B, gd, trainerByKey } from './ai_fixtures.mjs';
import { newBattle, opponentMembers, playerMember } from '../team.mjs';
import { RequestError, playerPolicyFor } from '../gauntlet.mjs';
import { _internal, makeContext, V4_OPTS } from '../policy/expectimax2.mjs';

const dedupe = (lines) => lines.filter((l, i, a) => l !== a[i - 1]);
const seedN = (n) => 'sodium,' + n.toString(16).padStart(32, '0');

function battleVs(trainerKey, lead, playerBuilds, { seed = seedN(1) } = {}) {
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
// The first seed (of 20) on which `ok(x)` holds after `play(x)`: Leech Seed and Hypnosis can miss.
function firstSeed(make, play, ok) {
  for (let n = 1; n <= 20; n++) {
    const x = make(seedN(n));
    play(x);
    if (ok(x)) return x;
  }
  throw new Error('no seed of 20 gave the wanted outcome');
}

// Lv 100 Blissey: the foe's moves barely scratch it, so HP traces show the heals. Legality is not checked here.
const BLISSEY = (moves, item = null) => B('blissey', 100, moves, 'ABILITY_NATURAL_CURE', item);
const SNORLAX = () => B('snorlax', 100, ['rest', 'protect', 'body_slam', 'curse'], 'ABILITY_THICK_FAT');
const flintVs = (builds, seed) => battleVs('elite_four_flint', 'SPECIES_HOUNDOOM', builds, { seed });
// Houndoom's (and Rapidash's) Sunny Day does no damage: the turn's HP changes are the heals and drains alone. Houndoom is
// Dark: the Dream Eater cases use Rapidash.
const quiet = 'sunnyday';

// ---- part 1: the engine ----------------------------------------------------------------------------------------------
test('engine L1a/L1b: Leech Seed drains max(1, floor(maxHP/8)) from the seeded foe to the seeder at the turn\'s end', () => {
  const x = firstSeed((s) => flintVs([BLISSEY(['leech_seed', 'protect', 'softboiled', 'wish'])], s),
    (x) => { x.p1.active[0].sethp(300); turn(x, `move ${slotOf(x.p1.active[0], 'leechseed')}`, quiet); },
    (x) => !!x.p2.active[0].volatiles.leechseed);
  const foe = x.p2.active[0], me = x.p1.active[0];
  const amt = Math.max(1, Math.floor(foe.maxhp / 8));
  assert.equal(foe.hp, foe.maxhp - amt);
  assert.equal(me.hp, 300 + amt);
  const again = turn(x, `move ${slotOf(me, 'leechseed')}`, quiet);
  assert.ok(again.some((l) => l.startsWith('|-fail|p2a') || l.startsWith('|-miss|') || l.includes('|-immune|') || l.startsWith('|-fail|')), 'already seeded: fails');
});

test('engine L1a: Leech Seed has no effect on a Grass type (Cynthia\'s Roserade)', () => {
  const x = battleVs('champion_cynthia', 'SPECIES_ROSERADE', [BLISSEY(['leech_seed', 'protect', 'softboiled', 'wish'])]);
  const log = turn(x, `move ${slotOf(x.p1.active[0], 'leechseed')}`, x.p2.active[0].moveSlots[0].id);
  assert.ok(!x.p2.active[0].volatiles.leechseed);
  assert.ok(log.some((l) => l.startsWith('|-immune|p2a') || l.startsWith('|-miss|')));
});

test('engine L1c/L1f: after the seeder switches out, the seed heals whoever is in its position', () => {
  const x = firstSeed((s) => flintVs([BLISSEY(['leech_seed', 'protect', 'softboiled', 'wish']), SNORLAX()], s),
    (x) => turn(x, `move ${slotOf(x.p1.active[0], 'leechseed')}`, quiet),
    (x) => !!x.p2.active[0].volatiles.leechseed);
  x.p1.pokemon[1].sethp(100);
  const foe = x.p2.active[0], before = foe.hp;
  turn(x, 'switch 2', quiet);
  const amt = Math.max(1, Math.floor(foe.maxhp / 8));
  assert.equal(foe.hp, before - amt);
  assert.equal(x.p1.active[0].species.id, 'snorlax');
  assert.equal(x.p1.active[0].hp, 100 + amt);
});

test('engine L2a/L2b: Ingrain heals max(1, floor(maxHP/16)) each turn\'s end and traps its user; Big Root x130/100 (L7)', () => {
  for (const item of [null, 'big_root']) {
    const x = flintVs([BLISSEY(['ingrain', 'protect', 'softboiled', 'wish'], item), SNORLAX()]);
    const me = x.p1.active[0];
    me.sethp(300);
    turn(x, `move ${slotOf(me, 'ingrain')}`, quiet);
    const h = Math.max(1, Math.floor(me.maxhp / 16));
    assert.equal(me.hp, 300 + (item ? Math.floor(h * 130 / 100) : h), `${item}`);
    assert.ok(me.volatiles.ingrain);
    assert.ok(x.battle.sides[0].activeRequest.active[0].trapped, 'the rooted Pokemon cannot switch');
  }
});

test('engine L3: Aqua Ring heals max(1, floor(maxHP/16)) each turn\'s end; a second use fails', () => {
  const x = flintVs([BLISSEY(['aqua_ring', 'protect', 'softboiled', 'wish'])]);
  const me = x.p1.active[0];
  me.sethp(300);
  turn(x, `move ${slotOf(me, 'aquaring')}`, quiet);
  assert.equal(me.hp, 300 + Math.max(1, Math.floor(me.maxhp / 16)));
  const again = turn(x, `move ${slotOf(me, 'aquaring')}`, quiet);
  assert.ok(again.some((l) => l.startsWith('|-fail|p1a')));
});

test('engine L4: Wish lands at the end of the next turn and heals the recipient floor(maxHP/2); no Big Root; a second Wish fails', () => {
  const x = flintVs([BLISSEY(['wish', 'protect', 'softboiled', 'leech_seed'], 'big_root'), SNORLAX()]);
  const me = x.p1.active[0];
  turn(x, `move ${slotOf(me, 'wish')}`, quiet);
  const again = turn(x, `move ${slotOf(me, 'wish')}`, quiet); // the wish is still pending: fails (and the first one lands now)
  assert.ok(again.some((l) => l.startsWith('|-fail|p1a')));
  // a fresh wish, then switch: the recipient (Snorlax) gets half of ITS max HP
  turn(x, `move ${slotOf(me, 'wish')}`, quiet);
  x.p1.pokemon[1].sethp(100);
  turn(x, 'switch 2', quiet);
  const sn = x.p1.active[0];
  assert.equal(sn.species.id, 'snorlax');
  assert.equal(sn.hp, 100 + Math.floor(sn.maxhp / 2));
});

test('engine L5: Dream Eater fails on an awake target; on a sleeping one it heals max(1, floor(damage/2)), Big Root x130/100', () => {
  let measured = 0;
  for (const item of [null, 'big_root']) {
    const make = (s) => battleVs('elite_four_flint', 'SPECIES_RAPIDASH', [B('gengar', 100, ['dream_eater', 'hypnosis', 'protect', 'shadow_ball'], 'ABILITY_LEVITATE', item)], { seed: s });
    const awake = make(seedN(1));
    const log = turn(awake, `move ${slotOf(awake.p1.active[0], 'dreameater')}`, quiet);
    assert.ok(log.some((l) => l.startsWith('|-immune|p2a')), 'awake: no effect');
    const x = firstSeed(make, (x) => turn(x, `move ${slotOf(x.p1.active[0], 'hypnosis')}`, quiet), (x) => x.p2.active[0].status === 'slp');
    const me = x.p1.active[0], foe = x.p2.active[0];
    me.sethp(50);
    const before = foe.hp;
    const l2 = turn(x, `move ${slotOf(me, 'dreameater')}`, quiet);
    if (foe.hp === before) continue; // woke before the move on this seed: no measurement
    const dmg = before - foe.hp;
    const h = Math.max(1, Math.floor(dmg / 2));
    assert.equal(me.hp, 50 + (item ? Math.floor(h * 130 / 100) : h), `${item}: ${l2.join(' ')}`);
    measured++;
  }
  assert.ok(measured >= 1, 'at least one Dream Eater heal measured');
});

// ---- part 2: the player's model --------------------------------------------------------------------------------------
const ON = { ...V4_OPTS, drainHeal: true };
const OFF = { ...V4_OPTS, drainHeal: false };
function ctx(trainerKey, lead, builds, opts = ON) {
  const x = battleVs(trainerKey, lead, builds);
  const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, opts);
  return { x, X, T: _internal.cloneState(X.root) };
}
const meOf = (S) => S.sides[0].mons[S.sides[0].active];
const foeOf = (S) => S.sides[1].mons[S.sides[1].active];
const act = (X, m, id) => { const s = m.ref.moveSlots.findIndex((q) => q.id === id); assert.ok(s >= 0, `${m.ref.name} knows ${id}`); return _internal.moveAct(X, m, s); };
const flint = (builds, opts = ON) => ctx('elite_four_flint', 'SPECIES_HOUNDOOM', builds, opts);
const SEEDER = (item = null) => BLISSEY(['leech_seed', 'ingrain', 'aqua_ring', 'wish'], item);
const sumP = (r) => r.reduce((s, b) => s + b.p, 0);

test('knob: drainHeal=0 and drainHeal=1 parse; other values are invalid_policy', () => {
  assert.ok(playerPolicyFor('expectimax2-v4?drainHeal=0'));
  assert.ok(playerPolicyFor('expectimax2-v4?drainHeal=1'));
  const invalid = (e) => e instanceof RequestError && e.kind === 'invalid_policy';
  assert.throws(() => playerPolicyFor('expectimax2-v4?drainHeal=2'), invalid);
  assert.throws(() => playerPolicyFor('expectimax2-v4?drainHeal'), invalid);
});

test('player scenario 1: Leech Seed hits 90%; the foe loses 1/8 and the seeder gains it at the turn\'s end', () => {
  const c = flint([SEEDER()]);
  meOf(c.T).hp = 300;
  const r = _internal.resolveTurn(c.X, c.T, act(c.X, meOf(c.T), 'leechseed'), act(c.X, foeOf(c.T), quiet));
  const hit = r.filter((b) => foeOf(b.S).seeded), miss = r.filter((b) => !foeOf(b.S).seeded);
  assert.ok(Math.abs(sumP(hit) / sumP(r) - 0.9) < 1e-9, `hit share ${sumP(hit) / sumP(r)}`);
  const foe = foeOf(c.T), amt = Math.max(1, Math.floor(foe.maxhp / 8));
  for (const b of hit) { assert.equal(foeOf(b.S).hp, foe.hp - amt); assert.equal(meOf(b.S).hp, 300 + amt); assert.ok(_internal.signature(b.S).includes(',L')); }
  for (const b of miss) { assert.equal(foeOf(b.S).hp, foe.hp); assert.equal(meOf(b.S).hp, 300); assert.equal(meOf(b.S).lastMoveOk, false); }
});

test('player scenario 2: Leech Seed fails on a Grass type and on a target already seeded', () => {
  const g = ctx('champion_cynthia', 'SPECIES_ROSERADE', [SEEDER()]);
  const r = _internal.resolveTurn(g.X, g.T, act(g.X, meOf(g.T), 'leechseed'), act(g.X, foeOf(g.T), 'toxic'));
  for (const b of r) { assert.ok(!foeOf(b.S).seeded); assert.equal(meOf(b.S).lastMoveOk, false); }
  const c = flint([SEEDER()]);
  foeOf(c.T).seeded = true;
  const out = [];
  const br = { p: 1, S: _internal.cloneState(c.T) };
  // drive the move alone through resolveTurn: the foe's turn is a no-damage move
  for (const b of _internal.resolveTurn(c.X, br.S, act(c.X, meOf(br.S), 'leechseed'), act(c.X, foeOf(br.S), quiet))) out.push(b);
  assert.ok(out.every((b) => meOf(b.S).lastMoveOk === false));
});

test('player scenario 3: Liquid Ooze makes the recipient lose; Magic Guard on the seeded skips the drain', () => {
  const t = flint([B('tentacruel', 100, ['surf', 'protect', 'toxic', 'barrier'], 'ABILITY_LIQUID_OOZE')]);
  meOf(t.T).seeded = true; // a seeded Tentacruel: the foe in the seeder's position loses instead of gaining
  const S = _internal.cloneState(t.T);
  const foe0 = foeOf(S).hp, me = meOf(S), amt = Math.max(1, Math.floor(me.maxhp / 8));
  _internal.endOfTurn(t.X, S);
  assert.equal(meOf(S).hp, me.maxhp - amt);
  assert.equal(foeOf(S).hp, Math.max(0, foe0 - amt));
  const m = flint([B('clefable', 100, ['softboiled', 'protect', 'moonlight', 'cosmic_power'], 'ABILITY_MAGIC_GUARD')]);
  meOf(m.T).seeded = true;
  const S2 = _internal.cloneState(m.T);
  _internal.endOfTurn(m.X, S2);
  assert.equal(meOf(S2).hp, meOf(m.T).hp);
});

test('player scenarios 4 and 6: Ingrain roots (1/16, Big Root), a second use fails; a rooted Pokemon gets no ply-2 switch', () => {
  for (const item of [null, 'big_root']) {
    const c = flint([SEEDER(item), SNORLAX()]);
    meOf(c.T).hp = 300;
    const r = _internal.resolveTurn(c.X, c.T, act(c.X, meOf(c.T), 'ingrain'), act(c.X, foeOf(c.T), quiet));
    const h = Math.max(1, Math.floor(meOf(c.T).maxhp / 16));
    for (const b of r) { assert.ok(meOf(b.S).rooted); assert.equal(meOf(b.S).hp, 300 + (item ? Math.floor(h * 130 / 100) : h)); }
    const S = r[0].S;
    const r2 = _internal.resolveTurn(c.X, S, act(c.X, meOf(S), 'ingrain'), act(c.X, foeOf(S), quiet));
    assert.ok(r2.every((b) => meOf(b.S).lastMoveOk === false));
  }
  const c = flint([SEEDER(), SNORLAX()]);
  meOf(c.T).choiceSlot = 0; // a locked Choice holder is offered bench switches on ply 2 (034) unless rooted
  assert.ok(_internal.ply2Acts(c.X, c.T).some((a) => a.kind === 'switch'));
  meOf(c.T).rooted = true;
  assert.ok(!_internal.ply2Acts(c.X, c.T).some((a) => a.kind === 'switch'));
});

test('player scenario 5: Aqua Ring heals 1/16 each turn\'s end, not at full HP', () => {
  const c = flint([SEEDER()]);
  meOf(c.T).hp = 300;
  const r = _internal.resolveTurn(c.X, c.T, act(c.X, meOf(c.T), 'aquaring'), act(c.X, foeOf(c.T), quiet));
  for (const b of r) { assert.ok(meOf(b.S).ring); assert.equal(meOf(b.S).hp, 300 + Math.max(1, Math.floor(meOf(c.T).maxhp / 16))); }
  const full = _internal.cloneState(c.T); meOf(full).ring = true; meOf(full).hp = meOf(full).maxhp;
  _internal.endOfTurn(c.X, full);
  assert.equal(meOf(full).hp, meOf(full).maxhp);
});

test('player scenario 7: Wish heals the Pokemon in the position at the end of the next turn; a pending wish makes Wish fail', () => {
  const c = flint([SEEDER(), SNORLAX()]);
  const r = _internal.resolveTurn(c.X, c.T, act(c.X, meOf(c.T), 'wish'), act(c.X, foeOf(c.T), quiet));
  for (const b of r) { assert.equal(b.S.sides[0].sc.wish, 1); assert.ok(_internal.signature(b.S).includes(',W1')); }
  const S = _internal.cloneState(r[0].S);
  _internal.doSwitch(c.X, S, 0, 1); // Snorlax takes the position before the wish lands
  meOf(S).hp = 100;
  _internal.endOfTurn(c.X, S);
  assert.equal(meOf(S).hp, 100 + Math.floor(meOf(S).maxhp / 2));
  assert.equal(S.sides[0].sc.wish, 0);
  const P = _internal.cloneState(r[0].S);
  const r2 = _internal.resolveTurn(c.X, P, act(c.X, meOf(P), 'wish'), act(c.X, foeOf(P), quiet));
  assert.ok(r2.every((b) => meOf(b.S).lastMoveOk === false));
});

test('player scenario 8: Dream Eater fails on an awake target; on a sleeping one it heals half the damage (Big Root)', () => {
  for (const item of [null, 'big_root']) {
    const c = ctx('elite_four_flint', 'SPECIES_RAPIDASH', [B('gengar', 100, ['dream_eater', 'hypnosis', 'protect', 'shadow_ball'], 'ABILITY_LEVITATE', item)]);
    meOf(c.T).hp = 50;
    const awake = _internal.resolveTurn(c.X, c.T, act(c.X, meOf(c.T), 'dreameater'), act(c.X, foeOf(c.T), quiet));
    for (const b of awake) { assert.equal(foeOf(b.S).hp, foeOf(c.T).hp); assert.equal(meOf(b.S).lastMoveOk, false); }
    const S = _internal.cloneState(c.T); foeOf(S).status = 'slp'; foeOf(S).slp = 3;
    const r = _internal.resolveTurn(c.X, S, act(c.X, meOf(S), 'dreameater'), act(c.X, foeOf(S), quiet));
    const hits = r.filter((b) => foeOf(b.S).hp < foeOf(S).hp);
    assert.ok(hits.length > 0);
    for (const b of hits) {
      const dmg = foeOf(S).hp - foeOf(b.S).hp, h = Math.max(1, Math.floor(dmg / 2));
      assert.equal(meOf(b.S).hp, Math.min(meOf(S).maxhp, 50 + (item ? Math.floor(h * 130 / 100) : h)), `${item}`);
    }
  }
});

test('player scenario 10: the end-of-turn order: Ingrain and Aqua Ring, then Leftovers, then Leech Seed, then burn', () => {
  const c = flint([BLISSEY(['leech_seed', 'ingrain', 'aqua_ring', 'wish'], 'leftovers')]);
  const S = _internal.cloneState(c.T);
  const me = meOf(S);
  me.hp = 300; me.rooted = true; me.ring = true; me.seeded = true; me.status = 'brn';
  const m = me.maxhp;
  _internal.endOfTurn(c.X, S);
  const h16 = Math.max(1, Math.floor(m / 16)), h8 = Math.max(1, Math.floor(m / 8));
  assert.equal(meOf(S).hp, 300 + h16 + h16 + h16 - h8 - h8);
});

test('player scenario 11: the AI\'s view reads the predicted seed, root, ring and wish; the live battle is untouched', () => {
  const c = flint([SEEDER()]);
  const S = _internal.cloneState(c.T);
  meOf(S).rooted = true; meOf(S).ring = true; foeOf(S).seeded = true; S.sides[0].sc.wish = 2;
  const v = _internal.viewOf(c.X, S);
  const me = v.battle.sides[0].active[0], foe = v.battle.sides[1].active[0];
  assert.ok(me.volatiles.ingrain && me.volatiles.aquaring && foe.volatiles.leechseed);
  assert.ok(v.battle.sides[0].slotConditions[0].wish);
  assert.ok(!c.x.p1.active[0].volatiles.ingrain && !c.x.p2.active[0].volatiles.leechseed && !c.x.battle.sides[0].slotConditions[0].wish);
  const plain = _internal.viewOf(c.X, _internal.cloneState(c.T));
  assert.notEqual(plain.key, v.key);
});

test('player scenario 12: the knob off reads today: Leech Seed, Ingrain and Wish do nothing; Dream Eater hits an awake target', () => {
  const c = flint([SEEDER()], OFF);
  for (const id of ['leechseed', 'ingrain', 'aquaring', 'wish']) {
    const r = _internal.resolveTurn(c.X, c.T, act(c.X, meOf(c.T), id), act(c.X, foeOf(c.T), quiet));
    for (const b of r) {
      assert.ok(!foeOf(b.S).seeded && !meOf(b.S).rooted && !meOf(b.S).ring && !b.S.sides[0].sc.wish, id);
      assert.equal(_internal.signature(b.S).includes(',L') || _internal.signature(b.S).includes(',W'), false);
    }
  }
  const g = ctx('elite_four_flint', 'SPECIES_RAPIDASH', [B('gengar', 100, ['dream_eater', 'hypnosis', 'protect', 'shadow_ball'], 'ABILITY_LEVITATE')], OFF);
  const r = _internal.resolveTurn(g.X, g.T, act(g.X, meOf(g.T), 'dreameater'), act(g.X, foeOf(g.T), quiet));
  assert.ok(r.some((b) => foeOf(b.S).hp < foeOf(g.T).hp), 'knob off: plain damage, as before 041');
});

test('a state with none of the new flags has the same signature with the knob on and off', () => {
  const on = flint([SEEDER()]), off = flint([SEEDER()], OFF);
  assert.equal(_internal.signature(on.T), _internal.signature(off.T));
});

// L2d: Carnivine (Levitate) learns Ingrain; a rooted Levitate Pokemon is grounded. Flint's Infernape knows Earthquake.
const CARNIVINE = () => B('carnivine', 100, ['ingrain', 'protect', 'leech_seed', 'crunch'], 'ABILITY_LEVITATE');
test('engine L2d: Earthquake misses a Levitate Carnivine until it roots, then hits it', () => {
  const x = battleVs('elite_four_flint', 'SPECIES_INFERNAPE', [CARNIVINE()]);
  const me = x.p1.active[0];
  const l1 = turn(x, `move ${slotOf(me, 'ingrain')}`, 'earthquake'); // Infernape is faster: Earthquake comes before the root
  assert.ok(l1.some((l) => l.startsWith('|-immune|p1a')), l1.join('\n'));
  me.sethp(me.maxhp);
  turn(x, `move ${slotOf(me, 'protect')}`, 'earthquake'); // protected: no damage either way; keeps the turn order simple
  me.sethp(me.maxhp);
  // rooted: Earthquake hits (Grass resists Ground, and the root's 1/16 may heal it back, so read the log, not the HP)
  const l3 = turn(x, `move ${slotOf(me, 'ingrain')}`, 'earthquake');
  const i = l3.findIndex((l) => l.startsWith('|move|p2a') && l.includes('|Earthquake|'));
  assert.ok(i >= 0 && l3.slice(i + 1, i + 5).some((l) => l.startsWith('|-damage|p1a')), l3.join('\n'));
  assert.ok(!l3.some((l) => l.startsWith('|-immune|p1a')));
});

test('player L2d: the predicted root grounds a Levitate Pokemon (Earthquake damage); the key separates the two states', () => {
  const c = ctx('elite_four_flint', 'SPECIES_INFERNAPE', [CARNIVINE()]);
  const eq = gd.moves[gd.fromSdMove.get('earthquake')];
  assert.equal(_internal.damageTable(c.X, c.T, foeOf(c.T), meOf(c.T), eq), null, 'Levitate: immune');
  const S = _internal.cloneState(c.T); meOf(S).rooted = true;
  const d = _internal.damageTable(c.X, S, foeOf(S), meOf(S), eq);
  assert.ok(d && d.rolls.every((r) => r > 0), 'rooted: Earthquake hits');
  assert.equal(_internal.damageTable(c.X, c.T, foeOf(c.T), meOf(c.T), eq), null, 'the unrooted entry is unchanged');
  const off = ctx('elite_four_flint', 'SPECIES_INFERNAPE', [CARNIVINE()], OFF);
  const So = _internal.cloneState(off.T); meOf(So).rooted = true;
  assert.equal(_internal.damageTable(off.X, So, foeOf(So), meOf(So), eq), null, 'knob off: today');
});
