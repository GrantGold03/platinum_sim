// 033 (H4, Lum Berry). Part 1: the battle engine against the game (spec FR-005; research R1, R2). The game cures the holder's
// major status or confusion and consumes the berry in BattleSystem_TriggerHeldItemOnStatus (battle_lib.c:4967, the
// HOLD_EFFECT_STATUS_RESTORE case at :5052), called after every move's effects (battle_controller_player.c:3745) and in the
// end-of-turn checks after the Yawn step (:1683, then :1701). So: a status from a move is cured before the turn ends (no burn
// or poison damage), Rest's sleep is cured in the same action, Yawn's sleep is cured in the same end of turn. Showdown's
// lumberry (data/items.ts) eats on onAfterSetStatus and on onUpdate with a status or confusion. Part 2: the player's model
// (FR-001 to FR-003).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { B, gd, trainerByKey } from './ai_fixtures.mjs';
import { newBattle, opponentMembers, playerMember } from '../team.mjs';
import { RequestError, playerPolicyFor } from '../gauntlet.mjs';
import { _internal, makeContext, V4_OPTS } from '../policy/expectimax2.mjs';

const dedupe = (lines) => lines.filter((l, i, a) => l !== a[i - 1]);

// A League battle with the trainer's party reordered so `lead` (a SPECIES_ const) comes out first, optionally with a held
// item on that lead (the League holds no Lum; the opponent-held cases test confusion and side-effect cures on the engine).
function battleVs(trainerKey, lead, playerBuilds, { seed = 'sodium,' + '1'.repeat(32), leadItem } = {}) {
  const t = structuredClone(trainerByKey(trainerKey));
  const i = t.party.findIndex((m) => m.species === lead);
  assert.ok(i >= 0, `${trainerKey} has ${lead}`);
  t.party.unshift(...t.party.splice(i, 1));
  if (leadItem) t.party[0].held_item = leadItem;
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
const seedN = (n) => 'sodium,' + n.toString(16).padStart(32, '0');
const LUM_LINE = (side) => (l) => l.startsWith(`|-enditem|${side}a`) && l.includes('Lum Berry') && l.includes('[eat]');

// A bulky Lum holder that only uses non-damaging moves, so the turn shows the foe's status move alone.
const HOLDER = (item = 'lum_berry', moves = ['calm_mind', 'protect', 'rest', 'substitute']) =>
  B('blissey', 60, moves, 'ABILITY_NATURAL_CURE', item);

// Plays seeds until the foe's status move lands on the holder (the move can miss); returns that turn's lines.
function untilStatus(trainerKey, lead, foeMove, status, item = 'lum_berry') {
  for (let n = 1; n <= 40; n++) {
    const x = battleVs(trainerKey, lead, [HOLDER(item)], { seed: seedN(n) });
    const lines = turn(x, 'move 1', foeMove);
    if (lines.some((l) => l.startsWith(`|-status|p1a`) && l.includes(`|${status}`))) return { x, lines };
  }
  assert.fail(`${foeMove} never landed in 40 seeds`);
}

// ---- part 1: the engine -------------------------------------------------------------------------------------------
for (const [trainer, lead, move, status] of [
  ['elite_four_flint', 'SPECIES_FLAREON', 'willowisp', 'brn'],
  ['champion_cynthia', 'SPECIES_ROSERADE', 'toxic', 'tox'],
]) {
  test(`engine: ${move} on a Lum holder is cured in the same turn, with no end-of-turn ${status} damage`, () => {
    const { x, lines } = untilStatus(trainer, lead, move, status);
    const iStatus = lines.findIndex((l) => l.startsWith('|-status|p1a'));
    const iEat = lines.findIndex(LUM_LINE('p1'));
    const iCure = lines.findIndex((l) => l.startsWith('|-curestatus|p1a'));
    assert.ok(iStatus >= 0 && iEat > iStatus && iCure > iStatus, lines.join('\n'));
    assert.ok(!lines.some((l) => l.startsWith('|-damage|p1a') && l.includes(`[from] ${status === 'brn' ? 'brn' : 'psn'}`)), lines.join('\n'));
    assert.equal(x.p1.active[0].status, '');
    assert.equal(x.p1.active[0].item, '');
    // the control: without Lum the status sticks and costs HP at the end of the turn
    const plain = untilStatus(trainer, lead, move, status, null);
    assert.equal(plain.x.p1.active[0].status, status);
    assert.ok(plain.lines.some((l) => l.startsWith('|-damage|p1a') && l.includes('[from] ')), plain.lines.join('\n'));
  });
}

test('engine: Rest with Lum heals fully and wakes in the same action; the berry is gone', () => {
  const x = battleVs('elite_four_flint', 'SPECIES_FLAREON', [HOLDER()]);
  const me = x.p1.active[0];
  me.sethp(Math.floor(me.maxhp / 2));
  const lines = turn(x, `move ${slotOf(me, 'rest')}`, 'quickattack');
  assert.ok(lines.some((l) => l.startsWith('|-status|p1a') && l.includes('|slp')), lines.join('\n'));
  assert.ok(lines.some(LUM_LINE('p1')), lines.join('\n'));
  assert.equal(me.status, '');
  assert.equal(me.item, '');
  // the next turn it moves (not asleep)
  const next = turn(x, 'move 1', 'quickattack');
  assert.ok(next.some((l) => l.startsWith('|move|p1a') && l.includes('Calm Mind')), next.join('\n'));
});

test('engine: Yawn\'s sleep lands at the end of the next turn and is cured there; the holder then moves', () => {
  const x = battleVs('elite_four_bertha', 'SPECIES_HIPPOWDON', [HOLDER()]);
  const t1 = turn(x, 'move 1', 'yawn');
  assert.ok(t1.some((l) => l.startsWith('|-start|p1a') && l.includes('Yawn')), t1.join('\n'));
  const t2 = turn(x, 'move 1', 'yawn');
  const iSlp = t2.findIndex((l) => l.startsWith('|-status|p1a') && l.includes('|slp'));
  assert.ok(iSlp >= 0 && t2.findIndex(LUM_LINE('p1')) > iSlp, t2.join('\n'));
  assert.ok(t2.findIndex((l) => l.startsWith('|turn|')) > iSlp, 'cured before the next turn starts');
  const t3 = turn(x, 'move 1', 'yawn');
  assert.ok(t3.some((l) => l.startsWith('|move|p1a') && l.includes('Calm Mind')), t3.join('\n'));
});

// Side-effect status and confusion: the League has no Confuse Ray user, so Lum goes on the opponent's lead and our member
// inflicts them (Zap Cannon: 100% paralysis when it hits; Confuse Ray).
test('engine: a damaging move\'s side-effect status (Zap Cannon) is cured by Lum', () => {
  // Spiritomb (Ghost/Dark) leads: Zap Cannon is neutral on it, and a Lv 40 Magnezone does not knock it out.
  for (let n = 1; n <= 60; n++) {
    const x = battleVs('champion_cynthia', 'SPECIES_SPIRITOMB', [B('magnezone', 40, ['zap_cannon', 'protect', 'confuse_ray', 'metal_sound'], 'ABILITY_STURDY')], { seed: seedN(n), leadItem: 'ITEM_LUM_BERRY' });
    const lines = turn(x, 'move 1', 'darkpulse');
    if (!lines.some((l) => l.startsWith('|-status|p2a') && l.includes('|par'))) continue;
    assert.ok(lines.some(LUM_LINE('p2')), lines.join('\n'));
    assert.equal(x.p2.active[0].status, '');
    return;
  }
  assert.fail('Zap Cannon never paralysed in 60 seeds');
});

test('engine: confusion is cured by Lum', () => {
  for (let n = 1; n <= 20; n++) {
    const x = battleVs('champion_cynthia', 'SPECIES_MILOTIC', [B('magnezone', 70, ['confuse_ray', 'protect', 'zap_cannon', 'metal_sound'], 'ABILITY_STURDY')], { seed: seedN(n), leadItem: 'ITEM_LUM_BERRY' });
    const lines = turn(x, 'move 1', 'surf');
    if (!lines.some((l) => l.startsWith('|-start|p2a') && l.includes('confusion'))) continue;
    assert.ok(lines.some(LUM_LINE('p2')), lines.join('\n'));
    assert.ok(!x.p2.active[0].volatiles.confusion, 'confusion removed');
    return;
  }
  assert.fail('Confuse Ray never landed in 20 seeds');
});

test('engine: a status and confusion together are both cured by one berry', () => {
  // The game's HOLD_EFFECT_STATUS_RESTORE case cures status and confusion in one trigger (battle_lib.c:5052, the
  // status-plus-confusion branch). Set both on Spiritomb, then give it Lum; the next update eats it once.
  const x = battleVs('champion_cynthia', 'SPECIES_SPIRITOMB', [B('magnezone', 40, ['protect', 'metal_sound', 'zap_cannon', 'confuse_ray'], 'ABILITY_STURDY')]);
  const foe = x.p2.active[0];
  foe.setStatus('par');
  foe.addVolatile('confusion');
  foe.setItem('lumberry');
  const lines = turn(x, 'move 1', 'darkpulse');
  assert.equal(lines.filter(LUM_LINE('p2')).length, 1, lines.join('\n'));
  assert.equal(foe.status, '');
  assert.ok(!foe.volatiles.confusion, 'confusion removed');
  assert.equal(foe.item, '');
});

// ---- part 2: the player's model -------------------------------------------------------------------------------------
function ctx(trainerKey, lead, build, opts = V4_OPTS) {
  const x = battleVs(trainerKey, lead, [build]);
  const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, opts);
  const T = _internal.cloneState(X.root);
  return { x, X, T, me: T.sides[0].mons[T.sides[0].active], foe: T.sides[1].mons[T.sides[1].active] };
}
const act = (X, m, id) => _internal.moveAct(X, m, m.ref.moveSlots.findIndex((s) => s.id === id));
const meOf = (b) => b.S.sides[0].mons[b.S.sides[0].active];
const mass = (branches, pred) => branches.reduce((s, b) => s + (pred(meOf(b)) ? b.p : 0), 0);
const near = (a, b, msg) => assert.ok(Math.abs(a - b) < 1e-9, `${msg}: ${a} vs ${b}`);

