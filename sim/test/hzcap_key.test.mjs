// 053 (fix H = 4's heal loss): the race-capped horizon `hzCap` as a candidate key. H = 4's one-sided horizon credits four turns
// of residuals (Leech Seed, Toxic, healing) in which nobody attacks; with hzCap=k the horizon runs min(H, max(1, floor(t) + k))
// steps, t the expected turns until either active is knocked out by the other's best attack (specs/053-h4-heal-fix/research.md R4,
// evidence/diag.md). Without the key nothing changes (FR-003).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runGauntlet, PLAYER_POLICIES, playerPolicyFor } from '../gauntlet.mjs';
import { DECOMP_AI } from '../ai/opponent.mjs';
import { V1_OPTS, V2_OPTS, V4_OPTS, V5_OPTS, EXPECTIMAX2_V5, scoreActions } from '../policy/expectimax2.mjs';
import { deriveSeed } from '../seeds.mjs';
import { gd } from './ai_fixtures.mjs';

const H4 = 'expectimax2-v4?kPly2=2&hitClear=1&horizon=4';
const TEAMS = JSON.parse(readFileSync(new URL('./wfr_positions.json', import.meta.url), 'utf8'));
const play = (pol, team, i) => runGauntlet(gd, { team: TEAMS[team], seed: deriveSeed(`v5-r0|${team}`, i, 0), player_policy: pol,
  opponent_policy: DECOMP_AI, stop_on_loss: true, log: 'full', battle_style: 'shift' });

test('053: hzCap is a candidate key taking 0, 1 or 2 only', () => {
  for (const v of ['0', '1', '2']) assert.doesNotThrow(() => playerPolicyFor(`${H4}&hzCap=${v}`), `hzCap=${v}`);
  for (const v of ['3', '-1', '0.5', 'abc', '', '01']) {
    assert.throws(() => playerPolicyFor(`${H4}&hzCap=${v}`), (e) => e.kind === 'invalid_policy' && /bad value for hzCap/.test(e.message), `hzCap=${v}`);
  }
  assert.throws(() => playerPolicyFor(`${H4}&hzCap=0&hzCap=1`), (e) => e.kind === 'invalid_policy' && /repeated key hzCap/.test(e.message));
});

test('053: no named player has hzCap', () => {
  for (const [n, o] of [['v1', V1_OPTS], ['v2', V2_OPTS], ['v4', V4_OPTS], ['v5', V5_OPTS]]) assert.ok(!('hzCap' in o), n);
});

// Battle log hashes of H = 4 recorded from the code before hzCap existed (2026-12-18, sim_code_hash sha256:d136a6b8...).
const BEFORE = {
  'heal 0': ['5f854494f6a763fcaae7db48eb604e6fa19715d43793a09c499404e0ec36cc93', '0eeaee6fce2952570b49e8fa749e636869c621a9852bf5027a73fe069673a18f',
    '928be4bc73fa1bdcb7c845d5f2194b8ab10f529ff0ef317eeaaf475fb95977a0', '2e1e44118b19ecacf3c6d374d23fb0037fa3a435ecd61cbe52e672c9b48e804f',
    '497680fad059400980b5ac74cf390a4c70bc4c78b58fdb5cca459a4df1564fdb'],
  'heal 1': ['4dbe5bb569173b8c7bb4cf66ffba8deb831b44029346e3223821d1dbcd303e84', 'b15fd5ca1ef0d8ad28012a527e48d446edab24b3039daaac620118e00ad3c35c',
    '740c427636c569fba9b2e72cb3f0d3e1ea7644718d32340922871e45f225362c', '691e82c28df3b145cad54fbb16f673018406505673ef39a147578cb6f4413fed',
    'b6bf4734bf72707a44e6383da94a98a35a32e8582891cf3669f6d1df5f04de06'],
  'stall 0': ['3219d7e85b12f8e3175874ddcc493b79c2c73f9cb393ab2354c46b11b53b9b2d', '996961150f887e7973d724914867e07e8f07ae54a9ecfeea6801595eb8372f81',
    '9b7cc49398a92290b608eb2f25f5531ba296ecc124bff64e8a46f75d1807f714', 'dc68b1fb723c0566925c8d1ac06d8a1f01712402cf188c111f17fa46653ea25b',
    '7db59bb7b0cc381417b5b92a07cd2e37e17692acce16b7b0efc7bfbb8bb1237e'],
};

test('053: H = 4 without hzCap plays exactly as before; hzCap=0 plays differently', () => {
  let differs = 0;
  for (const [k, want] of Object.entries(BEFORE)) {
    const [team, i] = k.split(' ');
    const got = play(H4, team, +i).battles.map((b) => b.log_hash.replace('sha256:', ''));
    assert.deepEqual(got, want, k);
    const capped = play(`${H4}&hzCap=0`, team, +i).battles.map((b) => b.log_hash.replace('sha256:', ''));
    if (JSON.stringify(capped) !== JSON.stringify(want)) differs++;
  }
  assert.ok(differs > 0, 'hzCap=0 played identically everywhere: the identity check would be vacuous');
});

// diag.md section 5, T1: heal R0 gauntlet 0, H = 4's own play, Cynthia turn 1, Roserade vs Spiritomb (both full HP).
test('053: at the Roserade vs Spiritomb position hzCap=0 prefers Grass Knot; H = 4 alone prefers Leech Seed', () => {
  const probe = 'hzcap-probe';
  const inner = playerPolicyFor(H4);
  let seen = null;
  PLAYER_POLICIES.set(probe, { ...inner, name: probe, choose(ctx, ...rest) {
    if (!seen && ctx.trainer.name === 'Cynthia' && ctx.battle.turn === 1 && ctx.request.active?.[0]) {
      const best = (o) => {
        const { acts, scores } = scoreActions(ctx, o, EXPECTIMAX2_V5);
        const by = Object.fromEntries(acts.map((a, j) => [a.id ?? `${a.kind}${a.idx}`, scores[j]]));
        return by;
      };
      seen = { h4: best({ ...V5_OPTS, horizon: 4 }), cap: best({ ...V5_OPTS, horizon: 4, hzCap: 0 }),
        mon: ctx.battle.sides[0].active[0].species.name, foe: ctx.battle.sides[1].active[0].species.name };
    }
    return inner.choose(ctx, ...rest);
  } });
  try {
    runGauntlet(gd, { team: TEAMS.heal, seed: deriveSeed('v5-r0|heal', 0, 0), player_policy: probe, opponent_policy: DECOMP_AI,
      stop_on_loss: true, log: 'none', battle_style: 'shift' });
  } finally {
    PLAYER_POLICIES.delete(probe);
  }
  assert.ok(seen, 'never reached Cynthia turn 1');
  assert.equal(seen.mon, 'Roserade');
  assert.equal(seen.foe, 'Spiritomb');
  assert.ok(seen.h4.leechseed > seen.h4.grassknot, `H = 4: leechseed ${seen.h4.leechseed} vs grassknot ${seen.h4.grassknot}`);
  assert.ok(seen.cap.leechseed < seen.cap.grassknot, `hzCap=0: leechseed ${seen.cap.leechseed} vs grassknot ${seen.cap.grassknot}`);
});
