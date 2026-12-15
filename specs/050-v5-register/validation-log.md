# Validation log: 050 (the v5 rule in levels; registering expectimax2-v5)

## T001: the base and the rule

- **Base**: `main` 70e74de (049 merged with its `matchW` knob off). Branch `050-v5-register`. Started 2026-12-15 1:14 PM EST.
- **The owner's restated rule (2026-12-14)**:
  - no R0 panel team loses more than 0.5 of a level against the reference `expectimax2-v4?kPly2=2`;
  - the stall gap (check rate minus stall rate) narrows.
  It replaces the 2026-12-09 rule ("no statistically supported clear-rate loss on any panel team").
- **Clarify Q1**: `expectimax2-v5` is registered as a named player only; `expectimax2-v4` stays the default until R5.
- **Research**:
  - R1: one level lower on every member, 2,000 gauntlets on the team's own R0 seeds (`v5-r0|<team>`), paired with the cached
    reference side; a team illegal one level lower is calibrated one level higher.
  - R2: the step is the paired difference (base − lowered); a normal 95% interval on the paired differences. A change's interval
    in levels is the change's own paired interval divided by the step.
  - R3: v5 is judged on 047's panel; 046 to 049 are restated from their caches (never rerun).
  - R4: `V5_OPTS = { ...V4_OPTS, kPly2: 2, hitClear: true, horizon: 1, seedName: 'expectimax2-v4' }`.

## T002: `scripts/levels.py`

Modes `calibrate`, `judge`, `identity`. Dry checks before the run:
- **Legality of every lowered team**: b2thr, b2, check, heal, rain and ref are legal one level lower. **Stall is not**: its
  Gardevoir's Hypnosis (`MOVE_NOT_LEARNABLE`: Gardevoir learns it at Lv 60, and stall's Gardevoir is at 60, 59 when lowered).
  This is a positive control on the legality check. Stall is calibrated one level higher (FR-002), which is legal. Bench is a
  worker fixture and is lowered directly (as in R0).
- **The paired helper** reproduces 047's b2thr pair: v5 − reference = −0.0230 (0.7775 − 0.8005).

## T003: points per level (US1, SC-001)

`levels.py calibrate`, 2026-12-15 1:17:50 to 1:40:54 PM EST, alone, pool 16, sim_code_hash sha256:5453bea87de4...
(the base sides are 047's, hash sha256:2ebf2b9b4c8d...; 049's base reproduced 047 seed by seed). `evidence/steps.json`,
`evidence/calibrate.log`.

| team | direction | reference at its levels | one level off | points per level [95%] |
|---|---|---|---|---|
| b2thr | down | 0.8005 | 0.3770 | 42.35 [39.62, 45.08] |
| b2 | down | 0.9485 | 0.7950 | 15.35 [13.41, 17.29] |
| check | down | 0.9350 | 0.8415 | 9.35 [7.42, 11.28] |
| stall | **up** (FR-002) | 0.7335 | 0.7735 | 4.00 [1.35, 6.65] |
| heal | down | 0.8090 | 0.6595 | 14.95 [12.30, 17.60] |
| rain | down | 0.8710 | 0.5630 | 30.80 [28.21, 33.39] |
| ref | down | 0.9825 | 0.9740 | 0.85 [−0.05, 1.75] |
| bench | down | 0.9570 | 0.9135 | 4.35 [2.86, 5.84] |

- **b2thr check against R0** (scenario 2): R0's v4, 500 runs, b2 at −1 0.80 and at −2 0.352 (44.8 points); the reference here,
  2,000 runs, 42.35 [39.62, 45.08]. Consistent. b2's own step (15.35) matches R0's 0.9415 to 0.80 (14.2).
- **Weak steps**: the ref team's step (0.85 points) has an interval that includes 0, so on that team a loss of 0.43 points
  already counts as half a level. Stall's step is measured upward and is small (4.0 points); its conversions are approximate.

## T004: the v5 verdict (US2, SC-002)

`levels.py judge`, 1:41 PM EST. `evidence/levels-report.md` / `.json`.

| team | reference | v5 | change | in levels |
|---|---|---|---|---|
| b2thr | 0.8005 | 0.7775 | −2.30 pts [−4.30, −0.30] | −0.054 [−0.102, −0.007] |
| b2 | 0.9485 | 0.9500 | +0.15 | +0.010 |
| check | 0.9350 | 0.9420 | +0.70 | +0.075 |
| stall | 0.7335 | 0.7715 | +3.80 pts [+1.20, +6.40] | +0.950 (approx., up step) |
| heal | 0.8090 | 0.8195 | +1.05 | +0.070 |
| rain | 0.8710 | 0.8560 | −1.50 pts [−3.32, +0.32] | −0.049 [−0.108, +0.010] |
| ref | 0.9825 | 0.9900 | +0.75 pts [+0.12, +1.38] | +0.882 (approx.) |
| bench | 0.9570 | 0.9545 | −0.25 pts [−0.95, +0.45] | −0.057 [−0.218, +0.103] |

- No team loses more than 0.5 of a level: the worst is bench, −0.057 (b2thr −0.054). Even the intervals' lower ends stay above
  −0.5 on every team (bench −0.218 is the lowest).
