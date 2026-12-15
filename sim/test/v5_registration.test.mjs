// 050 (v5 retune): `expectimax2-v5` is the reference (v4's model with kPly2 2) + 046's move-hit record (hitClear) + 047's
// one-turn horizon, registered by name. It must play exactly as the measured candidate `expectimax2-v4?kPly2=2&hitClear=1&horizon=1`,
// including the trainer-AI sample streams (seedName 'expectimax2-v4'). v1, v2, v4 and the default are unchanged (FR-006).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { runGauntlet, PLAYER_POLICIES, playerPolicyFor } from '../gauntlet.mjs';
import { DECOMP_AI } from '../ai/opponent.mjs';
import { makeExpectimax2, V1_OPTS, V2_OPTS, V4_OPTS, V5_OPTS, EXPECTIMAX2_V4, EXPECTIMAX2_V5, expectimax2v5 } from '../policy/expectimax2.mjs';
import { gd } from './ai_fixtures.mjs';
import { loadTeam } from '../bench.mjs';

const CANDIDATE = 'expectimax2-v4?kPly2=2&hitClear=1&horizon=1';

test('050: expectimax2-v5 is registered with the candidate\'s options and sample streams', () => {
  assert.equal(EXPECTIMAX2_V5, 'expectimax2-v5');
  assert.equal(expectimax2v5.name, EXPECTIMAX2_V5);
  assert.equal(PLAYER_POLICIES.get(EXPECTIMAX2_V5), expectimax2v5);
  assert.equal(playerPolicyFor(EXPECTIMAX2_V5), expectimax2v5);
  assert.deepEqual({ ...V5_OPTS }, { ...V4_OPTS, kPly2: 2, hitClear: true, horizon: 1, seedName: EXPECTIMAX2_V4 });
  assert.ok(Object.isFrozen(V5_OPTS));
});

test('050: v1, v2 and v4 options are unchanged', () => {
  assert.deepEqual({ ...V1_OPTS }, { koStop: false });
  assert.deepEqual({ ...V2_OPTS }, { koStop: true, wAlive: 0.25, wFR: 0.1 });
  assert.deepEqual({ ...V4_OPTS }, { koStop: true, wAlive: 0.25, wFR: 0.1, kRoot: 4, kPly2: 1, beam: 2, floor: 0.05, flinch: 'defend',
    weather: true, drainHeal: true, hazards: true });
});

// Two gauntlets, every battle and log line compared. The control: the same options seeded from the policy's own name play a
// different game, so the identity is not vacuous.
const play = (pol, seed) => runGauntlet(gd, { team: loadTeam('bench'), seed, player_policy: pol, opponent_policy: DECOMP_AI,
  stop_on_loss: false, trainers: ['aaron', 'bertha'], log: 'full' });
const strip = (r) => { const { player_policy, ...rest } = r; return rest; };

test('050: expectimax2-v5 plays exactly as the candidate; seeded from its own name it plays differently', () => {
  let differs = 0;
  const own = makeExpectimax2('expectimax2-v5-ownseed', { ...V5_OPTS, seedName: undefined });
  PLAYER_POLICIES.set(own.name, own);
  try {
    for (const seed of ['v5-reg-0', 'v5-reg-1']) {
      const a = play(EXPECTIMAX2_V5, seed), b = play(CANDIDATE, seed);
      assert.equal(a.player_policy, EXPECTIMAX2_V5);
      assert.equal(b.player_policy, CANDIDATE);
      assert.deepEqual(strip(a), strip(b), `seed ${seed}`);
      if (JSON.stringify(strip(play(own.name, seed))) !== JSON.stringify(strip(a))) differs++;
    }
  } finally {
    PLAYER_POLICIES.delete(own.name);
  }
  assert.ok(differs > 0, 'the own-seed control played identically on both seeds: the identity check would be vacuous');
});
