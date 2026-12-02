// Feature 038 (specs/038-exact-policy-speedups): exact battle-player speedups.
// US1 (F): the end-state merge builds full signatures only for branches whose cheap pre-key repeats in the call; the result
// (branches, weights, order) equals today's. US2 (E) and US3 (I) add their tests below. The control mode (PLATSIM_X2_CHECK=1)
// runs in a child process on one battle per policy, as 016's CHECK mode test does.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { _mergeForTest } from '../policy/expectimax2.mjs';

const { mergeBranches, mergeReference, preKey, signature } = _mergeForTest;

const mon = (idx, hp, extra = {}) => ({ idx, hp, status: '', slp: 0, tox: 0, item: '', recharge: false, charging: '', yawn: 0,
  choiceSlot: -1, metMove: '', metCount: 0, boosts: {}, lastMoveId: 0, ...extra });
const state = (hp0, hp1, bench0 = 50, turn = 3) => ({
  turn,
  sides: [{ active: 0, sc: {}, mons: [mon(0, hp0), mon(1, bench0)] }, { active: 0, sc: {}, mons: [mon(0, hp1)] }],
  items: { trainerItems: [] }, moveHit: [],
});
const br = (p, S) => ({ p, S });
const snapshot = (list) => list.map((b) => ({ b, p: b.p }));

test('038 F: equal pre-keys with different full signatures stay separate; equal signatures merge into the first position', () => {
  const a = br(0.25, state(10, 20, 50)), b = br(0.25, state(10, 20, 40)); // same pre-key, a benched mon's HP differs
  assert.equal(preKey(a.S), preKey(b.S));
  assert.notEqual(signature(a.S), signature(b.S));
  const c = br(0.125, state(10, 20, 50)); // same full signature as a
  const d = br(0.375, state(5, 20, 50)); // unique pre-key
  const out = [d, a, br(0, state(1, 1)), b, c];
  const ref = mergeReference(out);
  const res = mergeBranches(out);
  assert.deepEqual(res, [d, a, b]);
  assert.deepEqual(res.map((x) => x.p), ref.map((x) => x.p));
  assert.deepEqual(res, ref.map((x) => x.b));
  assert.equal(a.p, 0.375);
});

test('038 F: a single live branch and no live branch; a fainted (no active) side', () => {
  const a = br(1, state(10, 20));
  assert.deepEqual(mergeBranches([br(0, state(1, 1)), a]), [a]);
  assert.deepEqual(mergeBranches([br(0, state(1, 1))]), []);
  const S = state(10, 20); S.sides[1].active = -1;
  assert.equal(preKey(S), '3|0,10,|-1');
});

test('038 F: random lists match the reference exactly (weights, objects, order)', () => {
  let seed = 7;
  const rnd = () => ((seed = (Math.imul(seed, 1103515245) + 12345) >>> 0) / 2 ** 32);
  for (let t = 0; t < 500; t++) {
    const n = 1 + Math.floor(rnd() * 12);
    const mk = () => Array.from({ length: n }, (_, i) => br(rnd() < 0.1 ? 0 : rnd() / n, state(1 + Math.floor(rnd() * 3), 5, 40 + Math.floor(rnd() * 2), 3)));
    const seedAt = seed;
    const out1 = mk();
    seed = seedAt;
    const out2 = mk();
    const ref = mergeReference(out1);
    const res = mergeBranches(out2);
    assert.equal(res.length, ref.length);
    res.forEach((b, i) => { assert.equal(out2.indexOf(b), out1.indexOf(ref[i].b)); assert.equal(b.p, ref[i].p); });
  }
});

async function runChild(script, env) {
  const { spawnSync } = await import('node:child_process');
  return spawnSync(process.execPath, ['--input-type=module', '-e', script], { env: { ...process.env, ...env }, encoding: 'utf8', timeout: 600000 });
}
const url = (p) => JSON.stringify(new URL(p, import.meta.url).href);

test('038 control mode: one Aaron battle per policy checks every fast path against today\'s computation (0 mismatches)', async () => {
  const script = `
    import { gd } from ${url('./ai_fixtures.mjs')};
    import { runGauntlet } from ${url('../gauntlet.mjs')};
    import { benchRequests } from ${url('../bench.mjs')};
    import { X2_CHECK_STATS } from ${url('../policy/expectimax2.mjs')};
    for (const policy of ['expectimax2-v4', 'expectimax2-v2', 'expectimax2-v1']) {
      const [req] = benchRequests({ n: 1, teams: ['bench'], trainers: ['aaron'], policy });
      runGauntlet(gd, req);
    }
    console.log(JSON.stringify(X2_CHECK_STATS));
  `;
  const on = await runChild(script, { PLATSIM_X2_CHECK: '1', PLATSIM_AI_FREEZE: '1', PLATSIM_AI_CHECK: '' });
  assert.equal(on.status, 0, on.stderr);
  const stats = JSON.parse(on.stdout.trim().split('\n').pop());
  assert.ok(stats.mergeChecks > 0, `mergeChecks ${stats.mergeChecks}`);
  assert.equal(stats.mismatches, 0);
});
