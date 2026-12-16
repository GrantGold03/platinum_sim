// 051 (v5 retune R3, do-nothing moves): the leaf's Full Restore weight `wFR` as a candidate key. The do-nothing loops come
// from the trainer's Full Restores: damage into Full Restore range (or a status) makes the trainer heal, and the spent Full
// Restore counted only wFR = 0.1 (specs/051-do-nothing-loops/research.md R1, R2). Without the key nothing changes (FR-005).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runGauntlet, PLAYER_POLICIES, playerPolicyFor } from '../gauntlet.mjs';
import { DECOMP_AI } from '../ai/opponent.mjs';
import { V5_OPTS, EXPECTIMAX2_V5, expectimax2v5, scoreActions, makeContext, _internal } from '../policy/expectimax2.mjs';
import { deriveSeed } from '../seeds.mjs';
import { gd } from './ai_fixtures.mjs';

const V5C = 'expectimax2-v4?kPly2=2&hitClear=1&horizon=1';
const TEAMS = JSON.parse(readFileSync(new URL('./wfr_positions.json', import.meta.url), 'utf8'));

test('051: wFR is a candidate key: a decimal 0 to 2 in steps of 0.05', () => {
  for (const v of ['0', '0.25', '0.5', '1', '1.0', '1.95', '2']) {
    assert.doesNotThrow(() => playerPolicyFor(`${V5C}&wFR=${v}`), `wFR=${v}`);
  }
  for (const v of ['-0.1', '2.05', '0.33', 'abc', '', '3', '0.125']) {
    assert.throws(() => playerPolicyFor(`${V5C}&wFR=${v}`), (e) => e.kind === 'invalid_policy' && /bad value for wFR/.test(e.message), `wFR=${v}`);
  }
  assert.throws(() => playerPolicyFor(`${V5C}&wFR=0.5&wFR=0.5`), (e) => e.kind === 'invalid_policy' && /repeated key wFR/.test(e.message));
});

// Full gauntlets, every battle and log line compared; heal's R0 seeds. The control: wFR=1 plays differently somewhere.
const play = (pol, i) => runGauntlet(gd, { team: TEAMS.heal, seed: deriveSeed('v5-r0|heal', i, 0), player_policy: pol,
  opponent_policy: DECOMP_AI, stop_on_loss: true, log: 'full', battle_style: 'shift' });
const strip = (r) => { const { player_policy, ...rest } = r; return rest; };

test('051: the v5 candidate with wFR=0.1 plays exactly as expectimax2-v5; wFR=1 differs', () => {
  let differs = 0;
  for (const i of [17, 18]) {
    const a = play(EXPECTIMAX2_V5, i);
    assert.deepEqual(strip(play(`${V5C}&wFR=0.1`, i)), strip(a), `seed ${i}`);
    if (JSON.stringify(strip(play(`${V5C}&wFR=1`, i))) !== JSON.stringify(strip(a))) differs++;
  }
  assert.ok(differs > 0, 'wFR=1 played identically on both seeds: the identity check would be vacuous');
});

// The diagnosis positions (research R1, R2): v5 plays the R0 gauntlet to the position, and the root is scored there.
function atPosition(team, i, trainer, turn, fn) {
  const probe = 'wfr-probe';
  let hit = false;
  PLAYER_POLICIES.set(probe, { ...expectimax2v5, name: probe, choose(ctx) {
    if (!hit && ctx.trainer.name === trainer && ctx.battle.turn === turn && ctx.request.active?.[0]) { hit = true; fn(ctx); }
    return expectimax2v5.choose(ctx);
  } });
  try {
    runGauntlet(gd, { team: TEAMS[team], seed: deriveSeed(`v5-r0|${team}`, i, 0), player_policy: probe, opponent_policy: DECOMP_AI,
      stop_on_loss: true, log: 'none', battle_style: 'shift' });
  } finally {
    PLAYER_POLICIES.delete(probe);
  }
  assert.ok(hit, `${team} ${i}: never reached ${trainer} turn ${turn}`);
}
const pick = (ctx, w) => {
  const { acts, scores } = scoreActions(ctx, { ...V5_OPTS, wFR: w }, EXPECTIMAX2_V5);
  let bi = 0;
  for (let k = 1; k < scores.length; k++) if (scores[k] > scores[bi]) bi = k;
  return acts[bi].id ?? acts[bi].choice;
};

test('051: Gardevoir against Lucian\'s Alakazam: Wish at 0.1, an attack from 0.25', () => {
  atPosition('heal', 17, 'Lucian', 7, (ctx) => {
    assert.equal(pick(ctx, 0.1), 'wish');
    for (const w of [0.25, 0.5, 0.75, 1]) assert.ok(['psychic', 'thunderbolt', 'magicalleaf'].includes(pick(ctx, w)), `wFR ${w}`);
  });
});

test('051: Blissey against Cynthia\'s Togekiss (rocks up): Stealth Rock to 0.5, Toxic from 0.75', () => {
  atPosition('stall', 22, 'Cynthia', 44, (ctx) => {
    for (const w of [0.1, 0.25, 0.5]) assert.equal(pick(ctx, w), 'stealthrock', `wFR ${w}`);
    for (const w of [0.75, 1]) assert.equal(pick(ctx, w), 'toxic', `wFR ${w}`);
  });
});

test('051: Roserade against Bertha\'s last Pokemon keeps playing around Full Restore range at every grid weight', () => {
  atPosition('stall', 11, 'Bertha', 9, (ctx) => {
    for (const w of [0.1, 0.25, 0.5, 0.75, 1]) assert.equal(pick(ctx, w), 'toxicspikes', `wFR ${w}`);
  });
});

test('051: the leaf is linear in wFR with a whole-number slope: the Full Restores the leaf keeps (US2 scenario 4)', () => {
  atPosition('heal', 17, 'Lucian', 7, (ctx) => {
    const leaf = (w) => { const X = makeContext(ctx, { ...V5_OPTS, horizon: 0, wFR: w }, EXPECTIMAX2_V5); return _internal.leafValue(X, X.root); };
    const base = leaf(0.1);
    const k = (base - leaf(1.1)) / 1.0;
    assert.ok(Math.abs(k - Math.round(k)) < 1e-9 && Math.round(k) >= 1, `slope ${k}: Lucian has a usable Full Restore here`);
    for (const w of [0, 0.25, 0.5, 2]) assert.ok(Math.abs(leaf(w) - (base - (w - 0.1) * Math.round(k))) < 1e-9, `wFR ${w}`);
  });
});
