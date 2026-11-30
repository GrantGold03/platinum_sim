import { test } from 'node:test';
import assert from 'node:assert/strict';
test('self-check under the old raw comparison', () => {
  const A = ['|', '|t:|100', '|gametype|singles', '|-message|see |t:|5', '|turn|1', '|t:|100', '|move|p1a: X|Tackle|p2a: Y'];
  const B = ['|', '|t:|101', '|gametype|singles', '|-message|see |t:|5', '|turn|1', '|t:|102', '|move|p1a: X|Tackle|p2a: Y'];
  assert.equal(A.join('\n'), B.join('\n'));
});
