# Validation log: 046, the move-hit record cleared after every action (v5 retune R1)

## Setup (T001, 2026-12-10 9:55 AM EST)

- Branch `046-move-hit-clear` from `main` a7c6df1. `main`'s sim_code_hash, as R0 recorded it: sha256:7466511727d37822b11726f3857e5d0bffb52d3d80f2af7b62356ea1b2a372a9
  (`runs/v5-r0/sides/*.json`).
- **The decomp, read 2026-12-10** (`pokeplatinum/src/battle/battle_controller_player.c`):
  - `BattleControllerPlayer_MoveEnd` (:3962) calls `BattleControllerPlayer_ClearFlags` (:3986). `ClearFlags` (:4379) sets
    `battleCtx->moveHit[battleCtx->attacker] = MOVE_NONE` (:4389).
  - Every action routes to `BATTLE_CONTROL_MOVE_END`: `commandNext` at :1973, :1999, :2016, :2028, :2043, :2064 and :2087; the
    command at :3959 and :4008.
  - The live tracker clears on `|move|` by the subject and on `|cant|` (`sim/ai/opponent.mjs:148`, `:152`).
- **The model, before the change** (`sim/policy/expectimax2.mjs`): it clears in `applyHit` (:1108), `doSwitch` (:915),
  `flinchStop` (:780), and for the AI's Full Restore (:1342). No other path clears.

## The change and the tests (T003 to T006, 2026-12-10)

- T004 red, before the change: 11 of 15 new tests failed, each on its knob-on assertion; the knob-off controls held.
- Three test-design fixes before green:
  - The knob-off control is read only where the foe's move did not land. A landed hit already clears the mover today, and
    "the player at full HP" is not a safe test because Rest heals a hit back to full; "no hit recorded on the player" is.
  - The no-target case excludes branches where Brave Bird knocked the foe out. Those are the not-alive case, and correctly keep
    the hit's record.
  - The "nothing else changes" test compares probability mass per end state with the record zeroed, because branches that
    differ only in the record merge when the knob is on.
- T005: one guarded clear in `resolveTurn`'s mover loop, plus the `hitClear` candidate key in `sim/gauntlet.mjs`.
  `hit_clear.test.mjs` and `flinch.test.mjs`: 27 pass, 0 fail.
- T006: Node suite inside `sim/`, 9:58 to 10:00 AM EST: **550 tests, 550 pass, 0 fail, exit 0** (535 + 15 new). The replay and
  determinism tests pass, so the digests are unchanged.

## v4 identity (T007, SC-002, 2026-12-10 10:00 to 10:01 AM EST)

v4 on this branch (sim_code_hash sha256:9bddfca579445e0e...) against `main`'s R0 sides (sha256:7466511727d37822...), the first
200 gauntlets on the same seeds:
- b2: first_seeds equal; 0 discordant of 200 (183 and 183 cleared);
- stall: first_seeds equal; 0 discordant of 200 (144 and 144 cleared).

With the replay and determinism digests unchanged (T006), v4 is unchanged.

## The panel (T008, T009; SC-003 to SC-005; 2026-12-10, 10:01 to 10:42 AM EST)

The reference `expectimax2-v4?kPly2=2` and the candidate `...&hitClear=1` on R0's eight teams: 2,000 paired gauntlets each, the
same seeds as R0 (`v5-r0|<team>`), Shift, against decomp-ai. Evidence: `runs/046-evidence/` (copies in `evidence/`).

**Positive control.** The reference on this branch reproduces R0's `kPly2=2` clear rates exactly on all eight teams (for example,
rain 0.8710 and stall 0.7335), as it must with the knob off.

| team | reference | + hitClear | only cand / only ref | p |
|---|---|---|---|---|
| b2thr | 0.8005 | 0.7950 | 160 / 171 | 0.58 |
| b2 | 0.9485 | 0.9500 | 46 / 43 | 0.83 |
| check | 0.9350 | 0.9350 | 36 / 36 | 1.0 |
| stall | 0.7335 | 0.7385 | 105 / 95 | 0.53 |
| heal | 0.8090 | 0.8040 | 110 / 120 | 0.55 |
| **rain** | **0.8710** | **0.8470** | **138 / 186** | **0.0089 (supported loss)** |
| ref | 0.9825 | 0.9780 | 5 / 14 | 0.064 |
| bench | 0.9570 | 0.9565 | 14 / 15 | 1.0 |

- **SC-003:** measured. One supported loss: rain, -2.4 points. Handled by FR-009 below (clarify Q3: adopted anyway).
- **SC-004, the stall gap** (check minus stall): reference 0.2015, with the fix 0.1965. Not narrowed by a supported amount.
- **SC-005, speed:** reference 13.22, with the fix 13.28 gauntlets/s over the panel (+0.5%). Passes.
- **Failed moves:** heal team 135 → 107, stall team 458 → 454; the rest are unchanged or within a few.

### FR-009: the rain loss, diagnosed from the decision counts

Voluntary switches per arm (reference → with the fix):
- **The B2 six:** b2thr +4.2%, b2 +4.5%, rain +11.1%.
- **The other teams:** check -2.5%, stall -0.9%, heal -3.2%, ref 0.0%, bench -0.7%.

On rain the extra losses are at Lucian (51 → 81) and Cynthia (201 → 220).

**The mechanism** (a hypothesis from the counts and the AI code, not traced decision by decision). The trainer AI's switch rules
read the record: `hasPartyMemberWithSuperEffectiveMove`, the absorb-ability switch and the Natural Cure switch
(`sim/ai/switch.mjs:310-380`). A stale record told the model the AI's Pokemon had just been hit by a move it may answer by switching
to a teammate that hits back super-effectively. The model then expected more AI switches than the game makes. With the record
correct, it foresees the AI's Pokemon staying in. On the attacking B2 six it answers that by switching more itself, which costs
switch-in damage. The stale record was hiding a weakness of the two-turn leaf and search: how they value switching tempo, the
second-ply switches. That is R2 and R3's ground.

**Recorded as a known limitation** (README). Under the decided v5 acceptance rule, R2 or R3 must win the rain loss back before v5
ships; R2's measurement watches voluntary switches on the B2 teams.

## Gates (T012, 2026-12-10)

- Node suite inside `sim/`, 10:44 to 10:46 AM EST: **550 tests, 550 pass, 0 fail, exit 0**.
- Full pytest, 10:46 AM to 12:43 PM EST: **811 passed, 4 xfailed, 1 warning in 6,998.54 s (1 h 56 min), exit 0**.
- `git diff main --stat`: only the planned files (two `sim/` files, the new test, the spec folder and the docs). The
  `.claude/scheduled_tasks.lock` deletion is the owner's unstaged working-tree change, not committed.
- **Merge rule:** SC-001 to SC-006 met. SC-003 has one supported loss (rain), handled by FR-009 as clarify Q3 decided. Merged.