for (const [trainer, lead, move, status, acc] of [
  ['elite_four_flint', 'SPECIES_FLAREON', 'willowisp', 'brn', 0.75],
  ['champion_cynthia', 'SPECIES_ROSERADE', 'toxic', 'tox', 0.85],
]) {
  test(`player: ${move} on a Lum holder leaves no status; the berry is used exactly where it lands; off, the status sticks`, () => {
    const c = ctx(trainer, lead, HOLDER());
    const on = _internal.resolveTurn(c.X, c.T, act(c.X, c.me, 'calmmind'), act(c.X, c.foe, move));
    near(mass(on, (m) => m.status !== ''), 0, 'no status');
    const used = mass(on, (m) => m.item === '');
    assert.ok(used > 0 && used <= acc + 1e-9, `berry used with p ${used} (hit chance at most ${acc})`);
    near(used + mass(on, (m) => m.item === 'lumberry'), 1, 'berry either used or kept');
    const d = ctx(trainer, lead, HOLDER(), { ...V4_OPTS, lum: false });
    const off = _internal.resolveTurn(d.X, d.T, act(d.X, d.me, 'calmmind'), act(d.X, d.foe, move));
    near(mass(off, (m) => m.status === status), used, 'off: the status sticks where it lands');
    near(mass(off, (m) => m.item === 'lumberry'), 1, 'off: the berry is never used');
  });
}

