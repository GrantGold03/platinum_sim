// 046 (v5 retune R1): the player's model clears a battler's move-hit record at the end of every action it takes, as the game
// does: BattleControllerPlayer_MoveEnd (battle_controller_player.c:3962) calls ClearFlags (:3986), which sets
// moveHit[attacker] = MOVE_NONE (:4389); the live tracker clears on |move| and |cant| (sim/ai/opponent.mjs:148, :152).
// Knob `hitClear`: off in v1/v2/v4 (today's behaviour, kept byte-identical), on as a candidate key and in v5 later.
// Each case seeds a record before the turn (the positive control: the knob-off arm keeps it).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { B, gd, leagueBattle } from './ai_fixtures.mjs';
import { _internal, makeContext, V4_OPTS } from '../policy/expectimax2.mjs';

const ON = { ...V4_OPTS, hitClear: true };
const OFF = V4_OPTS;
const SEEDED = 999; // a stand-in move id for "the last move that hit this battler"
// Flint's lead Houndoom (flamethrower, sludgebomb, darkpulse, sunnyday) is faster than a Lv 60 Bronzong.
const BRONZONG = () => B('bronzong', 60, ['flash_cannon', 'protect', 'rest', 'hypnosis'], 'ABILITY_LEVITATE');

function ctx(build, opts, setup) {
  const x = leagueBattle('elite_four_flint', [build]);
  const X = makeContext({ gd, battle: x.battle, side: x.p1, trainer: x.trainer }, opts);
  const T = _internal.cloneState(X.root);
  const me = T.sides[0].mons[T.sides[0].active], foe = T.sides[1].mons[T.sides[1].active];
  if (setup) setup({ T, me, foe });
  return { X, T, me, foe };
}
const act = (X, m, id) => _internal.moveAct(X, m, m.ref.moveSlots.findIndex((s) => s.id === id));
const rec = (id) => gd.moves[gd.fromSdMove.get(id)];
function run(build, opts, meMove, foeMove, setup) {
  const c = ctx(build, opts, setup);
  const pa = typeof meMove === 'function' ? meMove(c) : act(c.X, c.me, meMove);
  const oa = typeof foeMove === 'function' ? foeMove(c) : act(c.X, c.foe, foeMove);
  return _internal.resolveTurn(c.X, c.T, pa, oa);
}
// The foe's record after the turn, in every branch: on = cleared, off = still the seeded value. The player uses Rest at full HP
// (it fails and hits nothing), so no player hit sets the foe's record during the turn.
// The knob-off control is checked on the branches where the foe's move did not land (no hit recorded on the player; HP alone
// is not enough, since the player's Rest heals a hit back to full): a landed hit already clears the mover's record today
// (applyHit).
const untouched = (b) => b.S.moveHit[0] === 0;
function foeCase(name, foeMove, setup) {
  test(`hitClear: the foe's record is cleared after ${name}; off, it stays`, () => {
    const seed = (s) => { s.T.moveHit[1] = SEEDED; if (setup) setup(s); };
    const on = run(BRONZONG(), ON, 'rest', foeMove, seed);
    const off = run(BRONZONG(), OFF, 'rest', foeMove, seed).filter(untouched);
    assert.ok(on.length > 0 && off.length > 0);
    assert.ok(on.every((b) => b.S.moveHit[1] === 0), 'cleared with the knob on');
    assert.ok(off.every((b) => b.S.moveHit[1] === SEEDED), 'kept with the knob off (today)');
  });
}

foeCase('a turn asleep', 'flamethrower', ({ foe }) => { foe.status = 'slp'; foe.slp = 3; });
foeCase('a turn frozen (and after a thaw and a move)', 'sunnyday', ({ foe }) => { foe.status = 'frz'; });
foeCase('full paralysis (and a paralysed move)', 'sunnyday', ({ foe }) => { foe.status = 'par'; });
foeCase('a status move', 'sunnyday');
foeCase('a recharge turn', 'flamethrower', ({ foe }) => { foe.recharge = true; });
foeCase('a move with no effect (Sludge Bomb on a Steel type)', 'sludgebomb');
foeCase('a miss', 'flamethrower', ({ foe }) => { foe.boosts.accuracy = -6; });
foeCase('a charge turn (Solar Beam, no sun)', ({ X, foe }) => ({ kind: 'move', slot: 0, id: 'solarbeam', rec: rec('solarbeam') }));

test('hitClear: the foe\'s record is cleared after a move blocked by Protect; off, it stays', () => {
  const seed = (s) => { s.T.moveHit[1] = SEEDED; };
  const on = run(BRONZONG(), ON, 'protect', 'flamethrower', seed);
  const off = run(BRONZONG(), OFF, 'protect', 'flamethrower', seed);
  assert.ok(on.every((b) => b.S.moveHit[1] === 0));
  assert.ok(off.every((b) => b.S.moveHit[1] === SEEDED));
});

