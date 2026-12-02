// 037 (H5, the last battle items). Part 1: the battle engine against the game (spec FR-004; research R1, R2). Light Ball: a Pikachu
// holder's move power x2, both classes (battle_lib.c:6748). Big Root: a drain heal x(100 + 30)/100, rounded down, after the drain's own
// halving (subscript_drain_half_damage_dealt.s; big_root.json param 30). Part 2: the player (FR-001 to FR-003).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { B, gd, trainerByKey } from './ai_fixtures.mjs';
import { newBattle, opponentMembers, playerMember } from '../team.mjs';
import { RequestError, playerPolicyFor } from '../gauntlet.mjs';
import { _internal, makeContext, V4_OPTS } from '../policy/expectimax2.mjs';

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
// Lucian's Bronzong (Lv 54, slower than every holder below) replies with Calm Mind: no damage to the holder, no change to its defences
// that matters on the turn measured (the holder moves first; both sides are reset before each turn).
const vsBronzong = (builds, opts) => battleVs('elite_four_lucian', 'SPECIES_BRONZONG', builds, opts);
function turn(x, moveId, { holderHp } = {}) {
  const me = x.p1.active[0], foe = x.p2.active[0];
  foe.sethp(foe.maxhp);
  me.sethp(holderHp ?? me.maxhp);
  const meHp = me.hp, foeHp = foe.hp;
  const before = x.battle.log.length;
  x.battle.choose('p1', `move ${slotOf(me, moveId)}`);
  if (x.battle.p2.requestState === 'move') x.battle.choose('p2', `move ${slotOf(foe, 'calmmind')}`);
  const lines = x.battle.log.slice(before);
  const moved = lines.some((l) => l.startsWith('|move|p1a'));
  const missed = lines.some((l) => l.startsWith('|-miss|p1a'));
  return { dealt: foeHp - foe.hp, healed: me.hp - meHp, crit: lines.some((l) => l.startsWith('|-crit|p2a')), moved, missed, lines };
}

const PIKA = (item) => B('pikachu', 50, ['thunderbolt', 'thunder_punch', 'protect', 'agility'], 'ABILITY_STATIC', item);
const RAICHU = (item) => B('raichu', 50, ['thunderbolt', 'thunder_punch', 'protect', 'agility'], 'ABILITY_STATIC', item);
const ROSE = (item) => B('roserade', 50, ['giga_drain', 'protect', 'calm_mind', 'sludge_bomb'], 'ABILITY_NATURAL_CURE', item);

// the player's damage table for the holder's move against the lead (its 16 rolls and 16 critical rolls)
function playerRolls(build, moveId) {
  const x = vsBronzong([build]);
  const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, V4_OPTS);
  const T = _internal.cloneState(X.root);
  const me = T.sides[0].mons[T.sides[0].active], foe = T.sides[1].mons[T.sides[1].active];
  return _internal.damageTable(X, T, me, foe, gd.moves[gd.fromSdMove.get(moveId)]);
}

// ---- part 1: the engine -------------------------------------------------------------------------------------------
// Each engine hit is compared with the exact 16 rolls (critical hits with the 16 critical rolls), the target healed before every turn
// so no hit is capped by a KO (036's test-setup lessons).
function engineHitsInRolls(build, moveId, N = 120) {
  const d = playerRolls(build, moveId);
  let hits = 0, crits = 0;
  for (let n = 1; n <= N; n++) {
    const r = turn(vsBronzong([build], { seed: seedN(n) }), moveId);
    assert.ok(r.moved, r.lines.join('\n'));
    if (r.missed || r.dealt === 0) continue;
    const set = r.crit ? d.crolls : d.rolls;
    assert.ok(set.includes(r.dealt), `${build.species} ${moveId}: engine ${r.dealt} (crit ${r.crit}) not in ${set}`);
    hits++; if (r.crit) crits++;
  }
  return { hits, crits, rolls: d.rolls };
}

test('engine: a Light Ball Pikachu\'s damage, both classes, is the game\'s doubled power; a Raichu holder gets no change', () => {
  for (const mv of ['thunderbolt', 'thunderpunch']) {
    const lb = engineHitsInRolls(PIKA('light_ball'), mv), plain = engineHitsInRolls(PIKA(null), mv);
    console.log(`# Light Ball ${mv}: ${lb.hits} hits (${lb.crits} crit) in the doubled rolls ${lb.rolls[0]}-${lb.rolls[15]}; ` +
      `without: ${plain.hits} hits in ${plain.rolls[0]}-${plain.rolls[15]}`);
    assert.ok(lb.hits > 50 && plain.hits > 50);
    assert.ok(lb.rolls[15] > plain.rolls[15], 'control: the item changes the player\'s rolls');
    const r = engineHitsInRolls(RAICHU('light_ball'), mv), rp = playerRolls(RAICHU(null), mv);
    assert.deepEqual(r.rolls, rp.rolls, 'a Raichu holder: no doubling in the player');
  }
});

