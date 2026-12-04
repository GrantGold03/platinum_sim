# Tasks: Drains and over-time heals in the battle player

**Input**: `specs/041-drains-heals-in-player/` (spec, plan, research R1 to R5, data-model, contracts, quickstart)

**Tests**: requested by the spec.

**Working rules**:
- Run measurements and suites alone: `pgrep -a -x node; pgrep -a pytest` must be empty first.
- Never edit `sim/`, `src/` or tracked docs while a run or suite is going; stage changes in the scratchpad.
- Read times from `date`, in US Eastern. Never pipe a gating command into `tail` or `head`.
- Stage only the files meant. Push every commit that touches code, with the attribution line on every commit.
- Until T015 flips it, `drainHeal` is absent from V4_OPTS (absent = off), so the branch's default play equals `main`'s. Every new path
  is read only with the knob on (research R5).

## Phase 1: Setup (pre-feature evidence, before any code change)

- [X] T001 Start `specs/041-drains-heals-in-player/validation-log.md`: both code hashes and the ledger version (sha256:5db963727e2e46e6);
      the diffs against `main` empty. Copy 040's scripts into `specs/041-drains-heals-in-player/scripts/`:
      - `acceptance.py` with `runs/041-evidence`, seed `041-ident`, `NEW_ITEMS = set()`;
      - `attribution.py`, `equal_levels.py` (master `041-equal|B2`), `one_gauntlet.py`;
      - `paired_policies.py`, extended with a per-side count of uses of Leech Seed, Ingrain, Aqua Ring, Wish and Dream Eater (and
        Dream Eater failures) read from the battle logs (R4).
- [X] T002 Build the check team (R3) at `runs/041-evidence/teams/check.json`: B4's team file with Bronzong replaced by Gardevoir 60,
      Roserade on Leech Seed / Ingrain / Giga Drain / Sludge Bomb with Big Root, Milotic with Aqua Ring; rebuilt through `realize`
      and validated by `load_and_validate`. If it does not validate, use R3's alternative and log why.
