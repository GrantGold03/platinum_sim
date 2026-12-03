// Feature 039 (specs/039-exact-ai-speedups): exact trainer-AI speedups.
// US1 (D): the hot routines read their constant names from records resolved once per constants table (constants.mjs hoisted).
// Every record field must equal Constants.get of its name; a second table gets its own record. US2 (H) tests follow.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { gd } from './ai_fixtures.mjs';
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
