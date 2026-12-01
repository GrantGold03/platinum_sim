// 034 (H4, Choice items). Part 1: the battle engine against the game (spec FR-005, FR-015; research R1 to R3). The game locks a
// Choice holder once its move is announced (BattleControllerPlayer_UpdateMoveBuffers, battle_controller_player.c:3917: a miss or a
// failure locks; a turn lost to sleep, freeze, flinch or full paralysis does not; Struggle never locks), marks every other move
// invalid (battle_lib.c:2307) and clears the lock on switching out; Specs and Band multiply the stat by 150/100 (battle_lib.c:6724)
// and Scarf the speed by 15/10 in the turn-order comparison (battle_lib.c:1248). Showdown: choicespecs/choiceband/choicescarf and
// the choicelock condition. Part 2: the player's model of the lock (FR-001 to FR-004, FR-006).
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
const enabledMoves = (x) => x.p1.activeRequest.active[0].moves.filter((m) => !m.disabled).map((m) => m.id);

// Rotom with Specs (special attacks, a status move, a move that can miss); a bench member to switch to.
const ROTOM = (item = 'choice_specs', moves = ['thunderbolt', 'zap_cannon', 'thunder_wave', 'shadow_ball']) =>
  B('rotom', 50, moves, 'ABILITY_LEVITATE', item);
const BENCH = () => B('blissey', 60, ['calm_mind', 'protect', 'softboiled', 'seismic_toss'], 'ABILITY_NATURAL_CURE');
// Flint's Houndoom (Dark/Fire) leads; its Sunny Day does no damage.
const vsHoundoom = (builds, opts) => battleVs('elite_four_flint', 'SPECIES_HOUNDOOM', builds, opts);

// ---- part 1: the engine -------------------------------------------------------------------------------------------
test('engine: the first announced move locks a Specs holder; every other move is disabled', () => {
  const x = vsHoundoom([ROTOM(), BENCH()]);
  turn(x, `move ${slotOf(x.p1.active[0], 'thunderbolt')}`, 'sunnyday');
  assert.equal(x.p1.active[0].volatiles.choicelock?.move, 'thunderbolt');
  assert.deepEqual(enabledMoves(x), ['thunderbolt']);
});

test('engine: a status move locks too', () => {
  const x = vsHoundoom([ROTOM(), BENCH()]);
  turn(x, `move ${slotOf(x.p1.active[0], 'thunderwave')}`, 'sunnyday');
  assert.equal(x.p1.active[0].volatiles.choicelock?.move, 'thunderwave');
  assert.deepEqual(enabledMoves(x), ['thunderwave']);
});

test('engine: a move that misses locks (Zap Cannon, 50%)', () => {
  for (let n = 1; n <= 40; n++) {
    const x = vsHoundoom([ROTOM(), BENCH()], { seed: seedN(n) });
    const lines = turn(x, `move ${slotOf(x.p1.active[0], 'zapcannon')}`, 'sunnyday');
    if (!lines.some((l) => l.startsWith('|-miss|p1a'))) continue;
    assert.equal(x.p1.active[0].volatiles.choicelock?.move, 'zapcannon', lines.join('\n'));
    return;
  }
  assert.fail('Zap Cannon never missed in 40 seeds');
});

test('engine: a turn lost to full paralysis does not lock', () => {
  for (let n = 1; n <= 40; n++) {
    const x = vsHoundoom([ROTOM(), BENCH()], { seed: seedN(n) });
    x.p1.active[0].setStatus('par');
    const lines = turn(x, `move ${slotOf(x.p1.active[0], 'thunderbolt')}`, 'sunnyday');
    if (!lines.some((l) => l.startsWith('|cant|p1a') && l.includes('par'))) continue;
    assert.ok(!x.p1.active[0].volatiles.choicelock, lines.join('\n'));
    assert.equal(enabledMoves(x).length, 4);
    return;
  }
  assert.fail('no full paralysis in 40 seeds');
});

test('engine: switching out ends the lock', () => {
  const x = vsHoundoom([ROTOM(), BENCH()]);
  const rotom = x.p1.active[0];
  turn(x, `move ${slotOf(rotom, 'thunderbolt')}`, 'sunnyday');
  turn(x, 'switch 2', 'sunnyday');
  assert.ok(!rotom.volatiles.choicelock);
  turn(x, 'switch 2', 'sunnyday');
  assert.equal(enabledMoves(x).length, 4);
});

