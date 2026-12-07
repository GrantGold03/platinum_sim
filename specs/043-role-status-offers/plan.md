# Implementation Plan: The optimizer offers status moves by each species' role

**Branch**: `043-role-status-offers` | **Date**: 2026-12-07 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/043-role-status-offers/spec.md`

## Summary

The work is in the optimizer (Python); the battle player, the trainer-AI port, the screen and the replay are untouched:

1. **Roles** (`optimizer/candidates.py`): `role_of(species)` by rule A (research R2).
2. **Offers**: the status moves in R1's seven groups, read from the player's own tables; R3's values over the League; R4's shapes per
   role build up to six role sets per member at pass B, with today's setup set as an Attacker's first shape.
3. **Role check** (`optimizer/run.py`): today's setup check extended: per member in slot order, at most 2 (Attacker) or 3 (Bulky,
   Support) sets tested; the setup set keeps one fixed batch; role sets use the sequential test C′ (clarify Q3, R6); unbuildable sets
   skipped (R5); the item rule R7.
4. **Switch-off**: `OptimizeRequest.status_offers` / `--no-status-offers` (R8): off = `main`'s result without the volatile fields.
5. **Report**: the role per member; the role check's entries (R9); README.
6. **Measurement**: the stall gap on 042's check team (2,000 pairs), the run time, acceptance on both codes (R10).

## Technical Context

**Language/Version**: Python 3.12 (`uv`); Node only as the unchanged battle worker

**Primary Dependencies**:
- `src/platsim/optimizer/candidates.py` (`member_candidates`, `MemberCandidates`, `boost_score`, `expectimax_self_boosts`,
  `league_opponents`, `_status_can_land`, `_repaired`, `coverage`, `held_item_candidates`);
- `src/platsim/optimizer/run.py` (`_build_cands`, the setup check at `level_search`, `_paired`, `_optimizer_provenance`, the
  fingerprint);
- `src/platsim/optimizer/api.py` (`OptimizeRequest`), `src/platsim/cli.py` (the flag), `src/platsim/web/` (the request form only if
  it lists request options; checked in the task);
- `src/platsim/report/` (member rows, CSV);
- `src/platsim/stats.py` (`mcnemar_exact_p`), `src/platsim/sampling.py` (`derive_seed`).

**Storage**: `runs/043-evidence/` (local); small copies under `specs/043-role-status-offers/evidence/`

**Testing**: pytest `tests/unit/test_role_offers.py` (new: roles, offers, shapes, invariants, the sequential rule, the switch-off);
the existing optimizer and report tests; a fixture update only where a stored candidate summary gains the new keys (listed in the
validation log).

**Target Platform**: this machine, 16 workers, measurements alone

**Project Type**: CLI / library

**Performance Goals**: the extra role-check time measured and stated (FR-008, SC-005); estimate per set 8 to 15 s in quick.

**Constraints**: the player and the replay byte-identical (FR-015); greedy unchanged (FR-009); off = `main` (FR-010).

**Scale/Scope**: four stories, one layer (the optimizer) plus the report's text, about 26 tasks. Machine time: the stall gap (about 5
min), three B2 quick runs and two check-team quick runs (about 1 h), the gates (about 1 h 45 min).

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | effects, copies (TM06, TM76 one copy; TM04/08/61/73 post-game) and abilities from the decomp-derived data |
| II. Showdown is the engine | Pass | untouched |
| III. Legality | Pass | role sets from the legality code; the copies by R5; the validator on every output; the pre-evolution note |
| IV. Reproducible, honest | Pass | seeded batches extending today's seeds; adoption only at p < 0.05 with the set ahead; every look recorded |
| V. Positive controls | Pass | the zero-learner TMs checked against found learners (R1); Blissey's set; a constructed adoption; a skip |
| VI. Reference-first | Justified exception | the shapes, the scoring rule and the bound are search tuning without a reference (Complexity Tracking) |
| VII. Competent player | Pass | only moves the player uses as a competent player would; the stall gap is measured and recorded as a known limitation |

Post-design re-check: unchanged.

## Project Structure

```text
specs/043-role-status-offers/        plan.md research.md data-model.md quickstart.md contracts/ scripts/ evidence/ tasks.md validation-log.md
src/platsim/optimizer/candidates.py  roles, groups, values, shapes, role sets; the docstring's step 6
src/platsim/optimizer/run.py         the role check; the fingerprint and provenance; the docstring's stage 5
src/platsim/optimizer/api.py         status_offers
src/platsim/cli.py                   --no-status-offers
src/platsim/report/                  role in the member rows and the CSV
tests/unit/test_role_offers.py       NEW
README.md, FUTURE-FEATURES.md, RUN-STATE.md
```

## Phase 0: [research.md](research.md) R1 to R10. Phase 1: [data-model.md](data-model.md), [contracts/role-check.md](contracts/role-check.md), [quickstart.md](quickstart.md).

## Complexity Tracking

| Item | Why | Reference? |
|---|---|---|
| R3's scoring rule and R4's shapes | the screen cannot value status moves; the role check plays the sets, so the rule only orders them | none; adoption is decided by battles (Principle IV); recorded as search tuning in the README and the result |
| The bound 2 / 3 sets per member | owner's choice (clarify Q2) for run time | none; the stall gap and the check-team run show what it tests |
| The sequential test C′ | owner's choice (clarify Q3) for power at run time | simulated (`evidence/power043.py`), false adoption about 3% |

## Risks

- **Nothing adopted on B2**: all six members are Attackers with utility sets; likely indistinguishable. FR-014 then needs identity of
  the attack sets and levels only; the measured cost is the result.
- **The two-turn player undervalues stall** (owner's expected risk): the stall gap measures it; a Support set may lose. That is a
  finding for the retune, not a failure of the feature.
- **A falsely adopted set** (about 3% per set): the final average level must not rise on B2 (FR-014); otherwise the owner decides.
- **Fixtures with candidate summaries**: the new keys appear only when on; stored results read by the web (`setup_check` key kept).
- **Size**: about 26 tasks, at the limit; the stall gap is the split line.
