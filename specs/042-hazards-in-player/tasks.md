# Tasks: Entry hazards in the battle player (Stealth Rock and Toxic Spikes)

**Input**: `specs/042-hazards-in-player/` (spec, plan, research R1 to R6, data-model, contracts, quickstart)

**Tests**: requested by the spec.

**Working rules**:
- Run measurements and suites alone: `pgrep -a -x node; pgrep -a pytest` must be empty first.
- Never edit `sim/`, `src/` or tracked docs while a run or suite is going; stage changes in the scratchpad.
- Read times from `date`, in US Eastern. Never pipe a gating command into `tail` or `head`.
- Stage only the files meant. Push every commit that touches code, with the attribution line on every commit.
- Until T017 flips it, `hazards` is absent from V4_OPTS (absent = off), so the branch's default play equals `main`'s. Every new path
  is read only with the knob on (research R5).

## Phase 1: Setup (pre-feature evidence, before any code change)

- [X] T001 Start `specs/042-hazards-in-player/validation-log.md`: both code hashes and the ledger version (sha256:cbcf87eed795b7fc);
      the diffs against `main` empty. Copy 041's scripts into `specs/042-hazards-in-player/scripts/`: `acceptance.py` (`runs/042-evidence`,
      seed `042-ident`, `NEW_ITEMS = set()`, the 040 identity rule: both identity evaluations identical, ref included),
      `attribution.py`, `equal_levels.py` (master `042-equal|B2`), `one_gauntlet.py`, and `paired_policies.py` with the move-use
      counts switched to Stealth Rock and Toxic Spikes and their failures (`-fail` after the move line).
- [X] T002 Re-check the standing teams from their files (spec Story 3.2): no Stealth Rock or Toxic Spikes in the benchmark team,
      the reference team, today's B2 winner or the replay fixtures, with a positive control; log it. Build the check team (R3) with a
      copy of 041's `build_check_team.py` at `specs/042-hazards-in-player/scripts/build_check_team.py`: 041's check team with Blissey's
      Water Pulse → Stealth Rock (TM76) and Roserade's Ingrain → Toxic Spikes (Roselia Lv 28); `realize`, the independent validator,
      `load_and_validate`; write `runs/042-evidence/teams/check.json`; copy today's B2 winner to `runs/042-evidence/teams/b2-today.json`.
- [X] T003 Run the pre-feature side alone: `acceptance.py --side main --workers 16`; copy to `evidence/pre/`. Save `main`'s
      switch-off references: `paired_policies.py --a expectimax2-v4 --b expectimax2-v4 --self` on bench, ref, b2-today and check, 200
      runs, master `042-switchoff`, full log hashes (`runs/042-evidence/switchoff/`). Commit `docs(042): pre-feature evidence, scripts
      and check team`; push.

## Phase 2: Foundational (engine against game)

- [X] T004 Engine part of `sim/test/hazards.test.mjs` (new, modelled on `drainheal.test.mjs`), on constructed engine battles: H1a
      (second Stealth Rock fails), H1b (the damage for ×4, ×2, ×1, ×0.5 and ×0.25 League targets: Yanmega, Houndoom, Spiritomb,
      Garchomp, Lucario), H1d (a faint replacement and a voluntary AI switch both take it), H1f (a KO by the rocks: the next replacement
      comes before the next turn, and the gauntlet's Shift offer for that replacement follows the game's `ReplaceFainted` gate), H2a (a third layer fails), H2b (1 layer `psn`, 2 layers `tox` with the counter at 0), H2c (Bronzong,
      Togekiss untouched), H2d (Drapion and Roserade remove the layers, not poisoned), H2e (Scizor, Lucario not poisoned; a statused
      Pokemon keeps its status), H3a (rocks laid before layers: same HP and status as the game's order), H3b (the Shift double replacement:
      hazards and abilities order), H4 (the counter resets on switch-out). Each agrees with R1 or is ledgered.
- [X] T005 Ledger entries in `src/platsim/divergence/mechanics.py`, accepted with impact: H2i (Synchronize after Roar / Whirlwind; the
      condition for 043 and 044), H2d, H2g (Mold Breaker), H3a, and H3b if T004 finds a difference; regenerate with `platsim
      divergences`; `tests/integration/test_divergences.py` green; log the new ledger version.

## Phase 3: User Story 1 - The player predicts what the hazards do (Priority: P1)

