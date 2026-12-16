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
