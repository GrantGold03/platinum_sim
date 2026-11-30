# Tasks: H4, Lum Berry

**Input**: `specs/033-h4-lum-berry/` (spec, plan, research R1 to R6, data-model, contracts, quickstart)

**Tests**: requested by the spec (Node unit tests, engine checks, pytest for the offer rule).

Working rules for every task: measurements and suites run alone (`pgrep -a -x node; pgrep -a pytest` empty first); never edit `sim/`
or `src/` while a run or suite is going (stage changes in the scratchpad); times from `date`, US Eastern; never pipe a gating command
into `tail`/`head`; push every commit touching `sim/`, `src/` or `tests/`; attribution line on every commit.

## Phase 1: Setup (pre-feature evidence, before any code change)

- [X] T001 Start `specs/033-h4-lum-berry/validation-log.md` (before-values: both code hashes, the ledger version; `git diff --stat main
      -- src sim tests pyproject.toml` empty) and adapt 031's scripts into `specs/033-h4-lum-berry/scripts/`: `acceptance.py`
      (`runs/033-evidence`, identity seed `033-ident`, `NEW_ITEMS = {lum_berry}`, Lum holders reported per winner), `attribution.py` (an
      appended-items list may gain `lum_berry` at its end; no new extras allowed; anything else a defect), `equal_levels.py` (master
      `033-equal|B2`), `hand_check.py` (each B2 member's appended items and whether Lum is offered), `paired_policies.py` (030's copy,
      with `--battle-style` and `--master-suffix`), and a new `exposure.py`: sends the B2 winner's gauntlet requests with
      `"log": "full"` (`sim/gauntlet.mjs:260`; `paired_policies.py` asks for `"log": "none"`), battle style Shift, and counts
      `|-status|p1a: <member>|<status>` lines per member and status
- [X] T002 Run the pre-feature side alone: `uv run python specs/033-h4-lum-berry/scripts/acceptance.py --side main --workers 16 >
      runs/033-evidence/acceptance-main.txt 2> runs/033-evidence/acceptance-main.err; echo exit=$?`; copy outputs and the 36-member
      snapshot to `specs/033-h4-lum-berry/evidence/`; log; Commit 1 `docs(033): pre-feature evidence and scripts`; push
- [X] T003 Exposed member (R6), on `main`'s code, alone: `uv run python specs/033-h4-lum-berry/scripts/exposure.py --runs 200 --master
      033-expose --workers 16` (200 gauntlets of the B2 winner under Shift, full logs); count `|-status|p1a: <member>|` lines per member and per status; the
      most-statused member (ties to the earlier party slot) holds Lum in the player check; record the counts in the validation log and
      `specs/033-h4-lum-berry/evidence/exposure.txt`; then build `runs/033-evidence/teams/b2-lum.json` (the B2 winner with Lum on that
      member) and, still on `main`'s code, play one gauntlet of it with plain `expectimax2-v4` (seed master `033-switchoff`, full log)
      and save the log for T009's switch-off check (`main`'s player ignores Lum, so it plays as `lum=0` must)

## Phase 2: Foundational (engine against game)

- [X] T004 Engine-versus-game checks (FR-005, R1, R2) in `sim/test/lum_berry.test.mjs` part 1 (029's pattern: constructed Showdown
      battles): a Lum holder hit by Will-O-Wisp and by Toxic is cured in the same turn and takes no end-of-turn burn or poison damage;
      Rest with Lum: full HP, awake, berry gone, in the same action; Yawn: the sleep that lands at the end of the next turn is cured
      before the holder's next move; a damaging move's side-effect status (Zap Cannon, 100% paralysis, on seeds where it hits) is
      cured; confusion (Confuse Ray) is cured; status plus confusion together: both cured, one berry.
      Compare each with the decomp rule (research R1: cure after the move's effects, `battle_controller_player.c:3745`; end of turn after
      the Yawn step, `:1683`/`:1701`). Every difference: a ledger entry in `data/divergences.json` with its League impact (Yawn, Will-O-Wisp,
      Toxic); none expected
- [X] T005 Run `sim/test/lum_berry.test.mjs` (exit kept); record the per-case results and any ledger entry in the validation log

## Phase 3: User Story 1 - The battle player knows Lum cures a status once (Priority: P1)

**Goal**: the v4 player cures a modelled status on a Lum holder at once and drops the berry. **Independent Test**: the model cases in
`sim/test/lum_berry.test.mjs` part 2; replay byte-identical.

- [X] T006 [US1] `sim/policy/expectimax2.mjs`: add `lumCure(X, m)`: when `X.opts.lum !== false`, `m.status` is set, `m.item` is set and
      `holdEffect(X, m.item) === 'HOLD_EFFECT_STATUS_RESTORE'`: `m.status = ''; m.slp = 0; m.tox = 0; m.item = ''`. Call it (a) in
      `statusMove` after the status is written to `tt` (the landed branch only, not the `FOE_DROPS` or Yawn-drowsiness branches), (b) in
      the Rest branch after `u.hp = u.maxhp; u.status = 'slp'`, (c) in `endOfTurn` after Yawn sets `m.status = 'slp'`. Update the header
      comment's modelled-items list ("Lum Berry (033): cures a modelled status once; side-effect statuses and confusion not modelled")
- [X] T007 [US1] `sim/gauntlet.mjs`: `CANDIDATE_KEYS.lum: (v) => (v === '0' ? false : v === '1' ? true : undefined)` with the comment
      `// 033: the reference arm of the player check`