- [X] T006 [US1] `sim/gauntlet.mjs`: `CANDIDATE_KEYS.hazards` (`0|1`, comment `// 042`). In `sim/policy/expectimax2.mjs` the helper
      `hzOn(X) = X.opts.hazards === true`; V4_OPTS unchanged until T017.
- [X] T007 [US1] State and signature (data-model), with `hzOn`: `rootState` reads each side's `rocks` from
      `sideConditions.stealthrock` and `tspikes` from `sideConditions.toxicspikes.layers`; `monFromReal` reads `entered` from
      `previouslySwitchedIn > 0`; `signature` appends `,R`, `,T<n>` and the per-Pokemon `,E` only on a side that holds a hazard.
- [X] T008 [US1] Moves, with `hzOn`, in `statusMove` beside the screens: Stealth Rock (fails if `rocks`; else set on the opponent's
      side) and Toxic Spikes (fails at 2; else +1); `lastMoveOk` on failure as the other status moves.
- [X] T009 [US1] Entry, with `hzOn`, in `doSwitch` for the incoming Pokemon with HP above 0, in the game's order (data-model): Magic
      Guard; Toxic Spikes (grounded: not Flying, not Levitate; a Poison type clears the layers; Steel, statused, Immunity, Leaf Guard in
      sun: nothing; else `psn`, or `tox` with `tox = 0`; `lumCure`); Stealth Rock (Rock effectiveness → divisor 2/4/8/16/32,
      `max(1, floor(maxhp / d))`, HP floored at 0, `afterHpLoss`); `entered = true`; then the existing Intimidate and weather abilities
      only if HP is above 0.
- [X] T010 [US1] Leaf, with `hzOn` (R4): for each unfainted foe with `!entered` on a side with a hazard: the rock damage off its HP
      fraction (a KO also drops its alive term); the poison penalty from the layers if it would be poisoned and no unentered grounded
      Poison type remains on that side. No weight.
- [X] T011 [US1] The AI's view, with `hzOn`: `shadowBattle` writes the predicted `stealthrock` and `toxicspikes` (with `layers`) side
      conditions when they differ from the live ones. Header notes and KNOWN GAPS: hazards modelled under the knob; Spikes, Rapid Spin,
      Defog, U-turn's switch and Synchronize from hazards not modelled; the leaf value unweighted (retune).
- [X] T012 [US1] Player part of `sim/test/hazards.test.mjs`, constructed states for Story 1, scenarios 1 to 11: each move and its
      failure; the entry results per League case (×4, Steel, airborne, Poison removal, statused, Magic Guard, a KO); the Shift prompt's
      entries through `scoreShift`; a voluntary AI switch onto the hazards; the leaf term (unentered Pokemon charged once; entered ones
      not; the Poison-type rule; a KO by the rocks); the shadow view; the knob parses and bad values are `invalid_policy`; `hazards:
      false` gives exactly today's results; a state without hazards has today's signature and leaf.
- [X] T013 [US1] Run the new test, `replay.test.mjs` and `expectimax2.test.mjs`. Then:
      - the switch-off check: `hazards=0` on T003's four teams equals `main`'s log hashes;
      - the identity check: `hazards=1` equals them on bench, ref and b2-today (the check team differs);
      - `PLATSIM_X2_CHECK=1` and `PLATSIM_AI_CHECK=1` with `expectimax2-v4?hazards=1` on the benchmark set and, through the pool, on
        the check team: 0 mismatches;
      - greedy unchanged (recorded).

      Commit `feat(042): the player models Stealth Rock and Toxic Spikes (knob, off by default)`; push.

## Phase 4: User Story 1 (FR-010) - The pre-evolution note

