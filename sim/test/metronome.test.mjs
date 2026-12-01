// 035 (H4, Metronome). Part 1: the battle engine against the game (spec FR-005; research R1 to R3). The game: after a move is used,
// a holder's count rises by 1 (at most 10) when the move is the remembered one, else becomes 0 and the move is remembered
// (BattleSystem_UpdateMetronomeCount, battle_lib.c:6160); a move with no effect (a miss, an immunity) takes back the rise
// (BattleSystem_VerifyMetronomeCount, :6181); a switch forgets the move (:2134, :2212); damage x(10 + count)/10
// (battle_script.c:1350). Showdown's gen4 metronome (data/mods/gen4/items.ts): numConsecutive++ when the move repeats and the last use
// succeeded, else 0; no cap; damage x(1 + n/10) in onModifyDamagePhase2. Part 2: the player's model of the count (FR-001 to FR-004).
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
  const before = x.battle.log.length;
  x.battle.choose('p1', p1choice);
  if (x.battle.p2.requestState === 'move') x.battle.choose('p2', `move ${slotOf(x.p2.active[0], p2id)}`);
  return dedupe(x.battle.log.slice(before));
}
// Both sides at full HP before each use, so the count can build; the foe replies with Mirror Coat (no effect on physical moves).
const use = (x, id, foe = 'mirrorcoat') => {
  for (const m of [x.p1.active[0], x.p2.active[0]]) if (m && m.hp > 0) m.sethp(m.maxhp);
  return turn(x, `move ${slotOf(x.p1.active[0], id)}`, foe);
};
const count = (x) => x.p1.active[0].volatiles.metronome?.numConsecutive;

// A Lv 40 Garchomp with Metronome against Cynthia's Milotic (bulky; it replies with Mirror Coat); Stone Edge can miss (80%).
const CHOMP = (item = 'metronome') => B('garchomp', 40, ['dragon_claw', 'stone_edge', 'swords_dance', 'earthquake'], 'ABILITY_SAND_VEIL', item);
const BENCH = () => B('blissey', 60, ['calm_mind', 'protect', 'softboiled', 'seismic_toss'], 'ABILITY_NATURAL_CURE');
const vsMilotic = (builds, opts) => battleVs('champion_cynthia', 'SPECIES_MILOTIC', builds, opts);

// ---- part 1: the engine -------------------------------------------------------------------------------------------
test('engine: the count rises 0, 1, 2 on repeats, like the game', () => {
  const x = vsMilotic([CHOMP(), BENCH()]);
  const seen = [];
  for (let k = 0; k < 3; k++) { use(x, 'dragonclaw'); seen.push(count(x)); }
  assert.deepEqual(seen, [0, 1, 2]);
});

test('engine: a different move resets the count, like the game; so does a status move in between', () => {
  const x = vsMilotic([CHOMP(), BENCH()]);
  use(x, 'dragonclaw'); use(x, 'dragonclaw');
  assert.equal(count(x), 1);
  use(x, 'earthquake');
  assert.equal(count(x), 0);
  use(x, 'earthquake'); use(x, 'swordsdance'); use(x, 'earthquake');
  assert.equal(count(x), 0);
});

test('engine: a switch resets the count, like the game', () => {
  const x = vsMilotic([CHOMP(), BENCH()]);
  use(x, 'dragonclaw'); use(x, 'dragonclaw');
  turn(x, 'switch 2', 'mirrorcoat'); turn(x, 'switch 2', 'mirrorcoat');
  use(x, 'dragonclaw');
  assert.equal(count(x), 0);
});

// The game keeps the count across a miss (the rise is taken back, battle_lib.c:6181); records what the engine does.
test('engine (patched, mech-metronome-count): a miss on the repeated move keeps the count, like the game', () => {
  for (let n = 1; n <= 60; n++) {
    const x = vsMilotic([CHOMP(), BENCH()], { seed: seedN(n) });
    const a = use(x, 'stoneedge'), b = use(x, 'stoneedge');
    if (a.some((l) => l.startsWith('|-miss|p1a')) || !b.some((l) => l.startsWith('|-damage|p2a'))) continue;
    const c = use(x, 'stoneedge');
    if (!c.some((l) => l.startsWith('|-miss|p1a'))) continue;
    const afterMiss = count(x);
    use(x, 'stoneedge');
    const next = count(x);
    // game: hit (0), hit (1), miss (2, taken back to 1), next (2)
    console.log(`# miss case (seed ${n}): engine count after the miss ${afterMiss}, at the next use ${next}; the game: 1 then 2`);
    assert.deepEqual([afterMiss, next], [1, 2], 'the game: the miss takes back its rise (1), the next use counts on (2)');
    return;
  }
  assert.fail('no hit, hit, miss sequence in 60 seeds');
});

