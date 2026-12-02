// 036 (H5, battle items). Part 1: the battle engine against the game (spec FR-005; research R1 to R3). Quick Claw: a 20% draw moves the
// holder first (battle_lib.c:1278; both claws: speed decides, :1402). Zoom Lens: hit rate x120/100 when the target already moved this
// turn (battle_controller_player.c:2963). Black Sludge: end of turn, a Poison type below full HP heals maxHP/16, any other type loses
// maxHP/8 unless Magic Guard (battle_lib.c:4939). Part 2: the player's models (FR-001 to FR-004).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { B, gd, trainerByKey } from './ai_fixtures.mjs';
import { newBattle, opponentMembers, playerMember } from '../team.mjs';
import { RequestError, playerPolicyFor } from '../gauntlet.mjs';
import { _internal, makeContext, V4_OPTS } from '../policy/expectimax2.mjs';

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
  for (const m of [x.p1.active[0], x.p2.active[0]]) if (m && m.hp > 0) m.sethp(m.maxhp);
  const before = x.battle.log.length;
  x.battle.choose('p1', p1choice);
  if (x.battle.p2.requestState === 'move') x.battle.choose('p2', `move ${slotOf(x.p2.active[0], p2id)}`);
  return dedupe(x.battle.log.slice(before));
}
const firstMover = (lines) => (lines.find((l) => l.startsWith('|move|')) ?? '').startsWith('|move|p1a') ? 'p1' : 'p2';
const band = (k, n, p) => { const sd = Math.sqrt(n * p * (1 - p)); return Math.abs(k - n * p) <= 3 * sd; };

// A slow Lv 40 Bronzong (Speed 33 base) against Cynthia's Milotic (faster); Milotic replies with Ice Beam (Bronzong resists it; both
// healed before each turn). Mirror Coat was the first choice: its priority -5 made the holder always move first (a test error).
const SLOW = (item, moves = ['gyro_ball', 'protect', 'calm_mind', 'earthquake']) => B('bronzong', 40, moves, 'ABILITY_LEVITATE', item);
const vsMilotic = (builds, opts) => battleVs('champion_cynthia', 'SPECIES_MILOTIC', builds, opts);

// ---- part 1: the engine -------------------------------------------------------------------------------------------
test('engine: a slower Quick Claw holder moves first on about 20% of turns; without the claw, never', () => {
  let first = 0, plainFirst = 0;
  const N = 200;
  for (let n = 1; n <= N; n++) {
    if (firstMover(turn(vsMilotic([SLOW('quick_claw')], { seed: seedN(n) }), 'move 1', 'icebeam')) === 'p1') first++;
    if (firstMover(turn(vsMilotic([SLOW(null)], { seed: seedN(n) }), 'move 1', 'icebeam')) === 'p1') plainFirst++;
  }
  console.log(`# Quick Claw: first on ${first}/${N} (expected about 40), without the claw ${plainFirst}/${N}`);
  assert.equal(plainFirst, 0, 'control: the slower holder never moves first without the claw');
  assert.ok(band(first, N, 0.2), `${first}/${N} outside the 20% band`);
});

// Zoom Lens: Bronzong's Hypnosis (accuracy 60) on Milotic, moving second: 60 x1.2 = 72% in the game; without the lens 60%.
test('engine: Zoom Lens raises a second mover\'s accuracy by a fifth', () => {
  const N = 300;
  // per Hypnosis actually used (a frozen or flinched Bronzong uses none): [uses, hits]
  const rate = (item) => {
    let uses = 0, hit = 0;
    for (let n = 1; n <= N; n++) {
      const x = vsMilotic([SLOW(item, ['hypnosis', 'protect', 'calm_mind', 'earthquake'])], { seed: seedN(n) });
      const lines = turn(x, 'move 1', 'icebeam');
      assert.equal(firstMover(lines), 'p2');
      if (!lines.some((l) => l.startsWith('|move|p1a') && l.includes('Hypnosis'))) continue;
      uses++;
      if (lines.some((l) => l.startsWith('|-status|p2a') && l.includes('|slp'))) hit++;
    }
    return [uses, hit];
  };
  const [zu, z] = rate('zoom_lens'), [pu, plain] = rate(null);
  console.log(`# Zoom Lens: Hypnosis hit ${z}/${zu} uses (game 72%), without ${plain}/${pu} (60%)`);
  assert.ok(band(z, zu, 0.72), `${z}/${zu} outside the 72% band`);
  assert.ok(band(plain, pu, 0.60), `control ${plain}/${pu} outside the 60% band`);
});