- [X] T008 [US1] `sim/test/lum_berry.test.mjs` part 2 (via `_internal`): Will-O-Wisp and Toxic on a Lum holder: no status, no item;
      Rest: full HP, no status, no item; Yawn reaching sleep: cured, no item; a status that does not land (Fire type vs Will-O-Wisp,
      Steel vs Toxic, already statused): item kept; a second status after consumption sticks; `lum=0`: status sticks and item kept;
      `expectimax2-v4?lum=0` and `?lum=1` parse, `?lum=2` is `invalid_policy`
- [X] T009 [US1] Run `sim/test/lum_berry.test.mjs`, `sim/test/replay.test.mjs` and `sim/test/expectimax2.test.mjs` (exit kept; replay
      byte-identical; the V4_OPTS pin unchanged); switch-off check at battle level (SC-001): replay T003's saved Lum-team gauntlet with `expectimax2-v4?lum=0` on
      the branch, same seed: log identical to `main`'s apart from `|t:|` lines; confirm greedy needs no change (it scores its own moves; FR-006) and record it; Commit 2
      `feat(033): the player models Lum Berry (knob lum)`; push
- [ ] T010 [US1] Player check, alone (FR-008, R6), on `runs/033-evidence/teams/b2-lum.json` (built in T003); `paired_policies.py --battle-style shift --master-suffix <fresh, e.g. 033-fresh1> --a expectimax2-v4 --b
      'expectimax2-v4?lum=0' --teams file:runs/033-evidence/teams/b2-lum.json --runs 2000 --workers 16 --out runs/033-evidence/pairs`;
      the conditions control on the identity team (it holds no Lum, so both arms must agree exactly: a
      non-zero discordant count is a defect that stops the check); record clear rates, discordant counts,
      exact McNemar p and the difference; a supported loss (alpha 0.05) stops the feature at a report to the owner

## Phase 4: User Story 2 - The optimizer offers Lum Berry (Priority: P2)

**Goal**: Lum appended last for every member a modelled League status move can affect. **Independent Test**: `tests/unit/test_lum_berry.py`;
the 36-member snapshot differs from `main` only by the appended Lum.

- [ ] T011 [US2] `src/platsim/optimizer/candidates.py`: `LUM_EFFECT = "HOLD_EFFECT_STATUS_RESTORE"`; `league_status_moves()` (cached):
      the League party moves (`GAUNTLET_KEYS` trainers) whose effect is one of `BATTLE_EFFECT_STATUS_SLEEP`, `_PARALYZE`, `_POISON`,
      `_BADLY_POISON`, `_BURN`, `_SLEEP_NEXT_TURN`, as (move, status); `lum_offered(const_member) -> bool` per research R4 (types:
      Poison/Steel vs poison, Fire vs burn, Ground vs Electric status moves; abilities only when every ability the species can have is
      immune: Immunity, Water Veil, Insomnia, Vital Spirit, Limber); in `extra_item_candidates`, after the King's Rock append:
      `if lum_offered(const_member): it = _item_for_effect(LUM_EFFECT, led); if it: out.append(it)`; extend the docstring (033)
