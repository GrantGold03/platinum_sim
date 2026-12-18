# Implementation Plan: 053, fix H = 4's heal loss

**Branch**: `053-h4-heal-fix` | **Date**: 2026-12-18 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/053-h4-heal-fix/spec.md`. Clarified 2026-12-18: the grid value is the one with the
largest stall gain among values whose heal change against v5 is above −0.5 of a level (else the best heal change); work stops
after the diagnosis for the owner to approve the fix (FR-012).

## Summary

Two phases with a stop between them (FR-012).

**Phase A, diagnosis (read-only, no `sim/` change):**
- one Node script, `specs/053-h4-heal-fix/scripts/diag053.mjs`, replays heal's R0 gauntlets for v5 and H = 4 with the player
  wrapped (as 051's `trace_fail.mjs` / `pos.mjs` did) and records every decision: trainer, turn, our active and the foe's, the
  choice and its kind (attack, status by move id, heal move, voluntary switch, failed move);
- one Python script, `specs/053-h4-heal-fix/scripts/diag053.py`, pairs the two decision streams per gauntlet and per battle,
  finds the first differing decision in each battle of the discordant gauntlets (v5 clears, H = 4 loses, and the reverse), and
  counts them by trainer, our Pokémon, the foe's Pokémon and the kind pair (v5's kind → H = 4's kind);
- a breakdown mode of `diag053.mjs` scores every root option at chosen positions under H = 1 and H = 4, with the leaf split into
  its parts (as 051's `brk.mjs`), for at least three positions of the leading kind;
- the replays' clears MUST equal the cached sides (`runs/051-evidence/sides/heal__...horizon_1__2000.json` for v5,
  `runs/052-evidence/sides/heal__...horizon_4__2000.json` for H = 4) before any count is reported (FR-001).

**STOP (FR-012):** the owner sees the diagnosis and a proposed fix; nothing below starts until the owner approves.

**Phase B, the fix and the panel (after approval):**
- one new candidate key in `sim/policy/expectimax2.mjs` and `CANDIDATE_KEYS` in `sim/gauntlet.mjs`, off by default; its shape
  comes from the diagnosis (FR-004 rules out 048's two-sided horizon and re-weighting `wFR` or `matchW`);
- Node unit tests: the key parses, is off by default, and v1/v2/v4/v5 option objects are unchanged;
- the code hash changes, so v5's, the reference's and H = 4's heal/stall sides are rerun and compared gauntlet for gauntlet with
  the cached ones (identity, SC-002) before any comparison;
- a grid if the fix has a strength (at most three values, stall and heal, 2,000 gauntlets each), picked by the clarified rule;
- a runner `specs/053-h4-heal-fix/scripts/fix053.py` modelled on 052's `rev052.py` plays the candidate on all eight teams,
  reports levels against v5 and the reference with H = 4 alongside, and states the verdict (052's `verdict()` reused).

## Technical Context

**Language/Version**: Node (`sim/`, the diagnosis script and the fix); Python 3.14 (`uv`) for pairing, reports and the runner.

**Primary Dependencies**:
- `sim/gauntlet.mjs` (`runGauntlet`, `PLAYER_POLICIES`, `playerPolicyFor`, `CANDIDATE_KEYS`);
- `sim/policy/expectimax2.mjs` (`scoreActions`, `_internal.leafValue`, `_internal.resolveTurn`, `_internal.valuePly2`, the
  horizon in `rollHorizon`);
- `research/v5-retune/r0_baseline.py` (`team_requests`, `OPPONENT`, `run_side`); `src/platsim/sim/seeds.py` (`derive_seed`);
- `specs/052-revisit-h4-matchw/scripts/rev052.py` (`verdict`, `team_fails`, `overall`), `specs/051-do-nothing-loops/scripts/fr051.py`,
  `specs/050-v5-register/scripts/levels.py`, `runs/050-evidence/steps.json`.

**Storage**: replays and decision streams in `runs/053-evidence/diag/` (gitignored); reports `runs/053-evidence/*.md/json`,
copied into `specs/053-h4-heal-fix/evidence/`; new sides in `runs/053-evidence/sides/`.

**Testing**: Phase A: the identity of replay clears against cached sides (positive control), plus a pairing check: on a gauntlet
both players clear identically with the same decisions, the script reports no divergence; on a planted difference it does.
Phase B: Node tests for the key; a pytest for the grid-pick rule; Node suite and full pytest at the gates.

**Target Platform**: this machine, 16 workers, local only, no paid compute.

**Performance Goals**: none. Diagnosis: 2 × 2,000 heal gauntlets with decision logging, a few minutes in parallel workers.

**Constraints**: no `sim/` change in Phase A; one run at a time with `pgrep` empty first; no edits to `sim/` or tracked docs while
a run is going; never pipe a gating command.

**Scale/Scope**: Phase A 4,000 gauntlets; Phase B up to 12,000 grid gauntlets + 16,000 panel gauntlets + reruns.

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | no game data change |
| II. Showdown engine | Pass | untouched |
| III. Legality | Pass | untouched |
| IV. Reproducible, honest | Pass | R0 seeds, paired; replays must equal cached sides; the grid rule is fixed before the grid |
| V. Positive controls | Pass | replay identity; pairing check with a planted difference; reruns equal cached sides after the hash change |
| VI. Reference-first | Pass | judged against v5 and the reference |
| VII. Competent player | Pass | the owner approves the fix's play logic before it is built (FR-012) |

Post-design re-check: unchanged.

## Project Structure

### Documentation (this feature)

```text
specs/053-h4-heal-fix/
├── spec.md, plan.md, research.md, data-model.md, quickstart.md, tasks.md
├── contracts/report.md          # diagnosis report, panel report, verdict
├── checklists/requirements.md
├── scripts/diag053.mjs          # replay + decision log + breakdown (Phase A)
├── scripts/diag053.py           # pairing, first divergences, counts (Phase A)
├── scripts/fix053.py            # grid + panel runner (Phase B)
├── evidence/
└── validation-log.md
```

### Source Code (repository root)

```text
sim/policy/expectimax2.mjs, sim/gauntlet.mjs     # Phase B only: the new key, off by default
sim/test/<key>.test.mjs                          # Phase B: key parsing / defaults unchanged
tests/unit/test_fix053_pick.py                    # Phase B: the grid-pick rule
README.md, docs/v4-retune-research.md, docs/FUTURE-FEATURES.md, RUN-STATE.md
```

**Structure Decision**: Phase A is scripts only. Phase B's code change is a single key; its exact form is written into
research.md (R4) and tasks.md after the owner approves.

## Complexity Tracking

Feature size: 3 stories, two phases with an owner stop. If the diagnosis shows the fix needs more than one key or touches the
model outside the leaf, Phase B is split into its own feature (054) instead.
