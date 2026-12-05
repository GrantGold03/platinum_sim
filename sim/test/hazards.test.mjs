// 042: entry hazards (Stealth Rock, Toxic Spikes) in the battle player. Part 1: the battle engine against the game (spec story 2,
// FR-008; research R1). Part 2: the player's model (story 1, FR-001 to FR-007). Rules and references:
// specs/042-hazards-in-player/research.md R1 (H1 to H5) and R4 (the leaf).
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
const benchSlot = (side, speciesId) => { const k = side.pokemon.findIndex((p) => p.species.id === speciesId); assert.ok(k >= 0, speciesId); return k + 1; };
// One turn: p1 uses `p1choice`; p2 uses its first move, or `p2` ('switch N' / a move id).
function turn(x, p1choice, p2 = null) {
  const before = x.battle.log.length;
  x.battle.choose('p1', p1choice);
  if (x.battle.p2.requestState === 'move') {
    const c = p2 && p2.startsWith('switch') ? p2 : `move ${p2 ? slotOf(x.p2.active[0], p2) : 1}`;
    x.battle.choose('p2', c);
  }
  return dedupe(x.battle.log.slice(before));
}
// Lv 100 Blissey with Protect: the foe's moves do nothing while it protects, so HP changes on entry are the hazards alone.
const SETTER = () => B('blissey', 100, ['stealth_rock', 'toxic_spikes', 'protect', 'ice_beam'], 'ABILITY_NATURAL_CURE');
const protect = (x) => `move ${slotOf(x.p1.active[0], 'protect')}`;
const use = (x, id) => `move ${slotOf(x.p1.active[0], id)}`;
const rockLoss = (p, d) => Math.max(1, Math.floor(p.maxhp / d));

// ---- part 1: the engine ----------------------------------------------------------------------------------------------
test('engine H1a/H1b: Stealth Rock sets once; entries lose maxHP/2, /4, /8, /16, /32 by Rock weakness (floor, minimum 1)', () => {
  const cases = [
    ['elite_four_aaron', 'SPECIES_SCIZOR', ['yanmega', 'vespiquen'], 2],
    ['elite_four_flint', 'SPECIES_INFERNAPE', ['houndoom', 'rapidash'], 4],
    ['champion_cynthia', 'SPECIES_SPIRITOMB', ['milotic', 'togekiss', 'garchomp', 'lucario'], null],
  ];
  const div = { yanmega: 2, vespiquen: 2, houndoom: 4, rapidash: 4, milotic: 8, togekiss: 4, garchomp: 16, lucario: 32 };
  for (const [tr, lead, enter] of cases) {
    const x = battleVs(tr, lead, [SETTER()]);
    turn(x, use(x, 'stealthrock'));
    assert.ok(x.p2.sideConditions.stealthrock, `${tr}: rocks set`);
    const again = turn(x, use(x, 'stealthrock'));
    assert.ok(again.some((l) => l.startsWith('|-fail|')), `${tr}: a second Stealth Rock fails`);
    for (const sp of enter) {
      x.p1.active[0].sethp(x.p1.active[0].maxhp);
      const k = benchSlot(x.p2, sp);
      const p = x.p2.pokemon[k - 1], before = p.hp;
      turn(x, protect(x), `switch ${k}`);
      assert.equal(before - p.hp, rockLoss(p, div[sp]), `${sp}: ${before} -> ${p.hp}`);
      p.sethp(p.maxhp);
    }
  }
});

test('engine H1d/H1f: a faint replacement takes the rocks; a replacement the rocks KO is replaced before the next turn', () => {
  const x = battleVs('elite_four_aaron', 'SPECIES_HERACROSS', [SETTER()]);
  turn(x, use(x, 'stealthrock'));
  x.p2.active[0].sethp(1);
  turn(x, use(x, 'icebeam'));
  assert.equal(x.p2.requestState, 'switch', 'Heracross fainted: the trainer replaces it');
  const y = benchSlot(x.p2, 'yanmega');
  x.p2.pokemon[y - 1].sethp(1);
  x.battle.choose('p2', `switch ${y}`);
  assert.equal(x.p2.pokemon[y - 1].hp, 0, 'Yanmega at 1 HP faints to the rocks on entry');
  assert.equal(x.p2.requestState, 'switch', 'the next replacement comes before the next turn');
  const s = benchSlot(x.p2, 'scizor');
  const p = x.p2.pokemon[s - 1];
  x.battle.choose('p2', `switch ${s}`);
  assert.equal(p.maxhp - p.hp, rockLoss(p, 8), 'Scizor (Bug/Steel, x1) loses 1/8');
});

