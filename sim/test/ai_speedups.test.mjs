// Feature 039 (specs/039-exact-ai-speedups): exact trainer-AI speedups.
// US1 (D): the hot routines read their constant names from records resolved once per constants table (constants.mjs hoisted).
// Every record field must equal Constants.get of its name; a second table gets its own record. US2 (H) tests follow.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { B, gd, leagueBattle } from './ai_fixtures.mjs';
import { createAdapter } from '../ai/adapter.mjs';
import { runGauntlet } from '../gauntlet.mjs';
import { benchRequests } from '../bench.mjs';
import { Constants, hoisted, loadConstants } from '../ai/constants.mjs';

// Every field of every record built on table C equals C.get(field); returns the number of fields checked.
function checkRecords(C) {
  let n = 0;
  for (const [build, rec] of C.hoistedRecords ?? []) {
    assert.ok(Object.isFrozen(rec), `${build.name} record frozen`);
    for (const [name, v] of Object.entries(rec)) {
      assert.equal(v, C.get(name), `${build.name}.${name}`);
      n++;
    }
  }
  return n;
}

test('039 D: after one Aaron battle per policy, every hoisted record field equals Constants.get (four modules)', () => {
  for (const policy of ['expectimax2-v4', 'expectimax2-v2', 'expectimax2-v1']) {
    const [req] = benchRequests({ n: 1, teams: ['bench'], trainers: ['aaron'], policy });
    runGauntlet(gd, req);
  }
  const C = loadConstants();
  const builders = [...C.hoistedRecords.keys()].map((b) => b.name).sort();
  assert.deepEqual(builders, ['adapterConsts', 'battlerConsts', 'calcdamageConsts', 'chooseConsts']);
  const n = checkRecords(C);
  assert.ok(n >= 140, `${n} fields checked`);
});

test('039 D: a second table gets its own record; the positive control catches a wrong field', () => {
  const warm = loadConstants();
  const cold = new Constants(warm.root);
  cold.defs = warm.defs; cold.lists = warm.lists;
  const build = (C) => ({ ABILITY_KLUTZ: C.get('ABILITY_KLUTZ'), MOVE_JUDGMENT: C.get('MOVE_JUDGMENT') });
  const a = hoisted(warm, build), b = hoisted(cold, build);
  assert.notEqual(a, b);
  assert.equal(hoisted(warm, build), a, 'cached per table (the other table in between)');
  assert.deepEqual(a, b);
  checkRecords(cold);
  const bad = (C) => ({ ABILITY_KLUTZ: C.get('ABILITY_KLUTZ') + 1 });
  hoisted(cold, bad);
  assert.throws(() => checkRecords(cold), /bad\.ABILITY_KLUTZ/);
});

// US2 (H): moveEffectsMask and battlerAbility memoised per decision and per battler.
test('039 H: reads are memoised within a decision and dropped by beginDecision (a new Ingrain / Gastro Acid is seen)', () => {
  const { battle, p1 } = leagueBattle('elite_four_aaron', [B('garchomp', 58, ['earthquake', 'dragon_claw', 'crunch', 'fire_fang'], 'ABILITY_SAND_VEIL')]);
  const ai = createAdapter(battle);
  ai.beginDecision();
  const mask0 = ai.moveEffectsMask(0), abil0 = ai.battlerAbility(0);
  assert.equal(ai.moveEffectsMask(0), mask0);
  assert.ok(ai.cacheStats.readHits >= 1);
  const mon = p1.active[0];
  mon.addVolatile('ingrain');
  mon.addVolatile('gastroacid');
  assert.equal(ai.moveEffectsMask(0), mask0, 'within the decision: the memo (the AI does not change state mid-decision)');
  ai.beginDecision();
  const C = loadConstants();
  const mask1 = ai.moveEffectsMask(0);
  assert.ok(mask1 & C.get('MOVE_EFFECT_INGRAIN'), 'next decision: Ingrain seen');
  assert.ok(mask1 & C.get('MOVE_EFFECT_ABILITY_SUPPRESSED'), 'next decision: Gastro Acid seen');
  assert.equal(ai.battlerAbility(0), C.get('ABILITY_NONE'));
  assert.notEqual(abil0, C.get('ABILITY_NONE'));
  assert.equal(ai.moveEffectsMask(0), ai.moveEffectsMaskFresh(0));
  assert.equal(ai.battlerAbility(2), ai.battlerAbilityFresh(2), 'an empty slot in singles');
});

async function runChild(script, env) {
  const { spawnSync } = await import('node:child_process');
  return spawnSync(process.execPath, ['--input-type=module', '-e', script], { env: { ...process.env, ...env }, encoding: 'utf8', timeout: 600000 });
}
const url = (p) => JSON.stringify(new URL(p, import.meta.url).href);

test('039 H: CHECK mode on one Aaron battle per policy (read hits compared, 0 mismatches); a corrupted read memo is reported; off by default', async () => {
  const clean = `
    import { gd } from ${url('./ai_fixtures.mjs')};
    import { runGauntlet } from ${url('../gauntlet.mjs')};
    import { benchRequests } from ${url('../bench.mjs')};
    import { CHECK_STATS } from ${url('../ai/adapter.mjs')};
    for (const policy of ['expectimax2-v4', 'expectimax2-v2', 'expectimax2-v1']) {
      const [req] = benchRequests({ n: 1, teams: ['bench'], trainers: ['aaron'], policy });
      runGauntlet(gd, req);
    }
    console.log(JSON.stringify(CHECK_STATS));
  `;
  const on = await runChild(clean, { PLATSIM_AI_CHECK: '1', PLATSIM_AI_FREEZE: '1' });
  assert.equal(on.status, 0, on.stderr);
  const st = JSON.parse(on.stdout.trim().split('\n').pop());
  assert.ok(st.checks > 0);
  assert.equal(st.mismatches, 0);
  const corrupt = `
    import { B, leagueBattle } from ${url('./ai_fixtures.mjs')};
    import { createAdapter } from ${url('../ai/adapter.mjs')};
    const { battle } = leagueBattle('elite_four_aaron', [B('garchomp', 58, ['earthquake', 'dragon_claw', 'crunch', 'fire_fang'], 'ABILITY_SAND_VEIL')]);
    const ai = createAdapter(battle);
    ai.beginDecision();
    ai.moveEffectsMask(0);
    ai._corruptReadMemoForTest(0);
    ai.moveEffectsMask(0);
    console.log('no throw');
  `;
  const bad = await runChild(corrupt, { PLATSIM_AI_CHECK: '1', PLATSIM_AI_FREEZE: '' });
  assert.notEqual(bad.status, 0, 'the corrupted memo must be reported');
  assert.match(bad.stderr, /CHECK mismatch moveEffectsMask/);
  const off = await runChild(corrupt, { PLATSIM_AI_CHECK: '', PLATSIM_AI_FREEZE: '' });
  assert.equal(off.status, 0, off.stderr);
  assert.equal(off.stdout.trim(), 'no throw');
});
