# Validation log: 048, the two-sided horizon (v5 retune R2b)

## Setup (T001, 2026-12-10)

- Branch `048-two-sided-horizon` from `main` 192069f (047 merged).
- The design is research R1 (the attack step from `damageOutcomes`, `hitChance` and `speedInfo`; charge and recharge moves at half;
  `HALVE_DEFENSE` at 0) and R2 (the speed order once per leaf; a reading of `speedInfo`, untested).

## The change and the tests (T003 to T006, 2026-12-10)

- **Order note:** the code (T005) was written before the test (T004). To keep the red step honest, the test was run against `main`'s
  `expectimax2.mjs` (the change stashed): **4 of 7 failed**, exactly the knob-on cases. The other three passed with the knob
  ignored, as they should: knob off equals 047, H = 0, and no mutation/determinism.
- **With the change:** `two_sided_horizon.test.mjs` passes 7 of 7. The test's reference implementation of research R1 is written
  independently, not by calling `horizonDamage`.
- **Node suite** inside `sim/`, 5:21 to 5:23 PM EST: **572 tests, 572 pass, 0 fail, exit 0** (565 + 7).
