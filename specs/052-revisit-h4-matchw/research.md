# Research: 052, revisit H = 4 and matchW ≤ 0.5

## R1: are both settings reachable without code changes?

- **Decision:** yes. `horizon` (047) and `matchW` (049) are entries in `CANDIDATE_KEYS` in `sim/gauntlet.mjs`. They are parsed
  on top of v4's options, so `expectimax2-v4?kPly2=2&hitClear=1&horizon=4` and `...&horizon=1&matchW=0.25` are valid names today.
- **Rationale:** 047's and 049's grids ran these names, and their sides are cached under `runs/047-evidence/sides/` and
  `runs/049-evidence/sides/`.
- **Alternatives:** none needed.

## R2: reuse v5's and the reference's sides

- **Decision:** read `runs/051-evidence/sides/<team>__<policy>__2000.json` with 050's `load_side`. Reuse a side only when its
  `sim_code_hash` equals the pool's. Otherwise rerun it into `runs/052-evidence/sides/` and require it to equal 051's side
  gauntlet for gauntlet (clears and first seeds).
- **Rationale:** 052 changes nothing in `sim/`, so the hash should match and no base needs rerunning. A hash mismatch means
  something changed; the check then shows whether play changed.
- **Alternatives:** always rerun the bases (about 50 minutes for 16 sides, which buys nothing if the hash matches); point R0's
  `SIDES` at 051's folder (rejected: a mismatch would overwrite 051's evidence).

## R3: the positive control for H = 4

- **Decision:** after each H = 4 side on stall, heal or rain, compare it with `runs/047-evidence/sides/<team>__..._horizon_4__2000.json`
  gauntlet for gauntlet. A match is logged. A mismatch stops the run, since the key and the seeds are the same and the later
  keys (`matchW`, `wFR`) are off.
- **Rationale:** 051's identity check showed v5 and the reference unchanged since 047. H = 4 is a different code path (longer leaf
  loop), so it is checked as well.
- **matchW has no such control:** 049 ran it without `horizon=1`, so its sides are a different candidate. The control for matchW
  is the base hash check (R2), plus its speed, which must be about 3.5 to 4 times slower than v5 (a sign the term is on).

## R4: the verdict (FR-006, clarify Q1)

- **Decision:** a pure function `verdict(rows)` over 050's `change()` rows for one comparison.
  - A team fails when `levels < LIMIT` (−0.5). The ref team instead fails when `levels_ci95[1] < LIMIT`.
  - The stall gap must narrow (`gap(cand) < gap(base)`).
  - The candidate passes only if the verdicts against v5 and against the reference both pass.
- **Rationale:** 050's `setting_verdict` judges every team on its point estimate. Q1 changes that for ref only, so 052 has its own
  verdict and leaves 050's untouched (050's and 051's recorded verdicts stay as they were).
- **Alternatives:** editing `levels.py` (rejected: it would change how 050's history block reads).

## R5: "best" among passing candidates (FR-006)

- **Decision:** the passing candidate with the largest stall change in levels against v5. Ties within 0.05 of a level go to the
  faster candidate (H = 4 before matchW, then the lower weight).
- **Rationale:** the stall gap is the stated aim of the retune. Speed breaks ties because matchW costs about 4 times the time.

## R6: run order and time

- **Decision:**
  1. H = 4 first (about 35 minutes).
  2. Then matchW 0.25, 0.1 and 0.5 (about 80 minutes each).
  3. One invocation per candidate (`panel --cand h4`, `--cand mw0.25`, and so on).
  4. Then `summary`.
- **Rationale:** each invocation writes its report, so a stopped session loses at most one candidate. 0.25 goes first among the
  weights because it was the middle of 049's range.
- **Measured speeds from earlier work:** H = 4 about 8.6 per second on stall (047), matchW about 3.0 to 3.6 (049), v5 about 11
  to 13.