- [ ] T012 [US2] `tests/unit/test_lum_berry.py`: `league_status_moves()` equals {Yawn: sleep, Will-O-Wisp: burn, Toxic: tox} (positive
      control on the reader); Lum appended last for a normal member and for a set with no attack; not offered for a constructed fully
      immune case (monkeypatched species data) with the others unchanged; no single-status berry in any of the 36 snapshot members'
      lists; the 36-member snapshot equals `main`'s except for a trailing `lum_berry`. Update the whole-list pins in
      `tests/unit/test_h4_items.py`, `test_shell_bell.py`, `test_resist_berries.py`, `test_kings_rock.py` (strip a trailing `lum_berry`
      before comparing, as 029 and 031 did with their `_without_*` helpers); run them with the candidate and resources tests (exit kept)
- [ ] T013 [US2] Hand check (`hand_check.py`) and the fast suite (`uv run pytest -q -m "not battle_sim" > runs/033-evidence/fast.log
      2>&1; echo exit=$?`); log; Commit 3 `feat(033): Lum Berry offered (appended last)`; push

## Phase 5: User Story 3 - Measured on both codes (Priority: P3)

**Goal**: the acceptance table on both codes. **Independent Test**: the acceptance script's output and the merge rule.

- [ ] T014 [US3] Branch side alone: `uv run python specs/033-h4-lum-berry/scripts/acceptance.py --side branch --workers 16 --runs 2000 >
      runs/033-evidence/acceptance.txt 2> runs/033-evidence/acceptance.err; echo exit=$?`; expect more teams screened than 029/031 (Lum adds one item option per set for nearly every member): record the
      screened-team count and wall time against `main`'s side; copy evidence; equal levels (2,000 pairs, 024
      rule) and attribution (0 defects) as part of it or by `equal_levels.py` / `attribution.py`
- [ ] T015 [US3] Merge rule (FR-010): a supported equal-level loss, a level difference above 1.0, an attribution defect or a
      non-identical identity row: no merge, record and stop at the report; otherwise record which members took Lum
- [ ] T016 [US3] Docs: validation log; `README.md` (033 block: the item, the offer rule, what the player foresees and does not (it does not foresee a side-effect
      or confusion cure within its search; the next decision sees the berry gone), the
      player check result, the measurement change per Principle VII; test counts); `FUTURE-FEATURES.md` section 0 (Lum done; H4 left:
      Metronome, Choice items); `RUN-STATE.md` START HERE

## Phase 6: Polish & Gates

- [ ] T017 Gates, nothing else running: engine diff empty; `sim` diff = `expectimax2.mjs`, `gauntlet.mjs`, the new test; hashes and
      ledger version recorded; Node `(cd sim && npm test)` exit 0; full `uv run pytest -q --durations=25` exit 0 (the battle worker is
      affected: owner's rule 2026-11-30); record in the validation log and `evidence/gates.txt`
- [ ] T018 Closing commit `docs(033): gates recorded; feature closed on its branch`; push; report to the owner with the merge command;
      merge only on the owner's go

## Dependencies & Execution Order

- T001 → T002 → T003 before any code change (pre-feature evidence on `main`'s code).
- T004, T005 before T006 (engine rule known first).
- US1 (T006 to T010) before US2 (T011 to T013): reference-first; a supported loss at T010 stops the feature.
- US3 (T014 to T016) after US2. T017, T018 last.

## Parallel Opportunities

- T007 [gauntlet.mjs] alongside T006 [expectimax2.mjs] (different files), both before T008.
- Doc drafting (T016) may start while T014 runs, but no `sim/` or `src/` edit during any run.

## Implementation Strategy

MVP = US1 (the player knows Lum, checked not worse). Then the offer (US2), then the acceptance (US3). Stop and report at T010 or T015
if a rule blocks.
