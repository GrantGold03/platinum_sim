// T033: derived seeds are well-formed and accepted by Showdown, and a Showdown battle with a
// derived seed is deterministic (same seed -> identical log; different seed -> different log).
// Teams come from Showdown's own gen4 random-team generator with a fixed seed, so no game data is
// involved; this checks the seed plumbing only, not game fidelity.
// Logs are compared without Showdown's `|t:|<Unix seconds>` lines (feature 032): those carry wall-clock
// time, not seed-determined content, and made the same-seed comparison fail whenever two replays fell
// in different seconds. Every other line must still match, in order.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { Battle, Teams, PRNG } from '/home/grant/Desktop/platinum_sim/sim/showdown.mjs';
import { deriveSeed } from '/home/grant/Desktop/platinum_sim/sim/seeds.mjs';
import { stripTimestamps } from '/home/grant/Desktop/platinum_sim/sim/gauntlet.mjs';

test('known vector and format', () => {
  // Expected = sha256("master|0|0")[:32], computed independently with
  // `printf 'master|0|0' | sha256sum` (see tests/unit/test_seeds.py for the same vector).
  assert.equal(deriveSeed('master', 0, 0), 'sodium,39d2367647c627c2d5276f07f486e388');
  assert.match(deriveSeed(12345, 7, 4), /^sodium,[0-9a-f]{32}$/);
});

const teamSeed = 'sodium,' + '0'.repeat(31) + '1';
const teams = [
  Teams.generate('gen4randombattle', { seed: PRNG.get(teamSeed) }),
  Teams.generate('gen4randombattle', { seed: PRNG.get('sodium,' + '0'.repeat(31) + '2') }),
];

function play(seed, turns = 10) {
  const battle = new Battle({
    formatid: 'gen4customgame',
    seed,
    p1: { name: 'A', team: teams[0] },
    p2: { name: 'B', team: teams[1] },
  });
  for (let i = 0; i < turns && !battle.ended; i++) battle.makeChoices('default', 'default');
  return { log: stripTimestamps(battle.log).join('\n'), startingSeed: battle.prng.startingSeed };
}

test('Showdown accepts a derived seed and replays identically', () => {
  const seed = deriveSeed('determinism', 1, 2);
  const a = play(seed);
  const realNow = Date.now; Date.now = () => realNow() + 1000;
  const b = play(seed);
  Date.now = realNow;
  assert.equal(a.startingSeed, seed);
  assert.ok(a.log.includes('|turn|'), 'battle actually progressed');
  assert.equal(a.log, b.log);
  // Positive control: a different derived seed changes the log.
  const c = play(deriveSeed('determinism', 1, 3));
  assert.notEqual(a.log, c.log);
});

// 032: a timing-free proof that the comparison ignores the timestamp lines and nothing else. Under the
// old raw comparison, logs A and B below differ; after stripping they are equal.
test('timestamp lines are the only lines the comparison ignores', () => {
  const A = ['|', '|t:|100', '|gametype|singles', '|-message|see |t:|5', '|turn|1', '|t:|100', '|move|p1a: X|Tackle|p2a: Y'];
  const B = ['|', '|t:|101', '|gametype|singles', '|-message|see |t:|5', '|turn|1', '|t:|102', '|move|p1a: X|Tackle|p2a: Y'];
  assert.notEqual(A.join('\n'), B.join('\n'), 'raw logs differ (the old comparison fails here)');
  assert.equal(stripTimestamps(A).join('\n'), stripTimestamps(B).join('\n'));
  // Removes exactly the lines starting with `|t:|`, keeps the rest unchanged and in order,
  // including a line with `|t:|` other than at its start.
  assert.deepEqual(stripTimestamps(A), ['|', '|gametype|singles', '|-message|see |t:|5', '|turn|1', '|move|p1a: X|Tackle|p2a: Y']);
  // A log with no timestamp lines comes back unchanged.
  const C = ['|', '|gametype|singles', '|turn|1'];
  assert.deepEqual(stripTimestamps(C), C);
});
