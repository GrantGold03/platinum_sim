# Contract: 053 reports

## Diagnosis report (`runs/053-evidence/diag.md` + `.json`, copied to `evidence/`)

1. Identity: replay clears vs cached sides for v5 and H = 4 (`2000/2000 equal` or the first mismatch; a mismatch stops the report).
2. Discordant gauntlets: counts `v5only`, `h4only`, by the trainer where the losing player lost.
3. First divergences in `v5only` gauntlets: table by trainer × (our active, foe active) × (v5 kind → H = 4 kind), counts and
   share; the same for `h4only` for contrast.
4. Kind totals per player in the battles that were lost, and failed moves by id.
5. Breakdowns: at least three positions of the leading kind, each option's score under H = 1 and H = 4 and the leaf parts that
   differ.
6. Proposed fix: one paragraph, what it changes and why the breakdowns point to it (for the owner's approval, FR-012).

## Panel report (Phase B)

052's `panel-<cand>.md/json` format, with an added H = 4 column per team, check's change next to the gap, and a line comparing
heal's change with H = 4's −0.552 and stall's with +2.75. Verdict by 052's `verdict()` (ref team on a supported loss).
