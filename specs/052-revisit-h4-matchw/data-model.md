# Data Model: 052

- **Candidate** (`rev052.CANDS`): a short id and a policy name.
  - `h4` = `expectimax2-v4?kPly2=2&hitClear=1&horizon=4`
  - `mw0.1`, `mw0.25`, `mw0.5` = `expectimax2-v4?kPly2=2&hitClear=1&horizon=1&matchW=<w>`
- **Side** (R0's cache JSON, unchanged): `team`, `policy`, `n`, `cleared[]`, `first_seeds[]`, `lost_at{}`, `gauntlets_per_s`,
  `sim_code_hash`, `counts` (with 051's `noprog` and `failed`).
- **Row** (one team, one candidate): `team`, `vs_v5` and `vs_ref` (050's `change()` dicts: `base`, `cand`, `levels`,
  `levels_ci95`, `step`, `approx`), `noprog`, `noprog_v5`, `speed`, `speed_v5`, `lucian` (`lost_at["lucian"]` for the candidate,
  v5 and the reference).
- **Verdict** (per comparison): `fails` (a list of teams), `worst_team`, `worst_levels`, `gap_base`, `gap_cand`, `gap_narrows`,
  `passes`. The ref team's rule is the interval upper end below −0.5 (clarify Q1). The candidate passes = both comparisons pass.
- **Summary**: one line per candidate (the verdict, stall in levels against v5, the worst team, speed); `passing[]`; `best`
  (R5), or none.