test('player: Rest with Lum ends the turn at full HP, awake, without the berry', () => {
  const c = ctx('elite_four_flint', 'SPECIES_FLAREON', HOLDER());
  c.me.hp = Math.floor(c.me.maxhp / 2);
  // the foe's Quick Attack goes first and sets no status (a faster Will-O-Wisp would use the berry before Rest)
  const out = _internal.resolveTurn(c.X, c.T, act(c.X, c.me, 'rest'), act(c.X, c.foe, 'quickattack'));
  for (const b of out) {
    const m = meOf(b);
    assert.equal(m.hp, m.maxhp);
    assert.equal(m.status, '');
    assert.equal(m.item, '');
    assert.equal(m.slp, 0);
  }
});

test('player: Yawn\'s sleep is cured when it lands; the berry is then gone', () => {
  const c = ctx('elite_four_bertha', 'SPECIES_HIPPOWDON', HOLDER());
  const t1 = _internal.resolveTurn(c.X, c.T, act(c.X, c.me, 'calmmind'), act(c.X, c.foe, 'yawn'));
  assert.ok(t1.every((b) => meOf(b).yawn > 0 && meOf(b).item === 'lumberry'), 'drowsy, berry kept');
  const S1 = t1[0].S;
  const t2 = _internal.resolveTurn(c.X, S1, act(c.X, meOf(t1[0]), 'calmmind'), act(c.X, S1.sides[1].mons[S1.sides[1].active], 'yawn'));
  for (const b of t2) {
    assert.equal(meOf(b).status, '');
    assert.equal(meOf(b).item, '');
  }
});