test('engine (patched, mech-metronome-count): the count stops at 10, like the game', () => {
  const x = vsMilotic([B('garchomp', 20, ['dragon_claw', 'stone_edge', 'swords_dance', 'earthquake'], 'ABILITY_SAND_VEIL', 'metronome'), BENCH()]);
  const mil = x.p2.active[0];
  let seen = 0;
  for (let k = 0; k < 13 && x.p1.active[0].hp > 0 && mil.hp > 0; k++) {
    use(x, 'dragonclaw');
    seen = count(x);
  }
  console.log(`# engine count after 13 repeats: ${seen} (the game: 10)`);
  assert.equal(seen, 10);
});

// The damage of a repeat must be one of the game's rolls at the game's count (the player's damage model, a port of the game's
// formula, given that count); knockouts and crits skipped; a no-item control shows the check sees the boost.
test('engine: the damage of the 2nd and 4th repeat is one of the game\'s rolls at counts 1 and 3', () => {
  let checked = 0, outsidePlain = 0;
  for (let n = 1; n <= 30 && checked < 4; n++) {
    const x = vsMilotic([CHOMP(), BENCH()], { seed: seedN(n) });
    use(x, 'dragonclaw');
    for (const k of [1, 2, 3]) {
      for (const m of [x.p1.active[0], x.p2.active[0]]) if (m && m.hp > 0) m.sethp(m.maxhp); // heal first, then read
      const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, V4_OPTS);
      const T = _internal.cloneState(X.root);
      const me = T.sides[0].mons[T.sides[0].active], foe = T.sides[1].mons[T.sides[1].active];
      const rec = gd.moves[gd.fromSdMove.get('dragonclaw')];
      me.metMove = 'dragonclaw'; me.metCount = k; // the game's count at this use
      const rolls = new Set(_internal.damageTable(X, T, me, foe, rec).rolls);
      me.metCount = 0;
      const plain = new Set(_internal.damageTable(X, T, me, foe, rec).rolls);
      const before = x.p2.active[0].hp;
      const lines = turn(x, `move ${slotOf(x.p1.active[0], 'dragonclaw')}`, 'mirrorcoat');
      if (x.p2.active[0].hp === 0 || lines.some((l) => l.startsWith('|-crit|') || l.startsWith('|faint|p2a'))) break;
      if (k !== 1 && k !== 3) continue;
      const dealt = before - x.p2.active[0].hp;
      assert.ok(rolls.has(dealt), `count ${k}: engine ${dealt} not among the game's rolls ${[...rolls].sort((a, b) => a - b)}`);
      if (!plain.has(dealt)) outsidePlain++;
      checked++;
    }
  }
  assert.ok(checked >= 3, `only ${checked} usable hits`);
  assert.ok(outsidePlain > 0, 'positive control: never outside the count-0 rolls');
});

// ---- part 2: the player's model -------------------------------------------------------------------------------------
function ctx(builds, opts = V4_OPTS, setup) {
  const x = vsMilotic(builds);
  if (setup) setup(x);
  const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, opts);
  const T = _internal.cloneState(X.root);
  return { x, X, T, me: T.sides[0].mons[T.sides[0].active], foe: T.sides[1].mons[T.sides[1].active] };
}
const act = (X, m, id) => _internal.moveAct(X, m, m.ref.moveSlots.findIndex((s) => s.id === id));
const meOf = (S) => S.sides[0].mons[S.sides[0].active];
const DC = () => gd.moves[gd.fromSdMove.get('dragonclaw')];
const meanRoll = (d) => d.rolls.reduce((s, r) => s + r, 0) / d.rolls.length;