test('engine: Black Sludge heals a Poison type 1/16 below full HP, nothing at full; a non-Poison holder loses 1/8', () => {
  const ROSE = B('roserade', 50, ['protect', 'calm_mind', 'energy_ball', 'sludge_bomb'], 'ABILITY_NATURAL_CURE', 'black_sludge');
  const x = battleVs('champion_cynthia', 'SPECIES_MILOTIC', [ROSE]);
  const r = x.p1.active[0];
  r.sethp(r.maxhp - 40);
  const before = x.battle.log.length;
  x.battle.choose('p1', 'move 1');
  if (x.battle.p2.requestState === 'move') x.battle.choose('p2', `move ${slotOf(x.p2.active[0], 'mirrorcoat')}`);
  const lines = dedupe(x.battle.log.slice(before));
  assert.equal(r.hp, r.maxhp - 40 + Math.floor(r.maxhp / 16), lines.join('\n'));
  const y = battleVs('champion_cynthia', 'SPECIES_MILOTIC', [SLOW('black_sludge')]);
  const b = y.p1.active[0];
  const l2 = (() => { const k = y.battle.log.length; y.battle.choose('p1', 'move 2'); if (y.battle.p2.requestState === 'move') y.battle.choose('p2', `move ${slotOf(y.p2.active[0], 'mirrorcoat')}`); return dedupe(y.battle.log.slice(k)); })();
  assert.equal(b.hp, b.maxhp - Math.floor(b.maxhp / 8), l2.join('\n'));
  const z = battleVs('champion_cynthia', 'SPECIES_MILOTIC', [ROSE]);
  const full = z.p1.active[0];
  z.battle.choose('p1', 'move 1'); if (z.battle.p2.requestState === 'move') z.battle.choose('p2', `move ${slotOf(z.p2.active[0], 'mirrorcoat')}`);
  assert.equal(full.hp, full.maxhp, 'full HP: no change');
});

// ---- part 2: the player's models -------------------------------------------------------------------------------------
function ctx(builds, opts = V4_OPTS) {
  const x = vsMilotic(builds);
  const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, opts);
  const T = _internal.cloneState(X.root);
  return { x, X, T, me: T.sides[0].mons[T.sides[0].active], foe: T.sides[1].mons[T.sides[1].active] };
}
const act = (X, m, id) => _internal.moveAct(X, m, m.ref.moveSlots.findIndex((s) => s.id === id));
const meOf = (S) => S.sides[0].mons[S.sides[0].active];

test('player: a slower Quick Claw holder moves first with probability 0.2; no claw: today\'s order; a faster holder: 1', () => {
  const qc = ctx([SLOW('quick_claw')]);
  assert.equal(_internal.speedInfo(qc.X, qc.T).pFirst, 0.2);
  // the knob off keeps today's reading: the claw decided by the AI state's draw (here speedRand[0] = 0, so it triggers)
  const off = ctx([SLOW('quick_claw')], { ...V4_OPTS, quickClaw: false });
  assert.equal(off.X.speedRand[0] % 5, 0);
  assert.equal(_internal.speedInfo(off.X, off.T).pFirst, 1);
  const plain = ctx([SLOW(null)]);
  assert.equal(_internal.speedInfo(plain.X, plain.T).pFirst, 0);
  const fast = ctx([B('weavile', 60, ['night_slash', 'ice_punch', 'protect', 'swords_dance'], 'ABILITY_PRESSURE', 'quick_claw')]);
  assert.equal(_internal.speedInfo(fast.X, fast.T).pFirst, 1);
});