test('engine: a locked move without PP leaves Struggle, and Struggle does not lock another move', () => {
  const x = vsHoundoom([ROTOM(), BENCH()]);
  const rotom = x.p1.active[0];
  turn(x, `move ${slotOf(rotom, 'thunderbolt')}`, 'sunnyday');
  rotom.moveSlots[slotOf(rotom, 'thunderbolt') - 1].pp = 0;
  x.battle.makeRequest();
  const req = x.p1.activeRequest.active[0].moves;
  assert.deepEqual(req.map((m) => m.id), ['struggle'], JSON.stringify(req));
  const lines = turn(x, 'move 1', 'sunnyday');
  assert.ok(lines.some((l) => l.startsWith('|move|p1a') && l.includes('Struggle')), lines.join('\n'));
});

// Boosts: the engine's damage must be one of the game's rolls as the player's damage model (a port of the game's formula,
// battle_lib.c:6724) computes them, for Specs (Special Attack) and Band (Attack); a crit is skipped.
function engineDamageIsAGameRoll(build, moveId, foeMove) {
  let checked = 0, outsidePlain = 0;
  for (let n = 1; n <= 30 && checked < 5; n++) {
    const x = vsHoundoom([build], { seed: seedN(n) });
    const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, V4_OPTS);
    const T = _internal.cloneState(X.root);
    const me = T.sides[0].mons[T.sides[0].active], foe = T.sides[1].mons[T.sides[1].active];
    const rec = gd.moves[gd.fromSdMove.get(moveId)];
    const rolls = new Set(_internal.damageTable(X, T, me, foe, rec).rolls); // the game's 16 non-crit rolls (damageOutcomes buckets them)
    const T0 = _internal.cloneState(X.root); const me0 = T0.sides[0].mons[T0.sides[0].active]; me0.item = '';
    const plainRolls = new Set(_internal.damageTable(X, T0, me0, T0.sides[1].mons[T0.sides[1].active], rec).rolls); // without the item
    const before = x.p2.active[0].hp;
    const lines = turn(x, `move ${slotOf(x.p1.active[0], moveId)}`, foeMove);
    if (lines.some((l) => l.startsWith('|-crit|')) || !lines.some((l) => l.startsWith('|-damage|p2a'))) continue;
    if (x.p2.active[0].hp === 0 || lines.some((l) => l.startsWith('|faint|p2a'))) continue; // a knockout caps the HP lost
    const dealt = before - x.p2.active[0].hp;
    assert.ok(rolls.has(dealt), `${build.held_item}: engine ${dealt} not among the game's rolls ${[...rolls].sort((a, b) => a - b)}`);
    if (!plainRolls.has(dealt)) outsidePlain++;
    checked++;
  }
  assert.ok(checked >= 3, `only ${checked} non-crit hits`);
  assert.ok(outsidePlain > 0, 'positive control: the engine damage never left the no-item rolls, so the check cannot see the boost');
}
test('engine: Specs\' Special Attack x1.5 matches the game\'s rolls', () => {
  engineDamageIsAGameRoll(B('rotom', 50, ['shadow_ball', 'thunderbolt', 'protect', 'charge_beam'], 'ABILITY_LEVITATE', 'choice_specs'), 'shadowball', 'sunnyday');
});
test('engine: Band\'s Attack x1.5 matches the game\'s rolls', () => {
  engineDamageIsAGameRoll(B('garchomp', 30, ['earthquake', 'dragon_claw', 'protect', 'crunch'], 'ABILITY_SAND_VEIL', 'choice_band'), 'earthquake', 'sunnyday');
});

test('engine: Scarf\'s Speed x1.5 flips the turn order, and the player\'s turn-order prediction agrees', () => {
  let flipped = 0;
  for (let lv = 30; lv <= 70; lv += 2) {
    const first = {};
    for (const item of [null, 'choice_scarf']) {
      const x = vsHoundoom([B('rotom', lv, ['thunderbolt', 'protect', 'shadow_ball', 'charge_beam'], 'ABILITY_LEVITATE', item)]);
      const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, V4_OPTS);
      const pred = _internal.speedInfo(X, X.root).pFirst;
      const lines = turn(x, 'move 1', 'darkpulse');
      const moves = lines.filter((l) => l.startsWith('|move|'));
      const engineFirst = moves[0]?.startsWith('|move|p1a') ? 1 : 0;
      if (pred !== 0.5) assert.equal(pred, engineFirst, `Lv ${lv} ${item}: player predicts ${pred}, engine ${engineFirst}`);
      first[item ?? 'none'] = engineFirst;
    }
    if (first.none === 0 && first.choice_scarf === 1) flipped++;
  }
  assert.ok(flipped > 0, 'no level where Scarf flips the order (positive control)');
});

