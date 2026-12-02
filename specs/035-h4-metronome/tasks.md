# Tasks: H4, Metronome

**Input**: `specs/035-h4-metronome/` (spec, plan, research R1 to R7, data-model, contracts, quickstart)

**Tests**: requested by the spec (Node unit tests, engine checks, pytest for the offer rule).

Working rules: measurements and suites run alone (`pgrep -a -x node; pgrep -a pytest` empty first); never edit `sim/` or `src/` while
a run or suite is going (stage in the scratchpad); times from `date`, US Eastern; never pipe a gating command into `tail`/`head`;
stage only the files meant; push every commit touching `sim/`, `src/`, `tests/` or `data/`; attribution line on every commit; a new
signature or cache-key field only when set (signatures seed the AI samples).

## Phase 1: Setup (pre-feature evidence, before any code change)

- [X] T001 Start `specs/035-h4-metronome/validation-log.md` (before-values: both code hashes, the ledger version from the worker hello;
      `git diff --stat main -- src sim tests data pyproject.toml` empty) and copy 034's scripts into `specs/035-h4-metronome/scripts/`:
      `acceptance.py` (`runs/035-evidence`, identity seed `035-ident`, `NEW_ITEMS = {"metronome"}`), `attribution.py` (every
      pre-feature extra unchanged, no new extras; an appended-items list may only gain `metronome` at its end), `equal_levels.py`
      (master `035-equal|B2`), `hand_check.py` (each B2 member's trailing Metronome), `paired_policies.py`, `one_gauntlet.py`; and a new
      `repeats.py` (from 033's `exposure.py`: full-log gauntlets of a team under Shift; per member, the number of uses that repeat the
      member's previous move in the same battle, from `|move|p1a: <name>|<move>` lines, the `|split|` public copy skipped)
- [X] T002 Run the pre-feature side alone: `uv run python specs/035-h4-metronome/scripts/acceptance.py --side main --workers 16 >
      runs/035-evidence/acceptance-main.txt 2> runs/035-evidence/acceptance-main.err; echo exit=$?`; copy outputs and the 36-member
      snapshot to `specs/035-h4-metronome/evidence/` (`pre/`); log
- [X] T003 On `main`'s code: `repeats.py` on the B2 winner, 200 gauntlets, master `035-repeats` (self-test the counter on a hand-made log
      first); the member with the most repeats (ties to the earlier slot) holds Metronome: build `runs/035-evidence/teams/b2-metronome.json`
      (that member's item replaced by `metronome`; must validate); save one full-log gauntlet of it with plain `expectimax2-v4`
      (`one_gauntlet.py`, master `035-switchoff`) and record whether the holder repeats a move in it; copy to `evidence/`; log; Commit 1
      `docs(035): pre-feature evidence and scripts`; push

## Phase 2: Foundational (engine against game)

- [X] T004 Engine-versus-game checks (FR-005, research R1 to R3) in `sim/test/metronome.test.mjs` part 1 (constructed League battles with
      the party reordered, 034's pattern): the damage of the second, third and fifth consecutive use against the game's rolls for count
      1, 2, 4 (`damageTable` with the count set; knockouts and crits skipped; a no-item positive control); a different move resets; a
      switch resets; after a miss on the repeated move (loop seeds up to 40), the next use: the game keeps the count, record what the
      engine does; a status move in between resets; no cap at 10 in the engine (count 11 reachable on a long constructed battle, or
      read the condition): record. Each difference: a `data/divergences.json` entry; if it can occur in League play, mark it
      `corrected` and continue with T005, else `accepted` with its impact
- [X] T005 Only if T004 found a League-relevant difference: a load-time patch of the `metronome` item condition implementing the game's
      count rule (R1, R3), registered in `sim/gamedata.mjs` `prepareDex` next to `applyAiDexPatches` (the vendored engine untouched);
      rerun part 1: the engine now follows the game; a non-holder's full gauntlet log is unchanged by the patch (one gauntlet before and
      after, logs equal apart from `|t:|`); record the patch, the ledger entries and the new ledger version in the validation log; then, still before T006, re-record the
      switch-off reference (T003's team and master `035-switchoff`, plain `expectimax2-v4`, the patched engine) as
      `runs/035-evidence/switchoff-patched.json`, which T009 compares against

## Phase 3: User Story 1 - The battle player knows the Metronome count (Priority: P1)

**Goal**: the v4 look-ahead updates the count. **Independent Test**: part 2 of `sim/test/metronome.test.mjs`; replay byte-identical; the
switch-off log check.

- [X] T006 [US1] `sim/policy/expectimax2.mjs` (research R4): `metMove`/`metCount` in `monFromReal` (from `p.volatiles.metronome` for a
      Metronome holder, count capped at 10; both cleared at the root when
      `X.opts.metronome === false`, so the option off keeps today's signatures and AI seeds: 034's lesson); `cloneMon` copies them (primitives); `execMove` updates them for a holder with the model on
      (`X.opts.metronome !== false`), restoring the previous count on a miss branch and on a no-effect result (an immune target) of the remembered move; `doSwitch`
      clears them; the damage input sets `bt.metronomeTurns = m.metCount` for a holder with the model on, else unchanged; the
      `damageTable` cache key and `signature` gain the count only when a holder has a remembered move; header comment updated
- [X] T007 [US1] `sim/gauntlet.mjs`: `CANDIDATE_KEYS.metronome: (v) => (v === '0' ? false : v === '1' ? true : undefined)` (comment `// 035`)
- [X] T008 [US1] `sim/test/metronome.test.mjs` part 2: after a holder repeats a move in `resolveTurn`, `metCount` rises and the next
      damage table equals the game's with that count (strictly above the count-0 table: the control); a different move resets; a switch
      resets; a miss branch and an immune target keep the count; the live count reaches the root; a non-holder never counts; `metronome: false` gives today's
      tables and no state change; the knob parses (`metronome=0|1`; `metronome=2` is `invalid_policy`); a test pinning that the knob off
      ignores the live state the way today's player does
- [X] T009 [US1] Run `sim/test/metronome.test.mjs`, `sim/test/replay.test.mjs`, `sim/test/expectimax2.test.mjs` (exit kept; replay
      byte-identical); switch-off: T003's gauntlet with `expectimax2-v4?metronome=0` on the branch: log identical to `main`'s apart from
      `|t:|` (if T005 patched the engine, the reference is re-recorded on the branch with the patch and plain v4 before T006, and that is
      recorded); record whether plain `expectimax2-v4` differs on that seed; greedy unchanged (recorded); Commit 2 `feat(035): the player
      models the Metronome count (knob metronome)`; push
- [X] T010 [US1] Player check, alone (FR-009, R7): `paired_policies.py --battle-style shift --master-suffix 035-fresh1`, `--self` first on
      `file:runs/035-evidence/teams/b2-metronome.json`, then `--a expectimax2-v4 --b 'expectimax2-v4?metronome=0' --teams
      file:runs/035-evidence/teams/b2-metronome.json,ref --runs 2000 --workers 16 --out runs/035-evidence/pairs`; `ref` must agree exactly;
      a second set `035-fresh2` if the team leans against at p < 0.2, pooled; record clear rates, discordant counts, exact McNemar p,
      gauntlets per second; a supported loss stops the feature at a report to the owner

## Phase 4: User Story 2 - The optimizer offers Metronome (Priority: P2)

**Goal**: Metronome appended last for every set with an attack. **Independent Test**: `tests/unit/test_metronome.py`; the snapshot differs
from `main` only by a trailing `metronome`.

- [X] T011 [US2] `src/platsim/optimizer/candidates.py`: `BOOST_REPEATED_EFFECT = "HOLD_EFFECT_BOOST_REPEATED"`; in `extra_item_candidates`,
      after the Choice items: when the set has an attack (`_strongest_attack(...) is not None`), `_item_for_effect(BOOST_REPEATED_EFFECT,
      led)`; docstring (035)
- [X] T012 [US2] `tests/unit/test_metronome.py`: Metronome last for a set with an attack, absent for a set without one; the 36-member
      snapshot equals `main`'s except for a trailing `metronome` (`attribution.py`, 0 defects). Update the whole-list pins in
      `test_h4_items.py`, `test_shell_bell.py`, `test_resist_berries.py`, `test_kings_rock.py`, `test_lum_berry.py`, `test_choice_items.py`
      to ignore a trailing `metronome`; run them with `test_optimizer_candidates.py` (exit kept)
- [X] T013 [US2] Hand check (team build at most 10 s) and the fast suite (`runs/035-evidence/fast.log`, exit kept); log; Commit 3
      `feat(035): Metronome offered (appended last)`; push

## Phase 5: User Story 3 - Measured on both codes (Priority: P3)

- [X] T014 [US3] Branch side alone: `acceptance.py --side branch --workers 16 --runs 2000` (outputs to `runs/035-evidence/`); record the
      screened-team count and wall time against `main`'s; copy evidence
- [X] T015 [US3] Merge rule (FR-011): a supported equal-level loss, a level difference above 1.0, an attribution defect or a non-identical
      identity row: no merge, record and stop at the report; otherwise record which member took Metronome
- [X] T016 [US3] Docs: validation log; `README.md` (035 block: copies, the count rule, the engine corrections and accepted differences, what
      the player models, the player check, the measurement change per Principle VII; the item list; the player description; test
      counts); `FUTURE-FEATURES.md` section 0 (H4 series done); `RUN-STATE.md` START HERE

## Phase 6: Polish & Gates

- [X] T017 Gates, nothing else running: vendored engine diff empty; `sim` and `src` diffs as planned; `data/divergences.json` entries
      listed; hashes and ledger version recorded; Node `(cd sim && npm test)` exit 0; full `uv run pytest -q --durations=25` exit 0; record
      in the validation log and `evidence/gates.txt`; README counts
- [X] T018 Closing commit `docs(035): gates recorded; feature closed on its branch`; push; report to the owner; merge only on the owner's go

## Dependencies & Execution Order

- T001 → T002 → T003 before any code change. T004 → T005 (if needed) before T006 (the battles' rule fixed first).
- US1 (T006 to T010) before US2 (T011 to T013); a supported loss at T010 stops the feature. US3 after US2; T017, T018 last.

## Parallel Opportunities

- T007 alongside T006 (different files). Doc drafting during T014 in the scratchpad only.

## Implementation Strategy

MVP = US1 (with any engine correction). Then the offer (US2) and the acceptance (US3).