test('engine H2a/H2b/H2e/H2c/H2d: Toxic Spikes layers, poison, bad poison, the immunities and the removal (Cynthia)', () => {
  const x = battleVs('champion_cynthia', 'SPECIES_SPIRITOMB', [SETTER()]);
  turn(x, use(x, 'toxicspikes'));
  assert.equal(x.p2.sideConditions.toxicspikes?.layers, 1);
  let k = benchSlot(x.p2, 'milotic');
  turn(x, protect(x), `switch ${k}`);
  assert.equal(x.p2.active[0].status, 'psn', 'one layer: Milotic poisoned');
  turn(x, use(x, 'toxicspikes'));
  assert.equal(x.p2.sideConditions.toxicspikes?.layers, 2);
  const third = turn(x, use(x, 'toxicspikes'));
  assert.ok(third.some((l) => l.startsWith('|-fail|')), 'a third layer fails');
  k = benchSlot(x.p2, 'garchomp');
  turn(x, protect(x), `switch ${k}`);
  assert.equal(x.p2.active[0].status, 'tox', 'two layers: Garchomp badly poisoned');
  for (const sp of ['togekiss', 'lucario']) {
    k = benchSlot(x.p2, sp);
    turn(x, protect(x), `switch ${k}`);
    assert.equal(x.p2.active[0].status, '', `${sp}: not poisoned (airborne / Steel)`);
  }
  k = benchSlot(x.p2, 'milotic');
  turn(x, protect(x), `switch ${k}`);
  assert.equal(x.p2.active[0].status, 'psn', 'an already poisoned Pokemon keeps its status');
  k = benchSlot(x.p2, 'roserade');
  turn(x, protect(x), `switch ${k}`);
  assert.equal(x.p2.active[0].status, '', 'Roserade (grounded Poison) is not poisoned');
  assert.ok(!x.p2.sideConditions.toxicspikes, 'and removes the layers');
});

test('engine H2c/H2d: Levitate (Bronzong) is untouched; Drapion removes the layers', () => {
  const l = battleVs('elite_four_lucian', 'SPECIES_MR_MIME', [SETTER()]);
  turn(l, use(l, 'toxicspikes'));
  turn(l, protect(l), `switch ${benchSlot(l.p2, 'bronzong')}`);
  assert.equal(l.p2.active[0].status, '');
  assert.ok(l.p2.sideConditions.toxicspikes, 'Levitate: the layers stay');
  const a = battleVs('elite_four_aaron', 'SPECIES_HERACROSS', [SETTER()]);
  turn(a, use(a, 'toxicspikes'));
  turn(a, protect(a), `switch ${benchSlot(a.p2, 'drapion')}`);
  assert.equal(a.p2.active[0].status, '');
  assert.ok(!a.p2.sideConditions.toxicspikes);
});

test('engine H3a/H3b/H4: rocks laid before layers give the game\'s result; hazards before the entry ability; the toxic counter resets', () => {
  const x = battleVs('elite_four_bertha', 'SPECIES_WHISCASH', [SETTER()]);
  turn(x, use(x, 'stealthrock'));
  turn(x, use(x, 'toxicspikes'));
  turn(x, use(x, 'toxicspikes'));
  const k = benchSlot(x.p2, 'hippowdon');
  const p = x.p2.pokemon[k - 1];
  const log = turn(x, protect(x), `switch ${k}`);
  // the turn's end adds the first bad-poison tick (counter 1: 1/16)
  assert.equal(p.maxhp - p.hp, rockLoss(p, 16) + Math.max(1, Math.floor(p.maxhp / 16)), 'Hippowdon (Ground, x0.5): rocks 1/16, then toxic 1/16');
  assert.equal(p.status, 'tox', 'and is badly poisoned');
  const dmg = log.findIndex((l) => l.startsWith('|-damage|p2a') && l.includes('Stealth Rock'));
  const wx = log.findIndex((l) => l.startsWith('|-weather|Sandstorm'));
  assert.ok(dmg >= 0 && wx > dmg, `the rocks before Sand Stream:\n${log.join('\n')}`);
  turn(x, protect(x)); // another residual: the counter rises
  assert.equal(p.statusState.stage, 2);
  turn(x, protect(x), `switch ${benchSlot(x.p2, 'golem')}`);
  turn(x, protect(x), `switch ${benchSlot(x.p2, 'hippowdon')}`); // party slots move after each switch: look it up again
  assert.ok(p.isActive);
  assert.equal(p.status, 'tox');
  assert.equal(p.statusState.stage, 1, 'H4: the counter reset on switching back in (then one tick at the turn\'s end)');
});