// ---- part 2: the player's model -------------------------------------------------------------------------------------
function ctx(builds, opts = V4_OPTS, setup) {
  const x = vsHoundoom(builds);
  if (setup) setup(x);
  const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, opts);
  const T = _internal.cloneState(X.root);
  return { x, X, T, me: T.sides[0].mons[T.sides[0].active], foe: T.sides[1].mons[T.sides[1].active] };
}
const act = (X, m, id) => _internal.moveAct(X, m, m.ref.moveSlots.findIndex((s) => s.id === id));
const meOf = (S) => S.sides[0].mons[S.sides[0].active];

test('player: after a Specs holder\'s move, the second ply offers only that move', () => {
  const c = ctx([ROTOM(), BENCH()]);
  const out = _internal.resolveTurn(c.X, c.T, act(c.X, c.me, 'thunderbolt'), act(c.X, c.foe, 'sunnyday'));
  const slot = c.me.ref.moveSlots.findIndex((s) => s.id === 'thunderbolt');
  for (const b of out) {
    assert.equal(meOf(b.S).choiceSlot, slot);
    const acts = _internal.playerMoveActs(c.X, b.S);
    assert.deepEqual(acts.map((a) => a.id), ['thunderbolt']);
  }
  assert.equal(_internal.playerMoveActs(c.X, c.T).length, 4, 'before moving: free');
});

test('player: a switch frees the lock; a non-holder never locks; the knob off never locks', () => {
  const c = ctx([ROTOM(), BENCH()]);
  const S = _internal.resolveTurn(c.X, c.T, act(c.X, c.me, 'thunderbolt'), act(c.X, c.foe, 'sunnyday'))[0].S;
  const rotom = meOf(S);
  _internal.doSwitch(c.X, S, 0, 1);
  assert.equal(rotom.choiceSlot, -1);
  const plain = ctx([ROTOM(null), BENCH()]);
  const S2 = _internal.resolveTurn(plain.X, plain.T, act(plain.X, plain.me, 'thunderbolt'), act(plain.X, plain.foe, 'sunnyday'))[0].S;
  assert.equal(meOf(S2).choiceSlot, -1);
  assert.equal(_internal.playerMoveActs(plain.X, S2).length, 4);
  const off = ctx([ROTOM(), BENCH()], { ...V4_OPTS, choiceLock: false });
  const S3 = _internal.resolveTurn(off.X, off.T, act(off.X, off.me, 'thunderbolt'), act(off.X, off.foe, 'sunnyday'))[0].S;
  assert.equal(meOf(S3).choiceSlot, -1);
  assert.equal(_internal.playerMoveActs(off.X, S3).length, 4);
});

test('player: a lock in the live battle reaches the root', () => {
  const c = ctx([ROTOM(), BENCH()], V4_OPTS, (x) => turn(x, `move ${slotOf(x.p1.active[0], 'shadowball')}`, 'sunnyday'));
  assert.equal(c.me.choiceSlot, c.me.ref.moveSlots.findIndex((s) => s.id === 'shadowball'));
  assert.deepEqual(_internal.playerMoveActs(c.X, c.T).map((a) => a.id), ['shadowball']);
});

test('player: with the knob off, a live lock is ignored too (the player as before 034)', () => {
  const c = ctx([ROTOM(), BENCH()], { ...V4_OPTS, choiceLock: false }, (x) => turn(x, `move ${slotOf(x.p1.active[0], 'shadowball')}`, 'sunnyday'));
  assert.ok(c.x.p1.active[0].volatiles.choicelock, 'the live battle is locked');
  assert.equal(c.me.choiceSlot, -1);
  assert.equal(_internal.playerMoveActs(c.X, c.T).length, 4);
});

