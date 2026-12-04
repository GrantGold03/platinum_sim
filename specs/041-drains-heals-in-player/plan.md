# Implementation Plan: Drains and over-time heals in the battle player

**Branch**: `041-drains-heals-in-player` | **Date**: 2026-12-04 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/041-drains-heals-in-player/spec.md`

## Summary

The work is in `sim/policy/expectimax2.mjs`, behind a new v4 knob `drainHeal` (absent from V4_OPTS until the check passes, then on;
never read by v1 and v2):

1. **State**: per active Pokemon `seeded`, `rooted`, `ring`; per side `wish` (turns left). Read from the live volatiles and slot
   condition in `monFromReal` / `rootState`, copied by `cloneMon` / `cloneState`, appended to `signature` only when set
   (data-model).
2. **Moves**: in `statusMove`, Leech Seed (targeted: accuracy 90, Protect, Grass immunity, already seeded), Ingrain, Aqua Ring and
   Wish (self, fail if already set), with the game's rules (research R1). In `execMove`, Dream Eater fails against a target not asleep;
   in `applyHit`, its heal (floor of the capped damage / 2, minimum 1, then Big Root).
3. **End of turn**: Wish at the field step (before the weather); then per Pokemon Ingrain and Aqua Ring before Leftovers, and Leech
   Seed after Black Sludge, before poison and burn (L6). Big Root on each heal except Wish (L7); Liquid Ooze and Magic Guard (L1d,
   L1e); the recipient-fainted skip (L1c).
4. **Switching**: `doSwitch` clears the outgoing Pokemon's seed, root and ring; `ply2Acts` offers a rooted Pokemon no voluntary switch.
   The root already obeys the live `trapped` flag. The Shift offer is unchanged (L2c).
5. **The AI's view**: `shadowBattle` writes the predicted `leechseed`, `ingrain`, `aquaring` volatiles and the `wish` slot condition
   when they differ from the live ones.

**Engine**: nothing reachable differs (R1). L2e (Roar against a rooted Pokemon with other flags) is ledgered as accepted in
`src/platsim/divergence/mechanics.py`; `sim/item_patches.mjs` is untouched.

**Measurement** (R4): 037's pattern. A constructed check team (B4 with Gardevoir for Bronzong: R3), 2,000 pairs under Shift on fresh
seeds with the per-trainer tally and move-use counts; the standing teams' identity (logs identical with the knob on); then acceptance on
both codes, where everything is expected identical.

## Technical Context

**Language/Version**: Node (the player, `sim/`), Python 3.12 (`uv`; the scripts and the ledger)

**Primary Dependencies**:
- `sim/policy/expectimax2.mjs` (`monFromReal`, `cloneMon`, `rootState`, `signature`, `statusMove`, `execMove`, `applyHit`,
  `endOfTurn`, `doSwitch`, `ply2Acts`, `shadowBattle`, header notes, KNOWN GAPS);
- `sim/gauntlet.mjs` (`CANDIDATE_KEYS.drainHeal`);
- the AI port's existing reads (`sim/ai/adapter.mjs`), unchanged;
- 040's scripts, copied and extended with move-use counts.

**Storage**: `runs/041-evidence/` (local), with small copies under `specs/041-drains-heals-in-player/evidence/`

**Testing**:
- Node: `sim/test/drainheal.test.mjs` (new), modelled on `weather.test.mjs`: constructed engine battles for each R1 rule (the engine
  comparison), constructed player states for each spec scenario, the knob, the shadow view. The replay test unchanged.
- pytest: the ledger entry's test (`tests/integration/test_divergences.py`).

**Target Platform**: this machine, 16 workers, measurements alone

**Project Type**: CLI/library (worker)

**Performance Goals**: recorded, no gate. The standing teams see no new state, so their cost is a few flag reads per turn.

**Constraints**:
- the engine and the optimizer are untouched (the snapshot is identical);
- `sim_code_hash` changes;
- knob off = today's play, byte for byte; knob on = today's play for any team without the five moves.

**Scale/Scope**: four stories, one layer (the player), about 20 tasks. Machine time: one 2,000-pair check (about 5 min), the identity
runs, acceptance (about 35 min for both sides), the gates (about 1 h 45 min).

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | every rule cited from the decomp (R1); the two spec-changing claims checked directly |
| II. Showdown is the engine | Pass | untouched; one difference (L2e) ledgered, not reachable |
| III. Legality | Pass | nothing offered changes; the check team is validated by the legality code |
| IV. Reproducible | Pass | deterministic model; fresh seeds for the check |
| V. Positive controls | Pass | constructed cases per rule; knob off = today (the replay); the pairing control; the 038 and AI control modes; the identity run on the standing teams |
| VI. Reference-first | Pass | the knob-off player is the reference; measured before the default flips |
| VII. Competent player | Pass | a competent player knows what these moves do; the README states what changed and on which team. The horizon's undervaluing of long heals is recorded as a known gap, deferred to the retune (clarify) |

Post-design re-check: unchanged (Pass on all seven).

## Project Structure

```text
specs/041-drains-heals-in-player/   plan.md research.md data-model.md quickstart.md contracts/ scripts/ evidence/ tasks.md validation-log.md
sim/policy/expectimax2.mjs          the model; header notes and KNOWN GAPS
sim/gauntlet.mjs                    CANDIDATE_KEYS.drainHeal
sim/test/drainheal.test.mjs         NEW: engine comparisons, constructed player cases, the knob
sim/test/expectimax2.test.mjs       the V4_OPTS pin gains drainHeal at the flip
src/platsim/divergence/mechanics.py ledger entry L2e (accepted); data/divergences.json regenerated
README.md, FUTURE-FEATURES.md, RUN-STATE.md
```

## Phase 0: Research — [research.md](research.md) R1 to R5. Phase 1: [data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md).

## Risks

- **Found in T012**: the reference team's Gardevoir knows Wish, so the model changes the reference team's play and the replay's v4
  entry. The reference team gets the 2,000-pair check; the replay's v4 entry is re-recorded at the flip; acceptance expects the
  reference team's identity evaluation to differ.

- **The model is idle on the standing teams**: a bug that sets state with none of the moves present would change their play. The
  identity run catches it.
- **The check team may not validate** (the move relearner for Wish, the pre-evolution sources): R3's alternative is ready.
- **The two-turn horizon**: the player will rarely choose Aqua Ring or Ingrain, so the check may show few uses and no difference.
  That is a finding, recorded with the move-use counts; valuing later turns is the retune's question (clarify).
- **Cache keys**: the new state does not enter the damage table (damage does not depend on it), so `dmgKey` is unchanged; the 038
  control mode confirms it.
- **A supported loss** stops the feature at a report to the owner.
