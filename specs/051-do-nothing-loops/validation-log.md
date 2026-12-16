# Validation log: 051, the Full Restore weight against do-nothing loops

Times are US Eastern, read from `date`.

## Diagnosis (2026-12-16, 9:58 to 11:45 AM EST; read-only, no `sim/` change)

Scripts and outputs: `evidence/diagnosis/`; details in `research.md` R0 to R2.

- **R0, the counts** (10:09 to 10:12 AM EST, 12 parallel chunks): v5 replayed on R0's first 1,000 seeds of stall and heal.
  - **Control:** clears equal 047's cached `expectimax2-v4?kPly2=2&hitClear=1&horizon=1` sides on 1,000 of 1,000 per team.
  - 315 of 7,775 executed status moves failed on stall, 199 of 8,365 on heal; the failing move always had the top or tied-top
    score (`analyze.txt`).
  - Stall gauntlets with a failed move cleared 0.726 (190), without 0.785 (810): an upper bound of about 1.1 points.
- **R1, the breakdowns:** the three loop positions all turn on the trainer's Full Restore (research R1). In the Gardevoir position
  the three attacks tie (2.858) because each leaves Alakazam under 36 HP and Lucian then Full Restores; Wish scores 2.942.
- **R2, the weight:** the Gardevoir choice flips to an attack at `wFR` 0.25, Blissey's to Toxic at 0.75; Roserade's Toxic Spikes
  wait (playing around Full Restore range on Bertha's last Pokemon) is unchanged up to 1.0 (`wfr_flip.txt`).

## Clarify and analyze (2026-12-16)

- Q1 (stall budget and tie-break) was answered before the research; Q3, after R1, replaced it with tuning `wFR` (owner).
- Q2: judged against v5 and against the reference; passes only if both pass.
- Owner, mid-plan: playing around Full Restore range is good play. The weight keeps the Full Restore prediction, so that play is
  still seen; the Roserade position is the check (spec Edge Cases).
- Analyze (11:50 AM EST, a cross-read of spec, plan and tasks): three fixes applied (FR-003's wording on old caches, SC-003's
  identity by full reruns, US2 scenario 4's Full Restore count after the leaf's assumed heal). No constitution conflict, every FR
  has a task, no open placeholder.

## US1: the count (2026-12-16, 11:57 AM to 12:00 PM EST)

- T002 red (no module), then T003: `tests/unit/test_noprog_count.py` 8 passed. One first-run failure was the test's own switch
  order (turn 1 picked WEAVILE), fixed in the test.
- T004 `fr051.py count-check` (v5, heal, first 200 seeds; 22 s): 1.08 stretches and 4.89 no-progress turns per gauntlet, 57
  failed moves; Lucian GARDEVOIR vs ALAKAZAM is 4th of the top matchups (18 stretches, 99 turns): positive control met. The top
  two are Milotic against Cynthia's Garchomp and Lucian's Espeon (170 and 158 turns).

## US2: the key (2026-12-16, 12:00 to 12:04 PM EST)

- T005 `sim/test/wfr_key.test.mjs` (6 tests; fixture `sim/test/wfr_positions.json`, R0's heal and stall worker teams): before the
  key, the two key tests failed (red) and the four position tests passed (they set the option directly).
- T006 `wFR` in `CANDIDATE_KEYS` (matchW's parser shape): 6 of 6 pass. Positions: Gardevoir Wish at 0.1, an attack at 0.25 to 1;
  Blissey Stealth Rock to 0.5, Toxic at 0.75 and 1; Roserade Toxic Spikes at every weight; the leaf linear in `wFR` with a
  whole-number slope. Identity: the v5 candidate with `wFR=0.1` equals `expectimax2-v5` on two full heal gauntlets; `wFR=1` differs.
- T008 Node suite alone (12:01 to 12:03 PM EST): 595 tests, 595 pass, 0 fail (589 before, plus 6).

## US3: the grid (2026-12-16, 12:04 to 1:02 PM EST; `runs/051-evidence/grid.md`)

- **Identity:** v5 (`expectimax2-v4?kPly2=2&hitClear=1&horizon=1`) and the reference rerun under the new code equal 047's cached
  sides gauntlet for gauntlet on stall (1,543 and 1,467), heal (1,639 and 1,618) and b2thr (1,555 and 1,601).
- **Levels against v5 / against the reference (95% interval):**

| wFR | stall | heal | b2thr |
|---|---|---|---|
| 0.25 | +0.650 [+0.097, +1.203] / +1.600 | -0.191 [-0.350, -0.031] / -0.120 | -0.117 [-0.169, -0.065] / -0.171 |
| 0.5 | -1.675 / -0.725 | -1.666 / -1.595 | -0.554 / -0.608 |
| 0.75 | -5.250 / -4.300 | -3.873 / -3.803 | -0.986 / -1.040 |
| 1.0 | -13.912 / -12.962 | -4.137 / -4.067 | -1.354 / -1.409 |

  Clear rates at 0.25: stall 0.7975 (v5 0.7715), heal 0.7910 (0.8195), b2thr 0.7280 (0.7775). From 0.5 up every team collapses
  (at 1.0: 0.215, 0.201, 0.204).
- **Choice (FR-009):** wFR 0.25 (the only weight whose every interval end is above -0.5 both ways; stall +0.650).
- **No-progress counts (stretches / turns per gauntlet; failed moves), v5 then 0.25:** stall 0.881 / 4.50 (670) then 0.854 / 4.62
  (945); heal 1.045 / 4.64 (454) then 1.581 / 7.22 (1,082); b2thr 0.958 / 8.63 (6) then 0.513 / 2.97 (9). The weight does **not**
  reduce no-progress turns on stall or heal (SC-004 not met there); it does on b2thr. Higher weights multiply them (stall at 1.0:
  57.6 turns per gauntlet, 22,847 failed moves).
- **Why higher weights collapse (a reading, not yet checked by a breakdown):** the leaf counts *usable* Full Restores by the
  trainer AI's slot rule (`frUsable`: item slot i is usable only while alive ≤ count − i + 1), so a KO can raise the usable count
  and, at a high weight, look bad; and every Full Restore the trainer keeps costs w each, which a stall that baits more heals
  could seem to reduce. Checked next if the panel result needs it.

## US3: the panel (2026-12-16, 1:02 to 1:39 PM EST; `evidence/panel.md`)

- **Identity:** v5 and the reference rerun under the new code equal 047's cached sides gauntlet for gauntlet on all eight teams
  (SC-003).
- **wFR 0.25, levels against v5 / against the reference:** b2thr -0.117 / -0.171; b2 -0.104 / -0.094; check +0.005 / +0.080;
  stall +0.650 / +1.600; heal -0.191 / -0.120; rain -0.075 / -0.123; ref -0.824 [-1.515, -0.133] / +0.059; bench -0.069 / -0.126.
- **Verdict (clarify Q2): FAIL.** Against the reference it passes (worst b2thr -0.171; stall gap 0.2015 to 0.145). Against v5 the
  reference team loses 0.824 of a level: 0.9830 against 0.9900, 14 more losses in 2,000, on ref's 0.85-point step (050 flagged its
  conversion as unstable; the rule counts it). The stall gap narrows against v5 too (0.1705 to 0.145).
- **What else it says:** besides stall, five of the seven other teams lose a little against v5 (heal's loss is supported:
  -0.191 [-0.350, -0.031]; b2thr, b2 and rain too). No-progress turns per gauntlet: stall 4.50 to 4.62, heal 4.64 to 7.22,
  b2thr 8.63 to 2.97, others about equal. So the weight did not remove the loops it was aimed at; stall's gain comes from
  elsewhere (not traced).
- **Speed:** within ±8% of v5 per team (the key changes a constant).
- **Outcome:** recorded as failed; the `wFR` key stays, no version's value changes (FR-012), as with 048 and 049.

## Gates (2026-12-16)

- Node inside `sim/` (`npm test`, 1:40 to 1:42 PM EST): 595 tests, 595 pass, 0 fail, exit 0.
- Full pytest (`uv run pytest -q`, 1:42 to 3:31 PM EST): 819 passed, 4 xfailed, 1 warning in 6,526.77 s (1:48:46), exit 0
  (811 at 050 plus the 8 count tests).
