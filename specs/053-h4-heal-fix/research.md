# Research: 053, fix H = 4's heal loss

## R1. Where the loss sits (from the cached sides, read 2026-12-18)

- **Decision**: start the diagnosis at Cynthia.
- **Evidence** (2,000 R0 heal gauntlets each; v5 = `runs/051-evidence/sides/heal__...horizon_1__2000.json`, H = 4 =
  `runs/052-evidence/sides/heal__...horizon_4__2000.json`, both under code hash `sha256:d136a6b8...`):
  - clears 1,639 (v5) vs 1,474 (H = 4); losses at Cynthia 349 vs 502, at Lucian 7 vs 21; Flint 3 and 3; Aaron 2 vs 0;
  - discordant gauntlets: v5 clears and H = 4 loses 428; the reverse 263 (net 165);
  - move use (v5 → H = 4): Leech Seed 218 → 5,073; Toxic 3,572 → 7,957; Recover 8,036 → 12,776; Giga Drain 1,337 → 4,452;
    Dream Eater 350 → 1,178; Hydro Pump 4,874 → 1,211; Grass Knot 14,342 → 12,304; Close Combat 5,044 → 3,627;
  - voluntary switches 20,230 → 42,090; turns 115,908 → 143,148;
  - failed moves: Dream Eater 95 → 995, Leech Seed 15 → 278, Toxic 44 → 118, Sing 29 → 110, Recover 36 → 104.
- **Reading (unverified until the replay)**: H = 4 trades attacks for slow residual lines (Leech Seed, Toxic, drain, heal) and
  switches twice as often; Cynthia's team is where that loses. This matches 047's finding that a one-sided horizon over-values
  status and stall lines. Which of these lines costs the clears is what Phase A must show.

## R2. Diagnosis method

- **Decision**: replay both players on the same R0 seeds with a wrapper that logs every decision; pair the streams per battle.
- **Rationale**: each battle's seed is fixed (`deriveSeed(request.seed, 0, i)` in `sim/gauntlet.mjs`) and the search uses its own
  private streams (seeded from the policy's `seedName`, the same `expectimax2-v4` for both), so two players see the same position
  until their first differing choice. The first differing decision in a battle is a clean point of divergence; later decisions
  are not comparable and are only counted in aggregate.
- **Caveat**: a gauntlet's later battles start from the carried state of earlier ones, so a battle-level divergence is counted only
  in the first battle where the decision streams differ, plus a per-battle aggregate of kinds for the battle that was lost.
- **Positive controls**: replay clears equal the cached sides (all 2,000 per player); the pairing function reports no divergence
  for two identical streams and the right index for a planted one.
- **Alternatives**: comparing only aggregate counts (already done in R1; cannot tell cause from effect); replaying from saved
  states (no state snapshots exist).

## R3. Decision kinds

- **Decision**: `attack` (a damaging move), `status:<id>` (non-damaging move by id, including Leech Seed, Toxic, Sing, Wish),
  `heal:<id>` (Recover and similar self-heals; Giga Drain and Dream Eater count as attacks but are also listed by id), `switch`
  (voluntary), plus a `failed` flag from the log (`-fail` / `-immune` right after the move, 051's count, so totals match the sides) and a
  separate `missed` flag (`-miss`).

## R4. The fix (open until the owner approves; FR-012)

- **Approved by the owner 2026-12-18, with a grid** (k = 0, 1, 2 extra steps; "rounded up" was dropped as nearly equal to
  floor + 1). **Proposal (2026-12-18)**: a race-capped horizon, key `hzCap`: the horizon runs
  min(H, floor(expected turns until either active is KO'd by the other's best attack)) steps, at least 1. Evidence: diag.md
  section 5 (the over-credit is largest when the damage race is short) and the scratch prototype (fixes T1 and T8; T28 only
  partly, through the second ply).
- **Decision**: chosen after Phase A from what the breakdowns show, then written here and approved by the owner.
- **Bounds**: one candidate key, off by default, on top of H = 4; not 048's two-sided horizon; not a `wFR` or `matchW` weight.
- **Candidate shapes to test against the diagnosis** (none chosen): a horizon that discounts later steps; a horizon applied only
  when no faster KO is available; a cap on how much residual damage the horizon may credit per step; limiting the horizon to the
  foe's side effects. The breakdown decides which, if any, fits.

## R5. Code hash and cached sides

- **Decision**: after Phase B's code change, rerun v5, the reference and H = 4 on every team the comparison uses and require
  equality with the cached sides gauntlet for gauntlet; any mismatch stops the run.
- **Rationale**: the side caches are keyed by `sim_code_hash`; an off-by-default key must not change play (FR-003).

## R6. Grid pick (clarified 2026-12-18)

- **Decision**: among grid values whose heal change against v5 is above −0.5 of a level, take the one with the largest stall gain
  against v5; if none clears −0.5, the one with the best heal change. Implemented as a pure function with a unit test.