test('player: a foe\'s priority move goes first against a claw holder whatever the claw', () => {
  // The holder uses Hypnosis, the foe Quick Attack (+1). If the claw were applied over priority, a fifth of the branches would put the
  // foe to sleep before it moved, leaving the holder untouched; with priority first, every branch has the holder hit.
  const c = ctx([SLOW('quick_claw', ['hypnosis', 'protect', 'calm_mind', 'earthquake'])]);
  const qa = { kind: 'move', slot: -1, id: 'quickattack', rec: gd.moves[gd.fromSdMove.get('quickattack')] };
  const out = _internal.resolveTurn(c.X, c.T, act(c.X, c.me, 'hypnosis'), qa);
  const untouched = out.reduce((s, b) => s + (meOf(b.S).hp === c.me.maxhp ? b.p : 0), 0);
  assert.ok(untouched < 1e-9, `the holder untouched with ${untouched}`);
});

test('player: Zoom Lens raises the hit chance only when the target already moved', () => {
  const c = ctx([SLOW('zoom_lens', ['hypnosis', 'protect', 'calm_mind', 'earthquake'])]);
  const rec = gd.moves[gd.fromSdMove.get('hypnosis')];
  assert.equal(_internal.hitChance(c.X, c.T, c.me, c.foe, rec, false), 0.6);
  assert.equal(_internal.hitChance(c.X, c.T, c.me, c.foe, rec, true), 0.72);
  const off = ctx([SLOW('zoom_lens', ['hypnosis', 'protect', 'calm_mind', 'earthquake'])], { ...V4_OPTS, zoomLens: false });
  assert.equal(_internal.hitChance(off.X, off.T, off.me, off.foe, rec, true), 0.6);
  // in a turn: the slower holder moves second against Milotic's move, so Hypnosis lands with 0.72
  const out = _internal.resolveTurn(c.X, c.T, act(c.X, c.me, 'hypnosis'), act(c.X, c.foe, 'icebeam'));
  const slept = out.reduce((s, b) => s + (b.S.sides[1].mons[b.S.sides[1].active].status === 'slp' ? b.p : 0), 0);
  assert.ok(Math.abs(slept - 0.72) < 1e-9, `slept with ${slept}`);
});

test('player: Black Sludge at the end of the turn (+1/16 Poison below full, nothing at full, -1/8 others); the knob off: nothing', () => {
  const ROSE = B('roserade', 50, ['protect', 'calm_mind', 'energy_ball', 'sludge_bomb'], 'ABILITY_NATURAL_CURE', 'black_sludge');
  const c = ctx([ROSE]);
  c.me.hp = c.me.maxhp - 40;
  const S = _internal.cloneState(c.T); _internal.endOfTurn(c.X, S);
  assert.equal(meOf(S).hp, c.me.maxhp - 40 + Math.floor(c.me.maxhp / 16));
  const S2 = _internal.cloneState(c.T); meOf(S2).hp = meOf(S2).maxhp; _internal.endOfTurn(c.X, S2);
  assert.equal(meOf(S2).hp, meOf(S2).maxhp);
  const n = ctx([SLOW('black_sludge')]);
  const S3 = _internal.cloneState(n.T); _internal.endOfTurn(n.X, S3);
  assert.equal(meOf(S3).hp, n.me.maxhp - Math.floor(n.me.maxhp / 8));
  const off = ctx([SLOW('black_sludge')], { ...V4_OPTS, blackSludge: false });
  const S4 = _internal.cloneState(off.T); _internal.endOfTurn(off.X, S4);
  assert.equal(meOf(S4).hp, off.me.maxhp);
});

test('player: the knobs parse and reject other values', () => {
  for (const k of ['quickClaw', 'zoomLens', 'blackSludge']) {
    assert.equal(playerPolicyFor(`expectimax2-v4?${k}=0`).name, `expectimax2-v4?${k}=0`);
    const invalid = (e) => e instanceof RequestError && e.kind === 'invalid_policy';
    assert.throws(() => playerPolicyFor(`expectimax2-v4?${k}=2`), invalid);
  }
});
