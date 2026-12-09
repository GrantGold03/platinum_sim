# Implementation Plan: The optimizer offers the drain and over-time heal moves, and Dream Eater beside a sleep move (045)

**Branch**: `045-drain-heal-offers` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/045-drain-heal-offers/spec.md`

## Summary

The work is in the optimizer (Python); the battle player, the trainer-AI port, the screen and the replay are untouched (FR-011):

1. **Offers** (`optimizer/candidates.py`, research R1, R2): `heal_kind`, the member's legal heal moves and its sleep offer (own sleep
   move + Dream Eater by TM85), and its best 1 to 3 attacks; 043's `status_group` and the attack pool unchanged.
2. **Scoring** (R4): League-averaged heal values at Big Root's factor, minus the coverage loss; orders sets and members (search
   tuning).
3. **The heal phase** (`optimizer/run.py`, R3, R5, R6): after 044a's field phase (or phase 1 when it is off): each member's best set
   built on its current set (status moves kept, at least two attacks), members by score, Big Root to the first adopted user and 043's
   item rule after it; 044a's `play` closure, seeds and test.
4. **Switch** (R7): `heal_offers` / `--no-heal-offers`; off = `main` (044a).
5. **Report** (R8), README, acceptance on both codes and the run time (R9).

## Technical Context

**Language/Version**: Python 3.14 (`uv`); Node only as the unchanged battle worker

**Primary Dependencies**:
- `src/platsim/optimizer/candidates.py` (`member_candidates`, `MemberCandidates`, `_best_attacks`, `offered_status_moves`,
  `status_value`, `_can_inflict`, `_league_mons`, `coverage`, `held_item_candidates`, `BIG_ROOT_EFFECT`, `STATUS_STAY`);
- `src/platsim/optimizer/run.py` (`_role_check` and its `play` closure, `_field_phase`, `_status_moves`, `role_set_item`,
  `job_fingerprint`, `_optimizer_provenance`);
- `src/platsim/optimizer/allocation.py`, `src/platsim/optimizer/api.py`, `src/platsim/cli.py` (the switch);
- README, FUTURE-FEATURES, RUN-STATE, `docs/ARCHITECTURE.md`.

**Storage**: `runs/045-evidence/` (local); small copies under `specs/045-drain-heal-offers/evidence/`

**Testing**: pytest `tests/unit/test_heal_offers.py` (new: offers, scoring, set rule, the phase on a fake pool, the switch-off
fixture); `test_field_offers.py`, `test_role_offers.py` and `test_marginal_coverage.py`'s fake `member_candidates` (must accept
`heal_offers`) pass; `tests/integration/test_optimize_small.py`'s kind assertion extended to `heal` and `sleep`.

**Target Platform**: this machine, 16 workers, measurements alone

**Project Type**: CLI / library

**Performance Goals**: the extra role-check time measured and stated (FR-013); candidate build time with the offers on stated.

**Constraints**: the player and replay byte-identical (FR-011); greedy unchanged (FR-008); off = `main` (FR-007); phases 1 and 2
byte-identical with the offers on (their entries precede the heal entries unchanged); no wall time in result.json.

**Scale/Scope**: three stories, one layer (the optimizer), about 22 tasks. Machine time: six quick runs (about 1 h 10 min) and the
gates (about 2 h).

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | moves by decomp effect; Big Root by hold effect and param (30); copies from the ledger; the move rules as 041 checked them against the decomp |
| II. Showdown is the engine | Pass | untouched |
| III. Legality | Pass | every set built through the legality code and the copy limits (Big Root 1, TM85 1); the validator on every output |
| IV. Reproducible, honest | Pass | 043's seeds and sequential test; adoption only at p < 0.05 with the set ahead; every look and skip recorded; no wall time in result.json |
| V. Positive controls | Pass | R10: the learner script; a constructed adoption and refusal; the Grass-only zero case; the switch-off fixture captured on `main` |
| VI. Reference-first | Justified exception | R4's scoring rule is search tuning without a reference (Complexity Tracking) |
| VII. Competent player | Pass | only moves the player plays with their effect (041); Dream Eater only beside the member's own sleep move; Big Root where the game applies it |

Post-design re-check: unchanged.

## Spec amendment from the design (R3)

FR-002 and FR-006 say a set built on an adopted set takes the added move "in place of its weakest attack". The design applies one rule
to every member: its current status moves kept, the added move(s), and the remaining slots re-chosen by the coverage rule (never
worse in coverage than dropping one attack, and the rule every role set uses). The spec's wording is aligned to this rule; the
owner's decisions (every member, the bound exemption, at least two attacks) are unchanged.

## Project Structure

```text
specs/045-drain-heal-offers/         plan.md research.md data-model.md quickstart.md contracts/ scripts/ evidence/ tasks.md validation-log.md
src/platsim/optimizer/candidates.py  heal_kind, heal and sleep offers, best_attacks, heal scoring; the docstring's step 9
src/platsim/optimizer/run.py         the heal phase; the switch in the fingerprint and provenance; the docstring's stage 5
src/platsim/optimizer/allocation.py  the switch passed to rebuilds
src/platsim/optimizer/api.py         heal_offers
src/platsim/cli.py                   --no-heal-offers
tests/unit/test_heal_offers.py       NEW
tests/fixtures/heal_offers_off_summaries.json  NEW, captured on main
README.md, FUTURE-FEATURES.md, RUN-STATE.md, docs/ARCHITECTURE.md
```

## Phase 0: [research.md](research.md) R1 to R10. Phase 1: [data-model.md](data-model.md), [contracts/heal-check.md](contracts/heal-check.md), [quickstart.md](quickstart.md).

## Complexity Tracking

| Item | Why | Reference? |
|---|---|---|
| R4's scoring rule (League-averaged heal values over 4 turns, Big Root 1.3, Dream Eater's assumed half-bar hit, minus coverage loss) | orders sets and members, and so who gets Big Root first | none; adoption is decided by battles (Principle IV); stated as search tuning in the README and every report |
| Sets on top of adopted sets, exempt from the role bound | the owner's decisions (clarify Q1, Q2) | none needed: the role check plays the whole team |
| Big Root fallback to 043's item rule | the owner's decision (clarify Q3) | none |

## Risks

- **Nothing adopted**: the two-turn player sees heals only within its look-ahead (041); FR-012 then needs identity and the cost is
  the run time. A low adoption rate is a finding for the retunes (FUTURE-FEATURES).
- **Run time**: every member with an offer is tested once; on the check team four or five members may be tested (about 20 to 70 s
  each at quick).
- **Ingrain's trap** may lose battles the score cannot see; the battles decide.
- **A set adopted that lowers levels via the runner-up** (043's pattern): the runner-up comparison is unchanged (owner); FR-012 judges
  the final level only.