test('player: no landing keeps the berry (immune types, an existing status); a second status after the berry sticks', () => {
  const fire = ctx('elite_four_flint', 'SPECIES_FLAREON', B('rapidash', 60, ['agility', 'protect', 'rest', 'substitute'], 'ABILITY_FLASH_FIRE', 'lum_berry'));
  const r1 = _internal.resolveTurn(fire.X, fire.T, act(fire.X, fire.me, 'agility'), act(fire.X, fire.foe, 'willowisp'));
  near(mass(r1, (m) => m.item === 'lumberry'), 1, 'Fire type: Will-O-Wisp fails, berry kept');
  const steel = ctx('champion_cynthia', 'SPECIES_ROSERADE', B('bronzong', 60, ['calm_mind', 'protect', 'rest', 'hypnosis'], 'ABILITY_LEVITATE', 'lum_berry'));
  const r2 = _internal.resolveTurn(steel.X, steel.T, act(steel.X, steel.me, 'calmmind'), act(steel.X, steel.foe, 'toxic'));
  near(mass(r2, (m) => m.item === 'lumberry'), 1, 'Steel type: Toxic fails, berry kept');
  const par = ctx('elite_four_flint', 'SPECIES_FLAREON', HOLDER());
  par.me.status = 'par';
  const r3 = _internal.resolveTurn(par.X, par.T, act(par.X, par.me, 'calmmind'), act(par.X, par.foe, 'willowisp'));
  near(mass(r3, (m) => m.item === 'lumberry'), 1, 'already statused: berry kept');
  const gone = ctx('elite_four_flint', 'SPECIES_FLAREON', HOLDER());
  gone.me.item = '';
  const r4 = _internal.resolveTurn(gone.X, gone.T, act(gone.X, gone.me, 'calmmind'), act(gone.X, gone.foe, 'willowisp'));
  near(mass(r4, (m) => m.status === 'brn'), 0.75, 'no berry: the burn sticks where Will-O-Wisp lands');
});

test('player: the knob parses (lum=0, lum=1) and rejects other values', () => {
  assert.equal(playerPolicyFor('expectimax2-v4?lum=0').name, 'expectimax2-v4?lum=0');
  assert.equal(playerPolicyFor('expectimax2-v4?lum=1').name, 'expectimax2-v4?lum=1');
  const invalid = (e) => e instanceof RequestError && e.kind === 'invalid_policy';
  for (const bad of ['expectimax2-v4?lum=2', 'expectimax2-v4?lum=', 'expectimax2-v4?lum=yes']) assert.throws(() => playerPolicyFor(bad), invalid, bad);
});