// ---- part 2: the player ----------------------------------------------------------------------------------------------
const ON = { ...V4_OPTS, hazards: true };
const OFF = { ...V4_OPTS, hazards: false };
function ctx(trainerKey, lead, builds, opts = ON) {
  const x = battleVs(trainerKey, lead, builds);
  const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, opts);
  return { x, X, T: _internal.cloneState(X.root) };
}
const meOf = (S) => S.sides[0].mons[S.sides[0].active];
const foeOf = (S) => S.sides[1].mons[S.sides[1].active];
const monOf = (S, side, id) => S.sides[side].mons.find((m) => m.ref.species.id === id);
const idxOf = (S, side, id) => S.sides[side].mons.findIndex((m) => m.ref.species.id === id);
const act = (X, m, id) => { const s = m.ref.moveSlots.findIndex((q) => q.id === id); assert.ok(s >= 0, `${m.ref.name} knows ${id}`); return _internal.moveAct(X, m, s); };
const cyn = (opts = ON) => ctx('champion_cynthia', 'SPECIES_SPIRITOMB', [SETTER(), B('clefable', 100, ['protect', 'softboiled', 'moonlight', 'ice_beam'], 'ABILITY_MAGIC_GUARD')], opts);

test('knob: hazards=0 and hazards=1 parse; other values are invalid_policy', () => {
  assert.ok(playerPolicyFor('expectimax2-v4?hazards=0'));
  assert.ok(playerPolicyFor('expectimax2-v4?hazards=1'));
  const invalid = (e) => e instanceof RequestError && e.kind === 'invalid_policy';
  assert.throws(() => playerPolicyFor('expectimax2-v4?hazards=2'), invalid);
  assert.throws(() => playerPolicyFor('expectimax2-v4?hazards'), invalid);
});

test('player scenarios 1 and 3: Stealth Rock sets once; Toxic Spikes rises to two layers; the next use fails', () => {
  const c = cyn();
  const foeMove = foeOf(c.T).ref.moveSlots[0].id;
  let r = _internal.resolveTurn(c.X, c.T, act(c.X, meOf(c.T), 'stealthrock'), act(c.X, foeOf(c.T), foeMove));
  for (const b of r) { assert.equal(b.S.sides[1].sc.rocks, true); assert.ok(_internal.signature(b.S).includes(',R')); }
  const S = r[0].S;
  r = _internal.resolveTurn(c.X, S, act(c.X, meOf(S), 'stealthrock'), act(c.X, foeOf(S), foeMove));
  for (const b of r) assert.equal(meOf(b.S).lastMoveOk, false);
  let T = _internal.cloneState(c.T);
  for (const want of [1, 2]) {
    T = _internal.resolveTurn(c.X, T, act(c.X, meOf(T), 'toxicspikes'), act(c.X, foeOf(T), foeMove))[0].S;
    assert.equal(T.sides[1].sc.tspikes, want);
  }
  for (const b of _internal.resolveTurn(c.X, T, act(c.X, meOf(T), 'toxicspikes'), act(c.X, foeOf(T), foeMove))) {
    assert.equal(b.S.sides[1].sc.tspikes, 2); assert.equal(meOf(b.S).lastMoveOk, false);
  }
});

