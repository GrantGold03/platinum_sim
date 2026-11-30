# Research: Seeds-test timestamp flake

## R1 Cause

- **Decision**: the flake is the `|t:|<Unix seconds>` lines Showdown writes into `battle.log`.
- **Rationale**: checked 2026-11-30: a 10-turn battle with the test's teams logs 12 such lines, all wall-clock seconds;
  the test compares `battle.log.join('\n')` raw, so two replays in different seconds differ. Three recorded failures
  (2026-10-31, 2026-11-23, 2026-11-24), each passing on rerun, fit a timing cause.
- **Alternatives considered**: other non-determinism (object ordering, PRNG misuse). Rejected for now: no other line
  type carries wall-clock or process state; the self-check and five green runs will show it (a remaining flake would
  reopen this).

## R2 Filter

- **Decision**: reuse `stripTimestamps` from `sim/gauntlet.mjs:112` (`lines.filter((l) => !l.startsWith('|t:|'))`).
- **Rationale**: FR-002; one rule for what a timestamp line is, already used by the gauntlet's own log handling. Prefix
  match keeps a line with `|t:|` elsewhere, as the spec's edge case requires.
- **Alternatives considered**: a local regex filter (a second copy of the rule, rejected by FR-002); freezing the clock
  (`Date.now` stub; touches global state and Showdown internals, more fragile); comparing only `|turn|`-onward lines
  (weaker: drops real content).

## R3 Where to strip

- **Decision**: `play()` returns the stripped log (`stripTimestamps(battle.log).join('\n')`); every assertion then sees
  the stripped log.
- **Rationale**: the same-seed equality, the different-seed control and the `|turn|` check all use the stripped log
  (FR-001, FR-003, FR-004), with no chance of one assertion using the raw log by mistake.
- **Alternatives considered**: stripping at each assertion (three places to keep in step).

## R4 Self-check design (FR-005, SC-001)

- **Decision**: a separate `test(...)` on fixed lines: two arrays equal except for `|t:|100` vs `|t:|101`, plus a line
  such as `|-message|see |t:|5` (contains `|t:|` not at the start). Assert: the raw joins differ; the stripped joins are
  equal; the stripped array equals the input minus exactly the lines starting `|t:|`, in order (so the mid-line case is
  kept).
- **Rationale**: deterministic proof, independent of timing, that the comparison ignores timestamps and nothing else.
- **SC-001 demonstration**: during implement, run the new self-check's equality assertion with the old comparison (raw
  join, no strip) once and record the failure in the validation log, then the new form passing. Done in the scratchpad
  copy, not by committing a broken test.