- The stall gap narrows: 0.2015 → 0.1705.
- **Verdict: PASS.** v5 is registered (T005 to T008).

## T005 to T007: the registration (US3)

- **T005, red**: `sim/test/v5_registration.test.mjs` written first; it failed to load (`does not provide an export named
  'EXPECTIMAX2_V5'`).
- **T006, the change**: `EXPECTIMAX2_V5`, `V5_OPTS = Object.freeze({ ...V4_OPTS, kPly2: 2, hitClear: true, horizon: 1,
  seedName: EXPECTIMAX2_V4 })` and `expectimax2v5` in `sim/policy/expectimax2.mjs` (with a header note); registered in
  `sim/gauntlet.mjs`. The new test: **3 / 3 green**:
  - the name is registered, `playerPolicyFor` returns it, and the options are the candidate's;
  - v1, v2 and v4 options are unchanged;
  - two bench gauntlets (Aaron and Bertha, full logs) are identical, battle by battle and line by line, to the candidate's.
    The control, the same options seeded from the policy's own name, played differently, so the identity is not vacuous. The
    gauntlets are real (seed `v5-reg-0`: Aaron won in 11 turns, Bertha lost in 22; logs of 179 and 360 lines).
- **T007, Node suite** inside `sim/`, alone, 1:41:53 to 1:44:21 PM EST: **589 / 589 pass**, 0 fail (586 at 049's gate, plus the 3
  new tests). Every replay fixture, digest and determinism test passes unchanged (FR-006).

## T008: identity (SC-003, SC-004)

`levels.py identity`, 1:44:40 to 1:47:03 PM EST, alone, branch hash sha256:91dd37aa6e0c... `evidence/identity.log`.
- **SC-003, v5 = the candidate**: b2 186 / 200 both, stall 147 / 200 both, **0 discordant**; first seeds, clears, losses by
  trainer and every decision count (moves, switches, turns) equal.
- **Against 047's cached panel** (the sides the verdict used): the registered v5's 200 gauntlets equal the first 200 of 047's
  candidate side on b2 (186) and stall (147), 0 discordant, first seeds equal. So the name plays what was judged.
- **SC-004, v4 = `main`**: b2 183 / 183, stall 144 / 144 against `main`'s R0 sides, first seeds equal, **0 discordant**.

## T009: 046 to 049 in levels (US4, SC-005, FR-008)

From `evidence/levels-report.md` (each against its own base, converted with the reference's steps; grids measured only some
teams, so a grid setting's verdict covers only those teams, and the stall gap needs both check and stall):

| feature: setting | against | worst team (levels) | stall gap | restated rule | old rule (decided at the time) |
|---|---|---|---|---|---|
| 046: hitClear | reference | ref −0.529 (−0.45 pts; ref step 0.85 pts) | 0.2015 → 0.1965 | fails (on ref only) | adopted on correctness |
| 047: hitClear + H = 1 (v5) | reference | bench −0.057 | 0.2015 → 0.1705 | **passes** | not registered (b2thr p 0.03) |
| 047: H = 1 | hitClear | bench −0.046 | 0.1965 → 0.1705 | passes | chosen |
| 047: H = 2 | hitClear | stall −1.713, heal −0.605 | — | fails | loss |
| 047: H = 4 | hitClear | heal −0.448 (stall +3.6) | — | passes on stall, heal, rain | loss (heal) |
| 047: H = 8 | hitClear | heal −1.990 | — | fails | loss |
| 048: H = 1, 2, 4, 8 two-sided | hitClear | heal −0.65 to −1.08 | — | all fail | all failed |
| 049: matchW 0.1 | hitClear | b2thr −0.168 | — | passes on b2thr, stall, heal, rain | failed (b2thr p 1e-7) |
| 049: matchW 0.25 | hitClear | b2thr −0.157 | — | passes on the 4 teams | failed |
| 049: matchW 0.5 | hitClear | heal −0.388 | — | passes on the 4 teams | failed |
| 049: matchW 1 | hitClear | stall −4.2, heal −3.8, b2thr −0.56 | — | fails | failed |

Notes:
- **046 on the ref team**: the −0.45-point loss is a "fail" only because the ref team's step is tiny (0.85 points per level, its
  interval [−0.05, 1.75] includes 0). On that team the level conversion is unstable; 046 was adopted on correctness and is part of
  v5, which gains on ref (+0.75 pts).
- **Changed verdicts**: under the restated rule, 047's H = 4 and 049's matchW ≤ 0.5 pass on the teams their grids measured (they
  were rejected under the old rule). They were never run on the full panel, and 049's knob runs at about a quarter of the speed.
  Neither is adopted here; the owner decides whether to revisit them.

## T013: gates (SC-006)

- **Node** inside `sim/`, alone, 1:48:08 to 1:50:33 PM EST: **589 pass, 0 fail**, exit 0.
- **Full pytest**, alone, 1:50 to 3:43:42 PM EST: **811 passed, 4 xfailed, 1 warning in 6,786.01 s (1:53:06)**, exit 0 (the same
  count as 049's gate; the warning is the known third-party fastapi test-client deprecation).