- [X] T003 Run the pre-feature acceptance side alone: `acceptance.py --side main --workers 16`; copy to `evidence/pre/` and log. Save
      one full-log gauntlet per standing team (bench, ref, today's B2 winner) on `main`'s code (master `041-switchoff`) as the knob-off
      reference. Commit `docs(041): pre-feature evidence, scripts and check team`; push.

## Phase 2: Foundational (engine against game)

- [X] T004 Engine part of `sim/test/drainheal.test.mjs` (new, modelled on `weather.test.mjs`), on constructed seeded engine battles:
      L1a to L1g (Leech Seed: Grass immunity, re-seed failure, 1/8 capped, the recipient after the seeder switches, the fainted-recipient
      skip, Liquid Ooze, Magic Guard), L2a and L2b (Ingrain heal and trap), L2d (a rooted Flying Pokemon hit by Earthquake), L3, L4
      (Wish lands at the end of the next turn and heals the recipient's maxHP/2; a second Wish fails), L5 (Dream Eater fails on an
      awake target; heal rounding), L6 (the order, by HP traces), L7 (Big Root on each heal, not Wish). Each must agree with R1.
- [X] T005 Add the ledger entry for L2e (accepted, with impact) in `src/platsim/divergence/mechanics.py`; regenerate with
      `platsim divergences`; `tests/integration/test_divergences.py` green; log the new ledger version.

## Phase 3: User Story 1 - The player predicts drains and over-time heals (Priority: P1)

- [X] T006 [US1] `sim/gauntlet.mjs`: `CANDIDATE_KEYS.drainHeal` (`0|1`, comment `// 041`). In `sim/policy/expectimax2.mjs` a helper
      `dhOn(X) = X.opts.drainHeal === true`; V4_OPTS unchanged until T015.
- [X] T007 [US1] State and keys (data-model), with `dhOn`: `monFromReal` reads `seeded`, `rooted`, `ring` from the live volatiles;
      `rootState` reads each side's `wish` from `slotConditions[0].wish.duration`; `cloneState` copies `wish`; `signature` appends
      `,L` `,I` `,A` and `|W<n>` only when set; `doSwitch` clears the outgoing Pokemon's three flags.
- [X] T008 [US1] Moves, with `dhOn`, in `statusMove` before the unmodelled return: Leech Seed (targeted: no target, Protect, Grass,
      already seeded → fail; accuracy 90 through `hitChance`, hit and miss branches), Ingrain, Aqua Ring (fail if set), Wish (fail if
      the side's `wish` is non-zero; else 2). In `execMove`, Dream Eater fails (no damage, `lastMoveOk = false`) unless the target's
      status is `slp`; in `applyHit`, its heal: max(1, floor(capped damage / 2)), then Big Root under the `bigRoot` knob.
- [X] T009 [US1] End of turn, with `dhOn` (L6): Wish first (count down; at 0 heal the side's active Pokemon floor(maxHP/2), minimum 1,
      if its HP is above 0); then per Pokemon Ingrain and Aqua Ring (max(1, floor(maxHP/16)), Big Root, skipped at full HP) before
      Leftovers (Big Root under the `bigRoot` knob, FR-004); Leech Seed after Black Sludge and before poison / burn (L1b to L1e, with Big Root, Liquid Ooze, Magic Guard and the
      recipient-fainted skip); `afterHpLoss` for a Pokemon the seed drops.
- [X] T010 [US1] Switching and the AI's view, with `dhOn`: `ply2Acts` offers a rooted Pokemon no switch; `shadowBattle` writes the
      predicted `leechseed` (source slot of the other side), `ingrain`, `aquaring` volatiles and the `wish` slot condition when they
      differ from the live ones. Update the header notes and KNOWN GAPS (the five moves modelled under the knob; the horizon's
      undervaluing deferred to the retune; Baton Pass and Substitute not modelled).
- [X] T011 [US1] Player part of `sim/test/drainheal.test.mjs`, constructed states for story 1, scenarios 1 to 13: each move and its
      failure; the end-of-turn amounts and order; the rooted Pokemon's ply-2 options without a switch and its Shift offer intact; Dream
      Eater against a target that wakes this turn; the shadow AI reads the predicted seed, root, ring and wish; the knob parses and bad
      values are `invalid_policy`; `drainHeal: false` gives exactly today's results on a constructed turn; a state with none of the
      flags has today's signature.
- [X] T012 [US1] Run the new test, `replay.test.mjs` and `expectimax2.test.mjs`. Then:
      - the switch-off check: `drainHeal=0` on T003's three standing teams equals the references apart from `|t:|`;
      - the identity check: `drainHeal=1` on the same three gauntlets equals them too (no new state is set);
      - `PLATSIM_X2_CHECK=1` and `PLATSIM_AI_CHECK=1` with `expectimax2-v4?drainHeal=1` on the benchmark set and on the check team:
        0 mismatches;
      - greedy unchanged (recorded).

      Commit `feat(041): the player models drains and over-time heals (knob, off by default)`; push.

## Phase 4: User Story 3 - Measured reference-first (Priority: P2)

- [X] T013 [US3] Run the player check alone (FR-010): `--self` first on the check team (0 discordant); then
      `--a 'expectimax2-v4?drainHeal=1' --b 'expectimax2-v4?drainHeal=0' --teams file:runs/041-evidence/teams/check.json --runs 2000
      --master-suffix 041-dh1`, and the same on the reference team (`--teams ref`; its Gardevoir knows Wish). A second set
      (`041-dh2`), pooled, on a team that leans against the model at p < 0.2. Record the rates, discordant
      counts, p, the per-trainer tally, the move-use counts per side and the speed. A supported loss stops the feature at a report.
- [X] T014 [US3] Standing teams' identity at scale: 200 gauntlets each of bench and today's B2 winner, knob on against off, same
      seeds: identical outcomes (and identical logs on the saved ones), and the gauntlets per second on each side (SC-007). Record.
- [X] T015 [US3] When T013 and T014 pass: V4_OPTS gains `drainHeal: true` and the 018 options pin in
      `sim/test/expectimax2.test.mjs` gains it. Re-record the v4 replay entry (the replay set includes the reference team's Wish):
      keep the old fixture in the scratchpad, confirm v1, v2 and `expectimax2-v4?drainHeal=0` match it, record the digests. Commit
      `feat(041): drain and heal model on by default in v4; replay v4 re-recorded`; push.

## Phase 5: User Story 4 - Accepted on both codes (Priority: P3)

- [X] T016 [US4] Run the branch side alone: `acceptance.py --side branch --workers 16 --runs 2000`. Record against `main`'s.
- [X] T017 [US4] Apply the merge rule (FR-011): the snapshot identical, the B2 quick winner and levels identical, 014's B2 team's
      identity evaluation identical apart from code-version fields; the reference team's identity difference reported. Anything else:
      no merge, a record and a stop.
- [X] T018 [US4] Docs: the validation log; `README.md` (a 041 block: what the player now models, the check-team result and move-use
      counts, the standing teams unchanged, the accepted engine difference; the player description; the counts);
      `FUTURE-FEATURES.md` (041 done, 042 next); the `RUN-STATE.md` START HERE.

## Phase 6: Polish & Gates

- [ ] T019 Run the gates alone and record them in the validation log and `evidence/gates.txt`: the vendored engine diff empty; the
      `sim`, `src` and `data` diffs as planned; hashes and the ledger version; `(cd sim && npm test)` exit 0; the full
      `uv run pytest -q --durations=25` exit 0.
- [ ] T020 Commit `docs(041): gates recorded; feature closed on its branch`; push. Then, by the owner's rule, fast-forward `main`,
      push, record the merge in `RUN-STATE.md` and report to the owner. A stopped feature waits for the owner.

## Dependencies & Execution Order

- T001 → T002 → T003 before any code change. T004 and T005 before T006.
- US1: T006 → T007 → T008 → T009 → T010 → T011 → T012 (one file, in sequence).
- US3 (T013 to T015) after US1; a supported loss at T013 stops the feature.
- US4 after T015. T019 and T020 last.
- Story 2 (the engine against the game) is Phase 2 (T004, T005).

## Parallel Opportunities

- T004 (the engine test) and T006's `sim/gauntlet.mjs` line touch different files.
- T002 (the team) can be prepared while T003's acceptance runs only if it does not run anything; building the team runs Python, so it
  goes before T003.

## Implementation Strategy

The MVP is US1 with the knob off: no play changes and the model is testable. The default flips only after the check-team measurement
and the standing teams' identity.

## Analyze (2026-12-04)

No critical or high finding. Coverage: FR-001 T007; FR-002 T009; FR-003 T008; FR-004 T008, T009; FR-005 T010; FR-006 T010; FR-007
T006, T015; FR-008 T012; FR-009 T004, T005; FR-010 T013, T014; FR-011 T016, T017, T019; FR-012 T018; SC-001 T011; SC-002 T012, T015;
SC-003 T013; SC-004 T012, T014; SC-005 T004, T005; SC-006 T017, T019; SC-007 T013, T014. Fixes applied: T014 records the standing
teams' speed (SC-007, was uncovered); T009 names the `bigRoot` knob for the end-of-turn heals (FR-004). Size: 20 tasks, four
stories, one layer, within the limits.
