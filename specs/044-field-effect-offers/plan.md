# Implementation Plan: The optimizer offers the field-effect moves with their items (044a)

**Branch**: `044-field-effect-offers` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/044-field-effect-offers/spec.md`

## Summary

The work is in the optimizer (Python); the battle player, the trainer-AI port, the screen and the replay are untouched (FR-012):

1. **Weather valuation** (`optimizer/candidates.py`): `move_value(..., weather=None)` values each move as the player computes it under a
   weather (research R2); `None` is today's code path, bit-identical.
2. **Sets under a weather** (R3): per member and weather, the best four attacks and, for a learner, the weather set (the move plus the
   best three attacks), through today's coverage pipeline; per member, its screen options.
3. **Scoring** (R4): unitless team values order the weathers and pick each weather's two best setters, and the screen setter and its
   option (Reflect, Light Screen or both).
4. **The field phase of the role check** (`optimizer/run.py`, R5, R6): after 043's loop, unchanged: weather teams (the setter's set and
   every teammate re-ranked under the weather), up to two setters per weather, one weather per team; then one screen setter. Same seeds
   and sequential test as 043.
5. **Switch** (R7): `field_offers` / `--no-field-offers`; off = `main` (043).
6. **Report** (R8), README, acceptance on both codes and the run time (R9).

## Technical Context

**Language/Version**: Python 3.14 (`uv`); Node only as the unchanged battle worker

**Primary Dependencies**:
- `src/platsim/optimizer/candidates.py` (`move_value`, `pool_by_marginal`, `rank_sets`, `choose_sets`, `_repaired`, `_best_attacks`,
  `member_candidates`, `MemberCandidates`, `status_group`, `role_of`, `_league_mons`, `league_opponents`);
- `src/platsim/optimizer/run.py` (`_role_check`, `role_set_item`, `sequential_verdict`, `_paired`, `job_fingerprint`,
  `_optimizer_provenance`);
- `src/platsim/optimizer/allocation.py` (passes the switch through `_rebuild`), `src/platsim/optimizer/api.py`, `src/platsim/cli.py`;
- `src/platsim/report/` (no new column; the entries live in provenance), README.

**Storage**: `runs/044-evidence/` (local); small copies under `specs/044-field-effect-offers/evidence/`

**Testing**: pytest `tests/unit/test_field_offers.py` (new: valuation, sets under weather, scoring, the field phase with a fake pool,
weather teams, the switch-off); `tests/unit/test_role_offers.py` unchanged and passing (043's switch-off fixture).

**Target Platform**: this machine, 16 workers, measurements alone

**Project Type**: CLI / library

**Performance Goals**: the extra role-check time measured and stated (FR-014); candidate build time with offers on stated (043:
5.7 s per team).

**Constraints**: the player and replay byte-identical (FR-012); greedy unchanged (FR-009); off = `main` (FR-008); 043's phase 1
byte-identical with offers on (its entries precede the field entries unchanged).

**Scale/Scope**: three stories, one layer (the optimizer), about 28 tasks. Machine time: six quick runs (about 1 h 10 min), the gates
(about 1 h 45 min).

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | moves and items by decomp effect and hold effect; copies from the ledger; the weather rules as 040 checked them against the decomp (W8 to W16) |
| II. Showdown is the engine | Pass | untouched |
| III. Legality | Pass | every field set and re-ranked teammate built through the legality code and the copy limits; the validator on every output |
| IV. Reproducible, honest | Pass | 043's seeds and sequential test; adoption only at p < 0.05 with the set ahead; every look, skip and team change recorded |
| V. Positive controls | Pass | R10: the weather heals found by the same learner script; a constructed adoption and refusal; bit-identical valuation off |
| VI. Reference-first | Justified exception | R4's scoring rule is search tuning without a reference (Complexity Tracking) |
| VII. Competent player | Pass | only moves the player plays with their effect; a competent player pairs a weather with its rock and its users, and screens with Light Clay; the two-turn player's undervaluing of long plans is a recorded limitation (043) |

Post-design re-check: unchanged.

## Project Structure

```text
specs/044-field-effect-offers/       plan.md research.md data-model.md quickstart.md contracts/ scripts/ evidence/ tasks.md validation-log.md
src/platsim/optimizer/candidates.py  weather valuation, sets under weather, screen options, scoring; the docstring's step 8
src/platsim/optimizer/run.py         the field phase; the switch in the fingerprint and provenance; the docstring's stage 5
src/platsim/optimizer/allocation.py  the switch passed to rebuilds
src/platsim/optimizer/api.py         field_offers
src/platsim/cli.py                   --no-field-offers
tests/unit/test_field_offers.py      NEW
README.md, FUTURE-FEATURES.md, RUN-STATE.md
```

## Phase 0: [research.md](research.md) R1 to R10. Phase 1: [data-model.md](data-model.md), [contracts/field-check.md](contracts/field-check.md), [quickstart.md](quickstart.md).

## Complexity Tracking

| Item | Why | Reference? |
|---|---|---|
| R4's scoring rule (unitless gains, League and chip terms, screen value minus loss) | the screen cannot value status moves; the rule only orders weathers, setters and screen options | none; adoption is decided by battles (Principle IV); stated as search tuning in the README and every report |
| Weather teams (every teammate re-ranked) | the owner's decision (clarify Q1): a weather changes the whole team's move choices | none needed: the role check plays the whole team |
| The weather valuation (`move_value(..., weather)`, R2) | approximates the player's damage and accuracy under a weather to rank sets; no reference (the player cannot rank sets) | none; labelled unverified (Principle V); it only orders sets, the role check's battles decide |
| Two setters per weather; one weather; one screen setter | owner's choices (clarify Q2, Q4, Q5) | none |

## Risks

- **Nothing adopted on B2**: the two-turn player may not value rain enough (043's stall gap). FR-013 then needs identity; the cost
  is the run time. A low adoption rate is a finding for the retune.
- **A weather adopted that lowers levels by riding the runner-up** (043's check team pattern): the runner-up comparison is unchanged
  (owner: revisit after the retune); FR-013 judges the final level only.
- **Re-ranked teammates change items** (a Charcoal holder losing its Fire move under rain): R6 applies 043's item rule; recorded.
- **Size**: about 28 tasks with a single layer; the split line, if needed, is the screens (no team re-ranking).
- **The unit sum of R4** may order setters oddly for members with tiny coverage; the record shows each value, and the role check
  decides.