test('hitClear: the player\'s record is cleared after its move fails (Fake Out after its first turn out); off, it stays', () => {
  const ape = () => B('infernape', 60, ['fake_out', 'protect', 'nasty_plot', 'calm_mind'], 'ABILITY_BLAZE');
  const seed = (s) => { s.T.moveHit[0] = SEEDED; s.me.activeTurns = 2; };
  const on = run(ape(), ON, 'fakeout', 'sunnyday', seed);
  const off = run(ape(), OFF, 'fakeout', 'sunnyday', seed);
  assert.ok(on.every((b) => b.S.sides[1].mons[b.S.sides[1].active].hp === b.S.sides[1].mons[b.S.sides[1].active].maxhp), 'Fake Out fails');
  assert.ok(on.every((b) => b.S.moveHit[0] === 0));
  assert.ok(off.every((b) => b.S.moveHit[0] === SEEDED));
});

test('hitClear: a move with no target (the player fainted from its own recoil) still clears the foe\'s record', () => {
  // Crobat (faster) uses Brave Bird at 1 HP: it faints from the recoil, so the foe's Flamethrower has no target.
  const crobat = () => B('crobat', 60, ['brave_bird', 'protect', 'haze', 'roost'], 'ABILITY_INNER_FOCUS');
  const seed = (s) => { s.me.hp = 1; };
  const on = run(crobat(), ON, 'bravebird', 'flamethrower', seed);
  const off = run(crobat(), OFF, 'bravebird', 'flamethrower', seed);
  // the player fainted and the foe survived Brave Bird (a foe it knocked out takes no action: the not-alive case below)
  const fainted = (bs) => bs.filter((b) => b.S.sides[0].mons[b.S.sides[0].active].hp <= 0 && b.S.sides[1].mons[b.S.sides[1].active].hp > 0);
  assert.ok(fainted(on).length > 0, 'some branch has the player fainted by recoil');
  // Off: Brave Bird's hit set the foe's record and the foe's no-target turn left it; on: the foe's action cleared it.
  assert.ok(fainted(off).every((b) => b.S.moveHit[1] === rec('bravebird').id));
  assert.ok(fainted(on).every((b) => b.S.moveHit[1] === 0));
});

test('hitClear: a landed hit sets the target\'s record and clears the mover\'s, with the knob on or off', () => {
  for (const opts of [ON, OFF]) {
    const out = run(BRONZONG(), opts, 'rest', 'flamethrower', (s) => { s.T.moveHit[1] = SEEDED; });
    const hit = out.filter((b) => b.S.sides[0].mons[b.S.sides[0].active].hp < b.S.sides[0].mons[b.S.sides[0].active].maxhp);
    assert.ok(hit.length > 0);
    assert.ok(hit.every((b) => b.S.moveHit[0] === rec('flamethrower').id && b.S.moveHitBattler[0] === 1));
    assert.ok(out.every((b) => b.S.moveHit[1] === 0));
  }
});

test('hitClear: a battler that is not alive takes no action and its record is not cleared', () => {
  // Crobat (faster) knocks out a 1-HP Houndoom with Air Slash: the foe never acts; its record is the hit's.
  const crobat = () => B('crobat', 60, ['air_slash', 'protect', 'haze', 'roost'], 'ABILITY_INNER_FOCUS');
  const out = run(crobat(), ON, 'airslash', 'flamethrower', (s) => { s.foe.hp = 1; });
  const kod = out.filter((b) => b.S.sides[1].mons[b.S.sides[1].active].hp <= 0);
  assert.ok(kod.length > 0);
  assert.ok(kod.every((b) => b.S.moveHit[1] === rec('airslash').id));
});

test('hitClear: nothing but the record changes (same branches, probabilities and state with the knob on or off)', () => {
  // Branches that differ only in the record may merge with the knob on, so compare the probability mass per end state, the
  // record set to zero first.
  const mass = (bs) => {
    const m = new Map();
    for (const b of bs) {
      b.S.moveHit = b.S.moveHit.map(() => 0);
      const k = _internal.signature(b.S);
      m.set(k, (m.get(k) ?? 0) + b.p);
    }
    return [...m].map(([k, p]) => `${p.toFixed(12)}|${k}`).sort();
  };
  for (const [meMove, foeMove, setup] of [
    ['rest', 'sunnyday', (s) => { s.T.moveHit[1] = SEEDED; }],
    ['flashcannon', 'flamethrower', (s) => { s.T.moveHit[0] = SEEDED; s.T.moveHit[1] = SEEDED; }],
    ['rest', 'flamethrower', ({ foe, T }) => { foe.status = 'par'; T.moveHit[1] = SEEDED; }],
  ]) {
    const on = mass(run(BRONZONG(), ON, meMove, foeMove, setup));
    const off = mass(run(BRONZONG(), OFF, meMove, foeMove, setup));
    assert.deepEqual(on, off, `${meMove} / ${foeMove}`);
  }
});

test('hitClear: off in v4 by default', () => {
  assert.ok(!V4_OPTS.hitClear);
});