test('player: no PP on the locked move gives Struggle, which the model can carry out', () => {
  const c = ctx([ROTOM(), BENCH()]);
  const slot = c.me.ref.moveSlots.findIndex((s) => s.id === 'thunderbolt');
  c.me.choiceSlot = slot;
  c.me.pp[slot] = 0;
  const acts = _internal.playerMoveActs(c.X, c.T);
  assert.deepEqual(acts.map((a) => a.id), ['struggle']);
  const hp = c.foe.hp;
  const out = _internal.resolveTurn(c.X, c.T, acts[0], act(c.X, c.foe, 'sunnyday'));
  assert.ok(out.some((b) => b.S.sides[1].mons[b.S.sides[1].active].hp < hp), 'Struggle dealt damage');
  for (const b of out) assert.equal(meOf(b.S).choiceSlot, slot, 'Struggle does not move the lock');
});

test('player: a turn lost to sleep does not lock', () => {
  const c = ctx([ROTOM(), BENCH()]);
  c.me.status = 'slp'; c.me.slp = 3;
  const out = _internal.resolveTurn(c.X, c.T, act(c.X, c.me, 'thunderbolt'), act(c.X, c.foe, 'sunnyday'));
  for (const b of out) assert.equal(meOf(b.S).choiceSlot, -1);
});

// 034 FR-001a (research R4b): a locked holder may switch on the second ply; nobody else gets a second-ply switch.
function qOf(X, S, a) { // one second-ply action's value, as valuePly2 computes it
  const opp = _internal.predictOpponent(X, S, 'p2', X.opts.kPly2);
  let q = 0;
  for (const { p, act: o } of opp) for (const br of _internal.resolveTurn(X, S, a, o)) q += p * br.p * _internal.leafValue(X, br.S);
  return q;
}
test('player: a locked holder may switch on the second ply, and a switch wins when the locked move is useless', () => {
  // Rotom locked to Thunderbolt against Bertha's Hippowdon (Ground: Thunderbolt does nothing; Crunch hits Rotom super-effectively)
  const x = battleVs('elite_four_bertha', 'SPECIES_HIPPOWDON', [ROTOM(), BENCH()]);
  const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, V4_OPTS);
  const S = _internal.cloneState(X.root);
  const rotom = meOf(S);
  rotom.choiceSlot = rotom.ref.moveSlots.findIndex((s) => s.id === 'thunderbolt');
  rotom.hp = Math.floor(rotom.maxhp * 0.3);
  const acts = _internal.ply2Acts(X, S);
  assert.deepEqual(acts.map((a) => a.kind === 'switch' ? `switch ${a.idx}` : a.id), ['thunderbolt', 'switch 1']);
  const locked = qOf(X, S, acts[0]), sw = qOf(X, S, acts[1]);
  const v = _internal.valuePly2(X, _internal.cloneState(S));
  assert.ok(sw > locked, `the switch (${sw}) beats the useless locked move (${locked})`);
  assert.ok(Math.abs(v - Math.max(locked, sw)) < 1e-9, `valuePly2 ${v} is the best of the two`);
});
test('player: an unlocked holder and a non-holder get no second-ply switch', () => {
  const c = ctx([ROTOM(), BENCH()]);
  assert.ok(_internal.ply2Acts(c.X, c.T).every((a) => a.kind === 'move'), 'unlocked Specs holder: moves only');
  const plain = ctx([ROTOM(null), BENCH()]);
  const S = _internal.resolveTurn(plain.X, plain.T, act(plain.X, plain.me, 'thunderbolt'), act(plain.X, plain.foe, 'sunnyday'))[0].S;
  assert.ok(_internal.ply2Acts(plain.X, S).every((a) => a.kind === 'move'), 'non-holder after a move: moves only');
});

test('player: the knob parses (choiceLock=0, choiceLock=1) and rejects other values', () => {
  assert.equal(playerPolicyFor('expectimax2-v4?choiceLock=0').name, 'expectimax2-v4?choiceLock=0');
  assert.equal(playerPolicyFor('expectimax2-v4?choiceLock=1').name, 'expectimax2-v4?choiceLock=1');
  const invalid = (e) => e instanceof RequestError && e.kind === 'invalid_policy';
  for (const bad of ['expectimax2-v4?choiceLock=2', 'expectimax2-v4?choiceLock=', 'expectimax2-v4?choiceLock=on']) assert.throws(() => playerPolicyFor(bad), invalid, bad);
});