test('player: a repeat raises the count and the next damage table; another move resets it', () => {
  const c = ctx([CHOMP(), BENCH()]);
  let S = c.T;
  const seen = [];
  for (let k = 0; k < 3; k++) {
    const b = _internal.resolveTurn(c.X, S, act(c.X, meOf(S), 'dragonclaw'), act(c.X, S.sides[1].mons[S.sides[1].active], 'mirrorcoat')).find((x) => meOf(x.S).metMove === 'dragonclaw' && x.S.sides[1].mons[x.S.sides[1].active].hp > 0);
    S = b.S; seen.push(meOf(S).metCount);
  }
  assert.deepEqual(seen, [0, 1, 2]);
  const foe = S.sides[1].mons[S.sides[1].active];
  const boosted = meanRoll(_internal.damageTable(c.X, S, meOf(S), foe, DC()));
  const flat = (() => { const T = _internal.cloneState(S); meOf(T).metCount = 0; return meanRoll(_internal.damageTable(c.X, T, meOf(T), T.sides[1].mons[T.sides[1].active], DC())); })();
  assert.ok(boosted > flat * 1.15, `count 2 table (${boosted}) above count 0 (${flat})`);
  const r = _internal.resolveTurn(c.X, S, act(c.X, meOf(S), 'earthquake'), act(c.X, foe, 'mirrorcoat'));
  for (const b of r) { assert.equal(meOf(b.S).metMove, 'earthquake'); assert.equal(meOf(b.S).metCount, 0); }
});

test('player: a miss keeps the count; a switch resets it; a live count reaches the root', () => {
  const c = ctx([CHOMP(), BENCH()]);
  c.me.metMove = 'stoneedge'; c.me.metCount = 2;
  const r = _internal.resolveTurn(c.X, c.T, act(c.X, c.me, 'stoneedge'), act(c.X, c.foe, 'mirrorcoat'));
  const counts = new Set(r.map((b) => meOf(b.S).metCount));
  assert.ok(counts.has(3) && counts.has(2), `hit 3 and miss 2: ${[...counts]}`);
  const S = r[0].S; const chomp = meOf(S);
  _internal.doSwitch(c.X, S, 0, 1);
  assert.equal(chomp.metMove, null); assert.equal(chomp.metCount, 0);
  const live = ctx([CHOMP(), BENCH()], V4_OPTS, (x) => { use(x, 'dragonclaw'); use(x, 'dragonclaw'); use(x, 'dragonclaw'); });
  assert.equal(live.me.metMove, 'dragonclaw'); assert.equal(live.me.metCount, 2);
});

test('player: a non-holder never counts; the knob off keeps today\'s player (no state, the live count)', () => {
  const plain = ctx([CHOMP(null), BENCH()]);
  const r = _internal.resolveTurn(plain.X, plain.T, act(plain.X, plain.me, 'dragonclaw'), act(plain.X, plain.foe, 'mirrorcoat'));
  for (const b of r) { assert.equal(meOf(b.S).metMove, null); assert.equal(meOf(b.S).metCount, 0); }
  const off = ctx([CHOMP(), BENCH()], { ...V4_OPTS, metronome: false }, (x) => { use(x, 'dragonclaw'); use(x, 'dragonclaw'); });
  assert.ok(off.x.p1.active[0].volatiles.metronome?.numConsecutive >= 1, 'the live battle has a count');
  assert.equal(off.me.metMove, null); assert.equal(off.me.metCount, 0);
  const r2 = _internal.resolveTurn(off.X, off.T, act(off.X, off.me, 'dragonclaw'), act(off.X, off.foe, 'mirrorcoat'));
  for (const b of r2) assert.equal(meOf(b.S).metMove, null);
  assert.ok(!_internal.signature(off.T).includes(',n'), 'no count in the signature with the knob off');
});

test('player: the knob parses (metronome=0, metronome=1) and rejects other values', () => {
  assert.equal(playerPolicyFor('expectimax2-v4?metronome=0').name, 'expectimax2-v4?metronome=0');
  assert.equal(playerPolicyFor('expectimax2-v4?metronome=1').name, 'expectimax2-v4?metronome=1');
  const invalid = (e) => e instanceof RequestError && e.kind === 'invalid_policy';
  for (const bad of ['expectimax2-v4?metronome=2', 'expectimax2-v4?metronome=', 'expectimax2-v4?metronome=on']) assert.throws(() => playerPolicyFor(bad), invalid, bad);
});