test('engine: a Big Root Giga Drain heals floor(max(1, floor(d/2)) x 130/100); without the root max(1, floor(d/2))', () => {
  let n1 = 0, n2 = 0;
  for (let n = 1; n <= 60; n++) {
    for (const item of ['big_root', null]) {
      const x = vsBronzong([ROSE(item)], { seed: seedN(n) });
      const r = turn(x, 'gigadrain', { holderHp: 20 });
      if (r.dealt === 0) continue;
      const half = Math.max(1, Math.floor(r.dealt / 2));
      assert.equal(r.healed, item ? Math.floor(half * 130 / 100) : half, `${item}: dealt ${r.dealt}\n${r.lines.join('\n')}`);
      if (item) n1++; else n2++;
    }
  }
  console.log(`# Big Root: ${n1} drains with the root, ${n2} without, all as the game`);
  assert.ok(n1 > 40 && n2 > 40);
});

// ---- part 2: the player --------------------------------------------------------------------------------------------
test('player: Light Ball doubles a Pikachu holder\'s power in the shared damage code (both classes); not a Raichu\'s', () => {
  for (const mv of ['thunderbolt', 'thunderpunch']) {
    const lb = playerRolls(PIKA('light_ball'), mv).rolls, plain = playerRolls(PIKA(null), mv).rolls;
    assert.ok(lb[15] > 1.8 * plain[15] && lb[15] < 2.2 * plain[15], `${mv}: ${lb[15]} vs ${plain[15]}`);
    assert.deepEqual(playerRolls(RAICHU('light_ball'), mv).rolls, playerRolls(RAICHU(null), mv).rolls);
  }
});

function drainBranches(item, opts = V4_OPTS) {
  const x = vsBronzong([ROSE(item)]);
  const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, opts);
  const T = _internal.cloneState(X.root);
  const me = T.sides[0].mons[T.sides[0].active], foe = T.sides[1].mons[T.sides[1].active];
  me.hp = 20;
  const act = (m, id) => _internal.moveAct(X, m, m.ref.moveSlots.findIndex((s) => s.id === id));
  const out = _internal.resolveTurn(X, T, act(me, 'gigadrain'), act(foe, 'calmmind'));
  return out.map((b) => {
    const m = b.S.sides[0].mons[b.S.sides[0].active], f = b.S.sides[1].mons[b.S.sides[1].active];
    return { dealt: foe.hp - f.hp, healed: m.hp - 20, maxhp: m.maxhp };
  });
}

test('player: a Big Root drain heals x130/100 after the halving; without the root or with bigRoot=0: today\'s heal', () => {
  const expect = (b, root) => {
    if (b.dealt === 0) return 0;
    const half = Math.max(1, Math.floor(b.dealt / 2));
    return Math.min(b.maxhp - 20, root ? Math.floor(half * 130 / 100) : half);
  };
  const on = drainBranches('big_root');
  assert.ok(on.some((b) => b.dealt > 0));
  for (const b of on) assert.equal(b.healed, expect(b, true), JSON.stringify(b));
  assert.ok(on.some((b) => b.dealt > 0 && expect(b, true) !== expect(b, false)), 'control: the root changes some heal');
  for (const b of drainBranches(null)) assert.equal(b.healed, expect(b, false), JSON.stringify(b));
  for (const b of drainBranches('big_root', { ...V4_OPTS, bigRoot: false })) assert.equal(b.healed, expect(b, false), JSON.stringify(b));
});

test('player: the bigRoot knob parses and rejects other values', () => {
  assert.equal(playerPolicyFor('expectimax2-v4?bigRoot=0').name, 'expectimax2-v4?bigRoot=0');
  assert.equal(playerPolicyFor('expectimax2-v4?bigRoot=1').name, 'expectimax2-v4?bigRoot=1');
  const invalid = (e) => e instanceof RequestError && e.kind === 'invalid_policy';
  assert.throws(() => playerPolicyFor('expectimax2-v4?bigRoot=2'), invalid);
  assert.throws(() => playerPolicyFor('expectimax2-v4?lightBall=0'), invalid);
});