- [ ] T014 [US1] Find every renderer of a move's source (`src/platsim/report/csv_report.py` `move_source`, the text and spreadsheet
      reports). Add the note "keep it as <Pre> until Lv N, then evolve" to a `pre_evo_level_up` move when the pre-evolution's own
      evolution would come earlier: by level below N, or by item, trade or another player-timed method (R3). Rendering only. A pytest
      test with Roserade's Toxic Spikes (note) and Infernape's move from Monferno below Lv 36 (no note). Run the report tests and
      evaluate the check team once to read the line. Log which standing teams' report text changes, if any. Commit `feat(042): the
      report says when a pre-evolution move delays evolution`; push.

## Phase 5: User Story 3 - Measured reference-first (Priority: P2)

- [ ] T015 [US3] The player check alone (FR-009): `--self` on the check team (0 discordant); then `--a 'expectimax2-v4?hazards=1' --b
      'expectimax2-v4?hazards=0' --teams file:runs/042-evidence/teams/check.json --runs 2000 --master-suffix 042-hz1 --count-moves`. A
      second set (`042-hz2`), pooled, if it leans against the model at p < 0.2. Record the rates, discordant counts, p, the per-trainer
      tally, the move uses per side and the speed. A supported loss stops the feature at a report.
- [ ] T016 [US3] Standing teams' identity at scale (SC-004, SC-007): 500 gauntlets each of bench, ref and b2-today, knob on against
      off, in both orders: every log identical; the gauntlets per second per side. Record.
- [ ] T017 [US3] When T015 and T016 pass: V4_OPTS gains `hazards: true` and the 018 options pin in `sim/test/expectimax2.test.mjs`
      gains it. Run the replay test: every entry must still match (no replay team carries either move); if one does not, stop and explain
      before re-recording. Commit `feat(042): hazard model on by default in v4`; push.

## Phase 6: User Story 4 - Accepted on both codes (Priority: P3)

- [ ] T018 [US4] Run the branch side alone: `acceptance.py --side branch --workers 16 --runs 2000`. Record against `main`'s.
- [ ] T019 [US4] Apply the merge rule (FR-011): the snapshot identical, the B2 quick winner and levels identical, both identity
      evaluations identical apart from code-version fields. Anything else: no merge, a record and a stop.
- [ ] T020 [US4] Docs: the validation log; `README.md` (a 042 block: what the player now knows about hazards, the check-team result
      and move uses, the standing teams unchanged, the accepted engine differences, the pre-evolution note; the player description; the
      counts); `FUTURE-FEATURES.md` (042 done; H2i's condition under 043 and 044); the `RUN-STATE.md` START HERE, keeping older entries
      (rebuild from `git show` if an edit drops lines).

## Phase 7: Polish & Gates

- [ ] T021 Run the gates alone and record them in the validation log and `evidence/gates.txt`: the vendored engine diff empty; the
      `sim`, `src` and `data` diffs as planned; hashes and the ledger version; `(cd sim && npm test)` exit 0; the full
      `uv run pytest -q --durations=25` exit 0.
- [ ] T022 Commit `docs(042): gates recorded; feature closed on its branch`; push. Then, by the owner's rule, fast-forward `main`,
      push, record the merge in `RUN-STATE.md` and report to the owner. A stopped feature waits for the owner.

## Dependencies & Execution Order

- T001 → T002 → T003 before any code change. T004 and T005 before T006.
- US1 player: T006 → T007 → T008 → T009 → T010 → T011 → T012 → T013 (one file, in sequence).
- T014 (Python, the report) after T013's commit; independent of the player's files.
- US3 (T015 to T017) after T013 and T014; a supported loss at T015 stops the feature.
- US4 after T017. T021 and T022 last.
- Story 2 (the engine against the game) is Phase 2 (T004, T005).

## Parallel Opportunities

- T004 (the engine test) and T006's `sim/gauntlet.mjs` line touch different files.
- T014's code (Python) could be written while T013's runs go, but only staged in the scratchpad (working rule: no edits during a run).

## Implementation Strategy

The MVP is US1 with the knob off: no play changes and the model is testable. The default flips only after the check-team measurement
and the standing teams' identity.

## Analyze (2026-12-05)

No critical or high finding. Coverage: FR-001 T007; FR-002 T008, T009; FR-003 T009, T012; FR-004 T011; FR-005 T010; FR-006 T006,
T017; FR-007 T013, T016; FR-008 T004, T005; FR-009 T002, T015; FR-010 T002, T014; FR-011 T018, T019; FR-012 T020; FR-013 T013; SC-001
T004, T012; SC-002 T013, T017; SC-003 T015; SC-004 T013, T016; SC-005 T005; SC-006 T019, T021; SC-007 T016. Fixes applied: FR-003
and scenario 1.2 no longer list U-turn among the player's predicted entries (the player does not predict U-turn's switch; the engine
applies the hazards after it); scenario 1.7 and the Synchronize edge case state research H2h and H2i's answers; T004 checks the
gauntlet's Shift offer after a replacement is KO'd by the rocks. Size: 22 tasks, four stories, two layers (the player and the report's
text), within the limits.