test('player scenarios 2, 4 and 5: entries over the hazards (x2, x0.25, airborne, Steel, Poison removal, statused, a KO)', () => {
  const c = cyn();
  const S = _internal.cloneState(c.T);
  S.sides[1].sc.rocks = true; S.sides[1].sc.tspikes = 1;
  const enter = (id) => { _internal.doSwitch(c.X, S, 1, idxOf(S, 1, id)); return monOf(S, 1, id); };
  let m = enter('togekiss');
  assert.equal(m.maxhp - m.hp, rockLoss(m, 4)); assert.equal(m.status, ''); assert.equal(m.entered, true);
  m = enter('lucario');
  assert.equal(m.maxhp - m.hp, rockLoss(m, 32)); assert.equal(m.status, '');
  m = enter('milotic');
  assert.equal(m.maxhp - m.hp, rockLoss(m, 8)); assert.equal(m.status, 'psn');
  S.sides[1].sc.tspikes = 2;
  m = enter('garchomp');
  assert.equal(m.maxhp - m.hp, rockLoss(m, 16)); assert.equal(m.status, 'tox'); assert.equal(m.tox, 0);
  m = monOf(S, 1, 'milotic'); m.status = 'par';
  m = enter('milotic');
  assert.equal(m.status, 'par', 'a statused Pokemon keeps its status');
  m = enter('roserade');
  assert.equal(m.status, ''); assert.equal(S.sides[1].sc.tspikes, 0, 'Roserade removes the layers');
  m = monOf(S, 1, 'togekiss'); m.hp = 1;
  m = enter('togekiss');
  assert.equal(m.hp, 0, 'a KO by the rocks');
});

test('player: Magic Guard skips the hazards (Clefable, on the player\'s side)', () => {
  const c = cyn();
  const S = _internal.cloneState(c.T);
  S.sides[0].sc.rocks = true; S.sides[0].sc.tspikes = 2;
  _internal.doSwitch(c.X, S, 0, 1);
  const m = meOf(S);
  assert.equal(m.hp, m.maxhp); assert.equal(m.status, '');
});

test('player scenarios 6 and 11 (R4): the leaf counts each League Pokemon that has not entered once', () => {
  const c = cyn();
  const base = _internal.leafValue(c.X, c.T);
  const S = _internal.cloneState(c.T);
  S.sides[1].sc.rocks = true;
  const div = { roserade: 8, togekiss: 4, lucario: 32, milotic: 8, garchomp: 16 }; // Spiritomb is the lead: it has entered
  let want = 0;
  for (const [id, d] of Object.entries(div)) { const m = monOf(S, 1, id); want += rockLoss(m, d) / m.maxhp; }
  assert.ok(Math.abs(_internal.leafValue(c.X, S) - (base + want)) < 1e-9, 'the rock damage still to come');
  monOf(S, 1, 'togekiss').entered = true;
  const t = monOf(S, 1, 'togekiss');
  assert.ok(Math.abs(_internal.leafValue(c.X, S) - (base + want - rockLoss(t, 4) / t.maxhp)) < 1e-9, 'an entered Pokemon is not charged');
  const P = _internal.cloneState(c.T);
  P.sides[1].sc.tspikes = 1;
  assert.ok(Math.abs(_internal.leafValue(c.X, P) - base) < 1e-9, 'Roserade still to come would remove the layers: no poison counted');
  monOf(P, 1, 'roserade').entered = true;
  assert.ok(Math.abs(_internal.leafValue(c.X, P) - (base + 0.16)) < 1e-9, 'Milotic and Garchomp poisoned (0.08 each); Togekiss, Lucario not');
});

test('player scenario 8: the AI\'s view carries the predicted hazards', () => {
  const c = cyn();
  const S = _internal.cloneState(c.T);
  S.sides[1].sc.rocks = true; S.sides[1].sc.tspikes = 2;
  const sh = _internal.shadowBattle(c.X, S);
  assert.ok(sh.sides[1].sideConditions.stealthrock);
  assert.equal(sh.sides[1].sideConditions.toxicspikes.layers, 2);
});

test('player scenarios 9 and 10: knob off ignores hazards; without hazards the knob on computes today\'s values', () => {
  const on = cyn(), off = cyn(OFF);
  assert.equal(_internal.signature(on.T), _internal.signature(off.T));
  assert.equal(_internal.leafValue(on.X, on.T), _internal.leafValue(off.X, off.T));
  const S = _internal.cloneState(off.T);
  S.sides[1].sc.rocks = true;
  assert.equal(_internal.leafValue(off.X, S), _internal.leafValue(off.X, off.T), 'knob off: no leaf term');
  _internal.doSwitch(off.X, S, 1, idxOf(S, 1, 'togekiss'));
  const t = monOf(S, 1, 'togekiss');
  assert.equal(t.hp, t.maxhp, 'knob off: no entry damage');
  const foeMove = foeOf(off.T).ref.moveSlots[0].id;
  for (const b of _internal.resolveTurn(off.X, off.T, act(off.X, meOf(off.T), 'stealthrock'), act(off.X, foeOf(off.T), foeMove))) {
    assert.ok(!b.S.sides[1].sc.rocks, 'knob off: Stealth Rock unmodelled');
  }
});
