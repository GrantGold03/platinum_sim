# START HERE (updated 2026-12-18 3:41 PM EST; nightly save; 053 merged; nothing running)

**State.** `main` checked out, in sync with origin; 053 merged. Gates: Node 599 pass; pytest 836 passed, 4 xfailed (1 h 52 min).
- **Resume checks:** `git status -sb` shows `main...origin/main`; `pgrep -a -x node; pgrep -a pytest` is empty.
- **Next: the owner's decision on 053** (register `expectimax2-v4?kPly2=2&hitClear=1&horizon=4&hzCap=0` as a
  named player or a v5 revision, or work on check's loss first), or R3's remaining parts.

**Done 2026-12-18 (053, fix H = 4's heal loss):**
- **Owner decisions:** fix H = 4's heal loss; grid pick = most stall among heal above −0.5; stop after the diagnosis; the
  race-capped horizon approved with a grid (after a plain-language explanation of the diagnosis).
- **Diagnosis:** H = 4 loses at Cynthia; its four-turn horizon credits residuals (Leech Seed, Toxic, healing) for turns in which
  nobody attacks. `specs/053-h4-heal-fix/evidence/diag.md`.
- **Fix:** key `hzCap=k` (horizon ≤ floor(turns to the first KO) + k, at least 1). Identity: 24 sides rerun equal under the new
  hash `sha256:713d3b92...`.
- **Grid:** k = 0 picked (stall +1.34, heal −0.22); k = 1 dips (047's H = 2 effect); k = 2 heal −0.60.
- **Panel (k = 0): PASS** against v5 and the reference. Heal −0.224, stall +1.34, gap 0.1705 → 0.0775; check −0.422 (supported,
  near the limit, two fifths of the gap's narrowing), bench −0.161; speed about 0.6 of v5's.
- **Scratchpad copy:** `runs/053-evidence/scratchpad-2026-12-18/` (gitignored; run outputs, gate logs, background job
  outputs, the diagnosis scratch scripts; `SHA256SUMS` verified against the originals).
- **Where things live:** `specs/053-h4-heal-fix/validation-log.md`, `evidence/`; runner `scripts/fix053.py`, diagnosis
  `scripts/diag053.{mjs,py}`; sides in `runs/053-evidence/sides/` (the new hash; 051's and 052's sides are now stale by hash).

**Working rules (unchanged):** as in the previous START HERE below.

**Traps learned:**
- The first differing decision in a gauntlet is a poor diagnostic: players part ways early and later battles differ by chance;
  read the battle where the losses are.
- Horizon lengths are not monotone: a two-step horizon loses on stall and heal (047's H = 2, 053's k = 1).
- After any `sim/` change, base sides must be rerun under the new hash (about 67 minutes for 24 sides).

## Previous START HERE (updated 2026-12-17 5:31 PM EST; nightly save; 052 merged; nothing running)

**State.** `main` is checked out, in sync with origin; 052 merged (ed1bb59). Nothing is running.
- **Resume checks:** `git status -sb` shows `main...origin/main`; `pgrep -a -x node; pgrep -a pytest` is empty.
- **Next: the owner's decision on 052's result** (asked 2026-12-17; answered 2026-12-18: fix H = 4's heal loss, feature 053):
  - adopt matchW 0.1 (passes, but no supported stall gain, about 3.8 times slower, re-breaks b2thr's switch loop);
  - go after H = 4's heal loss (H = 4: stall +2.75 levels against v5, fails on heal by 0.052 of a level);
  - or move on to R3's remaining parts (own flinch odds, second-ply switches).
  Also flagged: the gap rule can be met by making check worse (matchW 0.5 "narrows" the gap to 0.0135 while check loses 1.70 levels).

**Done 2026-12-17 (052, revisit H = 4 and matchW ≤ 0.5 on the full panel, no code change):**
- **Owner decisions:** clarify Q1, the ref team fails only on a supported loss (interval upper end below −0.5 of a level);
  Q2, matchW weights 0.1, 0.25 and 0.5.
- **Controls:** the bases were reused from 051 (same code hash); H = 4 equals 047's sides on stall, heal and rain.
- **Verdicts** (against v5 / against the reference):
  - H = 4 FAIL (heal −0.552 / passes);
  - matchW 0.1 PASS (worst ref −0.471, b2thr −0.205);
  - matchW 0.25 PASS (worst check −0.385 / −0.310);
  - matchW 0.5 FAIL (check −1.70, heal −0.65).
  Best by FR-006: matchW 0.1. Nothing registered.
- **Gates:** Node 595; pytest 828 passed, 4 xfailed in 1 h 55 min.
- **Where things live:** `specs/052-revisit-h4-matchw/validation-log.md`, `evidence/` (panels, summary, run outputs, gate logs);
  runner `scripts/rev052.py`; sides in `runs/052-evidence/sides/`.
  Scratchpad copies: `runs/052-evidence/scratchpad-2026-12-17/` (run outputs, gate logs, background job outputs;
  `SHA256SUMS` verified against the originals).

**Working rules (unchanged):**
- **Spec Kit:** for every change; clarify and analyze are never skipped; apply analyze fixes without asking.
- **Running:** measurements and suites run alone (`pgrep` empty first). No edits to `sim/` or tracked docs during a run. Never pipe
  a gating command. Wait on background jobs through run_in_background.
- **Times:** read them from `date`, in Eastern.
- **Staging:** stage only the files meant; never the owner's untracked `.specify/assessments/`, `.specify/extensions*`,
  `.claude/skills/speckit-assess-*`, `held_items.md`, or the deleted `.claude/scheduled_tasks.lock`.
- **Commits and merges:** push every code commit. Merge to `main` after both gates. Feature branches in the main checkout.

**Traps learned:**
- The leaf's Full Restore count follows the trainer AI's slot rule (`frUsable`), so a KO can raise it; high `wFR` collapses play.
- Teams near 100% clear (ref) have tiny steps; one comparison there can fail the rule on 14 clears in 2,000. Since 052 the ref
  team fails only on a supported loss (clarify Q1); 050's `setting_verdict` is unchanged.
- The stall gap can narrow because check gets worse (052, matchW 0.5); read check's change next to the gap.
- Any `sim/` change changes the code hash: R0 side caches miss and rerun (about 3 min per side); compare to 047's caches.
- A team may be illegal one level lower; candidate names seed from `expectimax2-v4`.

## Previous START HERE (2026-12-16 4:40 PM EST)

**State.** `main` is checked out, in sync with origin; 051 merged (the merge commit follows this edit). Nothing is running.
- **Resume checks:** `git status -sb` shows `main...origin/main`; `pgrep -a -x node; pgrep -a pytest` is empty.
- **Next (owner, 2026-12-16): revisit 047's H = 4 and 049's matchW ≤ 0.5 on the full 8-team panel**, judged by the rule in levels
  against v5 and against the reference (051's clarify Q2: both must pass). A new Spec Kit feature (052). `fr051.py` is the model
  for the runner (R0's `run_side` with `SIDES` redirected, the identity check against 047's caches, 050's `change()`, the
  `noprog` count); H = 4 is `expectimax2-v4?kPly2=2&hitClear=1&horizon=4`, matchW is `...&horizon=1&matchW=<w>` (about 4 times
  slower).

**Done 2026-12-16 (051, R3 do-nothing moves): failed, recorded.**
- **Diagnosis:** v5 picks a failing move for 4% of stall's and 2.4% of heal's status moves, always as its top choice. Score
  breakdowns: the loops turn on the **trainer's Full Restores** (hitting into Full Restore range, or a status, gets healed; the
  spent Full Restore counts `wFR` 0.1). Roserade's wait on Bertha's Hippowdon is good play (it KOs from outside the range).
- **Owner decisions:** Q2 judge against v5 AND the reference; Q3 (after the research) tune `wFR` instead of a stall budget or a
  tie-break; playing around Full Restore range is good play.
- **Result:** `wFR` 0.25 chosen by the grid (0.5 to 1.0 collapse every team). Panel: stall +0.65 of a level, but the reference
  team -0.82 against v5 (14 clears in 2,000 on its 0.85-point step); passes against the reference. No-progress turns not reduced
  on stall or heal. The `wFR` key stays; no version changed.
- **New standard output:** every side's counts carry `noprog` (stretches of 3+ turns with nothing lost on the trainer's side) and
  `-immune` with failed moves (`specs/051-do-nothing-loops/scripts/noprog.py`, `fr051.py`).
- **Gates:** Node 595; pytest 819 passed, 4 xfailed in 1 h 49 min.

**Where things live:** `specs/051-do-nothing-loops/validation-log.md`, `evidence/` (grid, panel, diagnosis); caches
`runs/051-evidence/sides/` (code hash of 051; v5 and the reference for all 8 teams, with `noprog`).
Scratchpad copies: `runs/051-evidence/scratchpad-2026-12-16/` (diagnosis scripts, seed files, gate logs, job outputs;
`SHA256SUMS` verified against the originals).

## Previous START HERE (2026-12-15 1:48 PM EST, then 2026-12-14 5:52 PM EST)

**State.** Branch `050-v5-register` is checked out, in sync with origin. `main` is 70e74de (049 merged). Nothing is running.
- 050's spec, clarify, plan, tasks and analyze are committed. **The owner asked to stop before implement.**
- **Resume checks:**
  - `git status -sb` shows `050-v5-register...origin/050-v5-register`;
  - `git log --oneline -1` shows this save;
  - `pgrep -a -x node; pgrep -a pytest` is empty.
- **Resume with `/speckit-implement`** on 050: `specs/050-v5-register/tasks.md` T001 onward.

**Decisions 2026-12-14 (owner):**
- **R3 chosen** (option b), then scoped: the knockout replacement first (049), then the original three parts.
- **049 clarify:** the matchup term at every leaf; the player's replacement is its best counter; b2thr picks w.
- **The v5 acceptance rule is restated in levels:** no R0 panel team loses more than **0.5 of a level** against the reference
  `expectimax2-v4?kPly2=2`, and the stall gap narrows. The reason: the goal is moves, item and ability, and a level or two is
  negligible. This replaces the 2026-12-09 "no supported loss" rule; 050 T011 records it in the retune doc §6.
- **Progression:** 050 (calibrate the levels, judge v5 = reference + 046 + H = 1, register `expectimax2-v5`), then R3's
  do-nothing-moves fix.
- **050 clarify Q1:** `expectimax2-v5` is a named player only; v4 stays the default until R5.

**Done 2026-12-14:**
- **049 (R3a, `matchW`) merged as a failed record.**
  - The diagnosis: two thirds of H = 1's b2thr loss is one position. Lucian's Mr. Mime falls to Weavile and Gallade comes in, which
    the leaf never saw.
  - The term fixed that position, but every w lost 6.6 to 8.5 points on b2thr, because it broke a winning Rotom/Weavile pivot loop
    on Alakazam. Stall and rain gained at w ≤ 0.5. About 4 times slower.
  - Gates: Node 586; pytest 811 passed, 4 xfailed in 1 h 49 min.
- **The b2thr step:** b2thr itself drops about 45 points for one level more (R0: 0.80 to 0.35, v4, 500 runs). The B2 winner's
  step is 14 to 17 points. H = 1's b2thr loss (-2.3) is about 0.05 to 0.15 of a level.

**050's design in one paragraph** (`specs/050-v5-register/`):
- `scripts/levels.py calibrate` lowers each panel team by one level (legality checked; an illegal team goes one level up), and the
  reference plays it on the team's own R0 seeds. The sides go to `runs/050-evidence/m1-sides/`, a separate folder, because the
  file names repeat the team names.
- The base rates come from `runs/047-evidence/sides/` (the reference).
- `judge` converts 047's panel (the v5 verdict) and 046 to 049's results to levels.
- If v5 passes, `V5_OPTS = V4_OPTS + kPly2 2 + hitClear + horizon 1 + seedName 'expectimax2-v4'`. The `seedName` makes the name
  play exactly as the measured candidate.
- `identity` checks v5 against the candidate and v4 against `main`.

**Where things live:**
- 049: `specs/049-ko-replacement/validation-log.md` and `evidence/` (the grid report, trace scripts and outputs).
- Caches: `runs/049-evidence/sides/`.
- Today's scratchpad copy: `runs/050-evidence/scratchpad-2026-12-14/` (36 files, `SHA256SUMS` verified), including the diagnosis
  scripts, the hybrid results and the 049 gate logs.

**Working rules (unchanged):**
- **Spec Kit:** for every change; clarify and analyze are never skipped; apply analyze fixes without asking.
- **Running:** measurements and suites run alone (`pgrep` empty first). No edits to `sim/` or tracked docs during a run. Never pipe
  a gating command. Wait on background jobs through run_in_background.
- **Times:** read them from `date`, in Eastern.
- **Staging:** stage only the files meant; never the owner's untracked `.specify/assessments/`, `.specify/extensions*`,
  `.claude/skills/speckit-assess-*`, `held_items.md`, or the deleted `.claude/scheduled_tasks.lock`.
- **Commits and merges:** push every code commit. Merge to `main` after both gates (Node inside `sim/`, then the full pytest of
  about 2 h). Feature branches in the main checkout.

**Traps learned 2026-12-14:**
- A static matchup term in the leaf breaks switch pivots that exploit immunities: the trainer AI aims at the Pokemon on the field.
- Damage outcomes are capped at the target's HP, so the damage race of ordinary moves stays in [-1, 1].
- `matchW` is about 4 times slower.
- Candidates seed the trainer-AI samples from `expectimax2-v4` (seedName). A new name without that seedName plays different (equal
  in distribution) games.
- The 049 evidence script `trace_cf.mjs` reads `b2thr_seeds.json` from the scratchpad. A copy is in the scratchpad save, or
  regenerate it with `derive_seed('v5-r0|b2thr', i, 0)`.

## Previous START HERE (2026-12-10 11:49 PM EST)

**State.** `main` is in sync with origin, clean apart from the owner's own untracked files. Nothing is running and there is no
stash. The last merge is 048 (a2bb23a). Gates at 048: Node 572 pass; full pytest 811 passed, 4 xfailed in 1 h 48 min.
**Resume checks:**
- `git status -sb` shows `main...origin/main`;
- `git log --oneline -3` has this save on top of a2bb23a;
- `pgrep -a -x node; pgrep -a pytest` is empty.

**Done 2026-12-10 (the v5 retune).** All three knobs are off in v4, so v4 and every fixture are unchanged.
- **046 (R1, `hitClear`):** the move-hit record is cleared after every action, as the game does. Adopted for v5 on correctness. Rain
  -2.4 points against the reference (p 0.009), recorded as a limitation.
- **047 (R2, `horizon`):** the leaf rolls H end-of-turn steps forward. The pre-set rule chose H = 1. On the panel against the
  reference: stall +3.8, ref +0.75, rain -1.5 (no longer supported), **b2thr -2.3 (p 0.03): v5 fails the rule.** The heal loss at
  longer H comes from the one-sided horizon (residuals, no attacks), not from failing moves. The first explanation was wrong and is
  corrected in the docs.
- **048 (R2b, `horizonAttack`):** both actives' best expected damage in each horizon step. **Failed:** every H lost on heal, rain and
  b2thr (b2thr -15 to -17 points), and it ran 3 to 4 times slower.
  - Diagnosis: the free exchange flattens the choice between moves (a low foe counts as knocked out whatever the player does).
  - The speed call was checked: no side effects (identical battles with the damage zeroed).
  - FR-008 keeps it off and raises method C.

**Next: the owner decides. Do not start any of these without the answer** (asked 2026-12-10, not yet answered):
- **(a) Method C:** fitted leaf weights; a value net on platsim's own gauntlet data is the open idea (FUTURE-FEATURES, metamon note).
- **(b) Resume R3**, the search shape: do-nothing moves, own flinch odds, second-ply switches. It could target the b2thr loss.
- **(c) Register v5 without a horizon:** the reference + 046, with the rain loss recorded (the owner's 046 clarify answer allowed a
  recorded loss).
After the retune comes retuning how moves and sets are chosen.

**Where things live:**
- 046, 047 and 048: `specs/04{6,7,8}-*/validation-log.md`, with evidence (reports, trace scripts) in each spec's `evidence/`.
- Measurement scripts: `specs/04{6,7,8}-*/scripts/acceptance.py`.
- Side caches (gitignored, keyed by code hash): `runs/046-evidence/`, `runs/047-evidence/`, `runs/048-evidence/`.
- Today's scratchpad copy: `runs/048-evidence/scratchpad-2026-12-10/` (19 files, `SHA256SUMS` verified). It holds the trace
  scripts (`diag_wish.mjs`, `diag2.mjs`, `diag1.mjs`), the request files for heal and b2thr, the gate logs, and `x2_backup.mjs` (the
  pre-diagnosis model file, identical to 048's commit).

**Traps learned 2026-12-10:**
- Failed-move counts on stall are mostly forced: the stall Blissey has no attack, so once Toxic and Stealth Rock are up every move
  fails. Use the move mix, not failure counts, to judge stall play.
- A leaf term that grants each side a free best-damage hit flattens move choice. Any method C design must keep the moves told apart.
- A `speedInfo` call per leaf builds a shadow battle per position: about 3.5 times slower.
- `.specify/feature.json` points at the last feature (048); `/speckit-specify` rewrites it.

**Decisions in force (owner, 2026-12-09; detail in docs/v4-retune-research.md §6):**
- **Name:** `expectimax2-v5`.
- **Reference:** `expectimax2-v4?kPly2=2`.
- **Acceptance rule:** no supported loss on any R0 panel team, and the player-made gap between kinds of set (the stall gap, the
  weather team's loss) closed or narrowed.
- **Leaf method:** A, with C open.
- **Scope:** as in the list above.
- **Constitution 1.5.1:** the goal is each member's four moves, held item and ability; the level is the score that compares sets.
  Judge player changes by how they rank sets.

**R0 in one paragraph** (§7). Eight-team panel, 2,000 paired gauntlets per side, 4:22 to 6:54 PM EST.
- **Budget:** v4's whole budget deficit is the single second-ply AI sample. `kPly2=2` recovers it on all eight teams (threshold
  team +2.95, rain +2.8 points, p 0.003 and 0.002; never below v4) for 5 to 16% of speed. `kRoot 8` and `floor 0` change nothing.
- **Stall and heal:** not budget. v4, heavy and `kPly2=2` are level there. The failed-move counts are R2's diagnostic: v4 on the
  stall team used Soft-Boiled at full HP 309 times and Wish while one was pending 137 times, per 2,000.
- **v2 vs v4:** v2 (without 040 to 042) collapses on the stall (0.53) and heal (0.67) teams.

**Where things live:**
- Scripts and committed evidence: `research/v5-retune/` (`build_panel.py`, `r0_baseline.py` with modes calibrate, self, run and
  report; `decomposition.py`; `ply2.py`; `evidence/` with the panel's team files).
- Per-side caches: `runs/v5-r0/sides/`, gitignored and keyed by sim_code_hash sha256:7466511727d3.... They are reused only while
  `sim/` is unchanged.
- Session scratchpad copy: `runs/v5-r0/scratchpad-2026-12-09/`, verified with `SHA256SUMS`.

**Working rules (unchanged):**
- **Running:** measurements and suites run alone (`pgrep -a -x node; pgrep -a pytest` empty first). Never pipe a gating command
  into head or tail. Wait on background jobs through run_in_background, never by polling.
- **Editing and commits:** no edits to `sim/`, `src/` or tracked docs during a run (draft in the scratchpad). Stage only the files
  meant; never the owner's untracked `.specify/assessments/`, `.specify/extensions*`, `.claude/skills/speckit-assess-*`,
  `held_items.md`, or the deleted `.claude/scheduled_tasks.lock`.
- **Branches and gates:** each feature gets its own branch in the main checkout. Push every code commit. Merge to `main` without
  asking once the merge rule passes and both gates pass (Node inside `sim/`, then the full pytest of about 2 h).
- **Times:** read them from `date`, in Eastern.

**Traps:**
- The threshold team is steep: B2 at -1 level clears 0.77, at -2 levels 0.35.
- The R0 rain team was built by the role check's `weather_team`, not by an optimizer run.
- Each 043 to 045 offer switch turns off only its own phase.
- `is_attack` is False for Dream Eater.
- A change to the leaf changes v4's play, so replay fixtures and digests must stay on v4 and v5 must be a new name.

## Earlier (2026-12-09 3:10 PM EST; 045 merged)
- **045 done and merged 2026-12-09** (code cca7502). Spec, clarify (4 owner answers: every member one set, including those adopted
  earlier; the added move exempt from the role bound but at least two attacks; members by score, Big Root to the first adopted user,
  else 043's item; Dream Eater only beside the member's own sleep move), plan, tasks (17), analyze (8 fixed). Acceptance: SC-003
  identical on both teams; FR-012 pass (B2 identical, no learner); check team: Roserade Leech Seed, Blissey Sing + Dream Eater,
  Gardevoir Wish tested, none adopted, +21.8 s; Milotic skipped (two attacks rule). Gates: `git diff main -- sim/` empty; Node 535
  pass; full pytest 811 passed, 4 xfailed in 1 h 59 min, exit 0. Details: `specs/045-drain-heal-offers/validation-log.md`; evidence
  `runs/045-evidence/` (copies in the spec's `evidence/`). The `main` sides were 044a's branch runs (same code hashes).
- **Next, the owner's order**: the **v4 retune** (notes in FUTURE-FEATURES, "For the v4 retune", now including 045's nothing-adopted
  result); after it, the owner's new item (2026-12-09): **retune how moves and sets are chosen**.
- **Trap learned (045)**: each offer switch turns off only its own phase; reproducing an older feature's candidates needs every
  later switch off too (044a's switch-off test now passes `heal_offers=False`). `is_attack` is False for Dream Eater.
- The working rules, hand checks, stale docstrings and 044a traps of the block below still hold.

## Earlier (2026-12-08 11:20 PM EST; 044a merged)
- **RESUME (end of session 2026-12-08).** Read this block first; the older blocks below are history.
  - **Checkout**: `main` in the main checkout, in sync with origin (044a merged, plus this save on top). Clean apart from the
    owner's untracked files (`.specify/assessments/`, `.specify/extensions*`, `.claude/skills/speckit-assess-*`, `held_items.md`, the
    deleted `.claude/scheduled_tasks.lock`): never stage them. Nothing is running; no stash. Branch `044-field-effect-offers` merged
    and pushed. The machine is being rebooted: the session scratchpad is gone; its files are in
    `runs/044-evidence/scratchpad-session-48fe4b2c/` (22 files, `MANIFEST.sha256` verified).
  - **Done this session (2026-12-08, new builder session)**: (1) takeover study, nothing changed in code; (2) doc commits 93e0394,
    d135027: stale README items, `docs/ARCHITECTURE.md`, the owner's 044 decisions; (3) **044a** through Spec Kit: spec, clarify (5
    answers: two-phase role check; a weather re-ranks the whole team; two setters per weather, the second on top of the first; one
    screen setter, 0/1/2 screens, exempt from role bounds; one weather per team), plan, tasks (23), analyze (9 findings fixed),
    implement. Code 288061e; gates 3158bb0; merged.
  - **044a result**: B2 quick identical to main (52/51/50/50/50/53, 51.69), seven field sets tested, none adopted (+~45 s); 043's
    check team identical (58.06), six tested, none adopted (+~70 s); `--no-field-offers` identical to main on both (SC-003). Gates:
    `git diff main -- sim/` empty; Node 535 pass; full pytest 794 passed, 4 xfailed in 1 h 55 min, exit 0. Details:
    `specs/044-field-effect-offers/validation-log.md`; evidence `runs/044-evidence/` (copies in the spec's `evidence/`).
  - **Owner decisions this session**: 044 split in two (044a field effects with items; 044b drains/heals with Big Root and Dream
    Eater); weather sets re-rank attacks (for the whole team); the runner-up question waits for the v4 retune; v4 is the default
    after the retune, v1/v2 kept only for posterity.
  - **Next, the owner's order**: **044b** (Leech Seed, Ingrain, Aqua Ring, Wish with Big Root; Dream Eater beside a sleep move),
    then the **v4 retune**. Start from `main` with `/speckit-specify` (it creates the branch and spec number; ask the owner whether
    044b keeps a `044-` name or takes the next number). Clarify and analyze always run; apply analyze fixes without asking; stop for
    the owner's answers.
  - **Retune notes** (FUTURE-FEATURES, "For the v4 retune"): 044a's nothing-adopted result and the setter-tie in its scoring; the
    stall gap (043); heals past the horizon (041); the unweighted hazard value and do-nothing moves (042).
  - **Stale docstrings still open** (fix in the feature that next touches each file; any edit changes the code hashes):
    `optimizer/levels.py` (names v2, "4 x confirm_min"), `optimizer/api.py` (`out_dir`), `legality/validator.py` ("both OFF"),
    `sim/policy/expectimax2.mjs` (Quick Claw "not triggered"; default named as v2), `sim/gauntlet.mjs`, `sim/policy/greedy.mjs`,
    `sim/test/replay.test.mjs`, `sim/test/determinism.test.mjs`. (`optimizer/run.py`'s were fixed in 044a.)
  - **Working rules**: measurements and suites alone (`pgrep -a -x node; pgrep -a pytest` empty first); no edits to `sim/`, `src/`
    or tracked docs during a run (draft in the scratchpad); times from `date`, in Eastern; never pipe a gating command into
    `tail`/`head`; stage only the files meant; push every code commit; merge to `main` without asking once the feature's merge rule
    and both gates pass (Node suite inside `sim/`; full pytest, about 1 h 55 min); wait on jobs with `run_in_background` on the job
    itself, never a `pgrep -f` loop; temp files only in the session scratchpad.
  - **Hand checks on resume**: `git status -sb` shows `main...origin/main` with no ahead/behind; `git log --oneline -3` shows this
    save on top of `3158bb0 docs(044a): gates recorded`; `pgrep -a -x node; pgrep -a pytest` empty; after the reboot the first
    ledger build takes about 35 s.
  - **Traps learned (044a)**: role-check entries are copied into result.json (provenance stages), so an entry must carry no wall
    time (a `seconds` key broke both determinism tests; times live in state.json `setup_check_entries_s`, one per played entry);
    test fakes of `member_candidates` must accept every new keyword (`field_offers`); `resolve_species` takes exactly six species;
    `validate()` returns a list of violations, not a report object; a weather's Solar Beam check must include sand's Rock Special
    Defence factor; every B2 Rain Dance learner uses TM18 (one copy), so two-setter rain teams are unbuildable there.

- **RESUME (end of session 2026-12-07).**
  - **Checkout**: `main` (043 merged, plus this save) in the main checkout, in sync with origin. Clean apart from the owner's
    untracked files (`.specify/assessments/`, `.specify/extensions*`, `.claude/skills/speckit-assess-*`, `held_items.md`, the
    deleted `.claude/scheduled_tasks.lock`). Nothing is running; no stash. Branches 040 to 043 merged and pushed.
  - **043 done and merged 2026-12-07** (b12a0a9 code, d5b8540 gates). Gates: Node 535 pass (`npm test` inside `sim/`, not the repo
    root); full pytest 770 passed, 4 xfailed in 1 h 44 min, exit 0. `git diff main -- sim/` was empty: the player is unchanged.
    - Roles (rule A: Attacker if max(Atk', SpA) >= max(HP, Def, SpD), Atk' doubled for Huge/Pure Power; else Bulky at 80; else
      Support; 51/23/14 over 88 species). Role sets in `candidates.py`; the role check in `run.py` (`_role_check`: at most 2 sets per
      Attacker, 3 otherwise; batches of `ability_screen` runs, up to 4, adopt p < 0.05 ahead, stop p >= 0.5 or not ahead).
      `--no-status-offers` = the optimizer before 043. Report: `member_roles`, Role column.
    - Measured: B2 winner and levels identical (FR-014); check team: Milotic Recover + Toxic adopted, then lost the existing runner-up
      comparison (reported team all attacks, average final 58.06 against 58.54); stall gap 0.7125 against 0.8855 (p 1.4e-44).
    - Details: `specs/043-role-status-offers/validation-log.md`; evidence `runs/043-evidence/` (not tracked; session scratchpad
      copied to `runs/043-evidence/scratchpad-session-550e51a5/`, 15 files, sha256 manifest verified).
  - **Next, the owner's order**: **044**, offer the remaining status moves with their items (weather moves with the rocks, screens
    with Light Clay, drains and over-time heals with Big Root, Dream Eater), then the **v4 retune**. Start 044 from `main` with
    `/speckit-specify`; clarify and analyze always run. Open question for 044 (FUTURE-FEATURES): role sets are tried only on the
    bisection winner, never on the runner-up the confirmation may switch to.
  - **Conditions carried**: no Roar or Whirlwind offer without revisiting ledger entry `mech-toxic-spikes-synchronize-after-drag`;
    TM06 (Toxic) and TM76 (Stealth Rock) one copy each; pre-evolution moves allowed with the delayed-evolution note.
  - **Retune notes** (FUTURE-FEATURES, "For the v4 retune"): the stall gap (043, `scripts/stall_gap.py`); heals past the horizon and
    the reference team's Wish lean (041); the unweighted hazard value (042); moves that do nothing preferred to attacking (042).
  - **Working rules**: measurements and suites alone (`pgrep -a -x node; pgrep -a pytest` empty first); no edits to `sim/`, `src/`
    or tracked docs during a run; times from `date`, in Eastern; never pipe a gating command into `tail`/`head`; stage only the files
    meant; push every code commit; merge to `main` without asking once the feature's merge rule and both gates pass; wait on jobs
    with `run_in_background` on the job itself, never a `pgrep -f` loop.
  - **Hand checks on resume**: `git status -sb` shows `main...origin/main` with no ahead/behind; `git log --oneline -3` shows the
    043 save on top; `pgrep -a -x node; pgrep -a pytest` empty.
  - **Traps learned (043)**: the battle log names the player's Pokemon in capitals (`p1a: BLISSEY`) and Showdown spells
    `Soft-Boiled`: a move counter that matches neither counts nothing (run a positive control); item keys in `load_items()` are
    `ITEM_*` (look up by `.key`); test fakes of `member_candidates` must accept `status_offers`; a starting team built by hand can
    be unbuildable (two members on one TM26): build it with allocation and repair.

- **Earlier resume block (end of session 2026-12-04/05).**
  - **Checkout**: `main` (80401df plus this save) is checked out in the main checkout, in sync with origin. Clean apart from the
    owner's untracked files: `.specify/assessments/`, `.specify/extensions*`, `.claude/skills/speckit-assess-*`, `held_items.md`, and
    the deleted `.claude/scheduled_tasks.lock`. Nothing is running; no stash. Feature branches 040, 041, 042 are merged and pushed.
  - **Merged this session**: 040 weather in the player (4c394d3), 041 drains and over-time heals (1eb9ca7), 042 Stealth Rock and
    Toxic Spikes (80401df). v4's knobs now: `weather`, `drainHeal`, `hazards`, all on in `V4_OPTS`
    (`sim/policy/expectimax2.mjs`; pinned in `sim/test/expectimax2.test.mjs`). Ledger sha256:5fb6fea51f6ce310 (85 entries).
  - **Session scratchpad**: copied to `runs/042-evidence/scratchpad-session-550e51a5/` (42 files, sha256 manifest verified).
  - **Next, the owner's order**: 043, the optimizer offers status moves by each species' role (owner's examples: Garchomp at most
    one setup move plus three attacks; Blissey Toxic, Softboiled, Protect, Stealth Rock). Then 044 (the remaining offers with their
    items: weather moves with the rocks, screens with Light Clay, drains and heals with Big Root, Dream Eater), then the v4 retune.
    Start 043 from `main` with `/speckit-specify`; clarify and analyze always run.
  - **Conditions carried into 043/044** (FUTURE-FEATURES):
    - no Roar or Whirlwind offer without revisiting the ledger entry `mech-toxic-spikes-synchronize-after-drag`;
    - TM76 (Stealth Rock) has one copy: one member at most;
    - a pre-evolution move may be offered; the report now prints "keep it as <Pre> until Lv N, then evolve" when the evolution is
      player-timed (`src/platsim/report/csv_report.py` `delayed_evolution_note`).
  - **Retune notes** (FUTURE-FEATURES, "For the v4 retune"): heals past the horizon (041); the reference team's Wish lean (p 0.15,
    4,000 pairs); the unweighted hazard value for League Pokemon still to come (042, owner); the player sometimes prefers a move that
    does nothing to attacking (a second Stealth Rock is one).
  - **Working rules**: measurements and suites alone (`pgrep -a -x node; pgrep -a pytest` empty first); no edits to `sim/`, `src/`
    or tracked docs during a run (stage in the scratchpad); times from `date`, in Eastern; never pipe a gating command into
    `tail`/`head`; stage only the files meant; push every code commit; merge to `main` without asking once the feature's merge rule
    and both gates (Node suite, full pytest, about 1 h 40 min) pass.
  - **Method per player feature** (040 to 042): a knob off by default; the switch-off hashes against `main` on bench, ref,
    today's B2 winner and a constructed check team; the control modes `PLATSIM_X2_CHECK=1 PLATSIM_AI_CHECK=1`; 2,000 paired
    gauntlets under Shift on fresh seeds with `--self` first; identity at scale in both orders; flip the default; acceptance on both
    codes (`specs/042-hazards-in-player/scripts/`).
  - **Traps learned this session**:
    - check the standing team files for the feature's moves before relying on identity (041: the reference team's Gardevoir knows
      Wish);
    - `paired_policies.py --self` plays only the first team; save `main`'s references with `--a X --b X` instead;
    - Showdown reorders a side's party after each switch: look the slot up again before every `switch N` in tests;
    - a `pgrep -f` wait loop matches its own command line and never ends (cost six idle hours on 2026-12-05): background the job
      itself with `run_in_background` so its end notifies;
    - RUN-STATE edits that slice by line have dropped older lines twice: rebuild from `git show HEAD:RUN-STATE.md` if a diff shows
      deletions below the START HERE block.
- **042, Stealth Rock and Toxic Spikes in the player: done and merged** (2026-12-05). Gates: Node 535 pass; full pytest 709
  passed, 4 xfailed in 1 h 37 min, exit 0.
  - Model behind the v4 knob `hazards`, on by default since e2cdebe; the replay unchanged. Ledger sha256:5fb6fea51f6ce310 (four
    accepted entries; the Synchronize one conditions 043/044: no Roar or Whirlwind offers without revisiting it).
  - Check team 0.8755 against 0.8430 (p 0.003). Standing teams identical (700 gauntlets each). Acceptance: identical; merge rule holds.
  - The report gained the delayed-evolution note (014's B2 Weavile corrected).
  - **Next: 043's spec** (the optimizer offers status moves by each species' role), from `main`, through the full Spec Kit flow.
  - Trap: a `pgrep -f` watcher matches its own command line; wait with `run_in_background` on the job itself instead.
- **041, drains and over-time heals in the player: done and merged** (2026-12-04). Gates: Node 523 pass; full pytest 708
  passed, 4 xfailed in 1 h 38 min, exit 0.
  - Model behind the v4 knob `drainHeal`, on by default since T015; replay v4 re-recorded (the reference team's Gardevoir knows
    Wish); v1 and v2 unchanged. Ledger sha256:cbcf87eed795b7fc (one accepted entry: Roar against a rooted Pokemon).
  - Check team 0.8455 against 0.6535 (p 7e-48; the old player wasted Dream Eater on awake targets). Reference team 0.9730 against
    0.9785, p 0.23, not supported. Benchmark team and today's B2 winner identical.
  - Acceptance: the B2 winner, levels and snapshot identical; the merge rule holds.
  - **Next: 042's spec** (Stealth Rock and Toxic Spikes in the player), from `main`, through the full Spec Kit flow.  The reference
    team's second set (owner's request, 2026-12-05): pooled 0.9723 against 0.9768 over 4,000 pairs, p 0.15, not supported; the
    lean (Wish against Cynthia) is noted for the retune.
  - Details: `specs/041-drains-heals-in-player/validation-log.md`.
- **040, weather in the player: done and merged** (2026-12-04, 4c394d3).
- **Owner decisions 2026-12-04** (FUTURE-FEATURES, top): Substitute dropped; hazards a feature of their own (Stealth Rock and Toxic
  Spikes, not Spikes); pre-evolution moves may be offered with a delayed-evolution note; the value of heal turns past the look-ahead
  is the v4 retune's question. Order: 041, 042 hazards, 043 role-based status-move offers, 044 the rest with items, then the retune.
- **RESUME (end of session 2026-12-02/03).**
  - **Checkout**: `main` (6aba6a6 plus this save) is checked out in the main checkout, in sync with origin. It is clean apart from the
    owner's untracked files: `.specify/assessments/`, `.specify/extensions*`, `.claude/skills/speckit-assess-*`, `held_items.md`, and
    the deleted `.claude/scheduled_tasks.lock`.
  - Nothing is running, and there is no stash.
  - **Merged this session**:
    - 037, Light Ball and Big Root;
    - 038, the exact battle-player speedups (F kept, I kept, E dropped; v4 1.13x);
    - 039, the exact trainer-AI speedups (D and H; v4 1.11x, v2 1.23x).
  - **Session scratchpad**: copied to `runs/039-evidence/session-scratchpad-2026-12-02-03/` (91 files, sha256 manifest verified).
  - **Next, the owner's order**: the status-move work, which needs scoping with the owner first. Candidates on record:
    - Light Clay and the weather rocks;
    - Dream Eater;
    - Big Root's status heals (Leech Seed, Ingrain, Aqua Ring);
    - the status moves themselves (FUTURE-FEATURES, the status-move section).

    Then the v4 retune, on the settled model.
  - **Traps learned**:
    - an adapter kept across battle changes must call `beginDecision()` (now also for 039's battler-read memo);
    - measure speedups in interleaved A/B pairs, because same-code drift between sessions reached 3.5%.
- **039 (2026-12-03), merged to `main` at 6aba6a6.** The gates: Node 482 pass (the `ctxFor` test fix), full pytest 708 passed and 4
  xfailed in 1 h 45 min.
  - **D, the constant names hoisted**: 1.058x.
  - **H, the per-decision memo of the battler reads**: 1.069x.
  - **Final** (interleaved against `main`'s code): v4 1.113x single process, v2 1.23x, pool 1.05x, Shift 1.11x.
  - The digests are identical, and CHECK on the full set found 0 mismatches in 20.2 M checks.

- **038 (2026-12-02, branch `038-exact-policy-speedups`).** Split by the owner: 038 is the battle player (F, E, I), 039 is the
  trainer AI (D, H). One clarification: an item gaining under 1% is reverted.
  - **F, the bucketed merge**: 1.076x, kept.
  - **E, the outcome memo**: 0.9999x, dropped (patch in `evidence/`).
  - **I, the compact damage-table key**: 1.030x on an interleaved A/B, kept.
  - **Final** (interleaved against `main`'s code): v4 1.133x single process, pool 1.09x, Shift 1.14x, v2 1.13x.
  - The digests are identical, and the control mode found 0 mismatches over 187k merges and 415k keys.

  **Gates**: Node 478 pass (one 017 test fixed for the nested `X.dmg`, test-only); full pytest 708 passed and 4 xfailed in
  1 h 45 min. The new `sim_code_hash` is 854622d6…; the ledger is unchanged.
  **Merged** to `main` at ddc1e5f (fast-forward, pushed, 7:20 PM).
  Next: 039, the trainer-AI speedups D and H. Details are in `specs/038-exact-policy-speedups/validation-log.md`.
- **037 (2026-12-02, branch `037-h5-light-ball-big-root`).** T001 to T016 are done. Highlights:
  - The engine equals the game on both items, so there is no ledger entry.
  - The player models Big Root (knob `bigRoot`). Its check gave 23 / 15 for the model, p 0.256.
  - Light Ball and Big Root are offered.
  - Acceptance passed: the B2 winner is identical, and equal levels gave 0 / 0.

  **Gates**: Node 472 pass; full pytest 708 passed and 4 xfailed in 1 h 47 min; fast 676 passed. The ledger version is unchanged,
  sha256:4e4ef950762e7d6d.
  **Merged** to `main` at de11973 (fast-forward, pushed, 2:17 PM) under the owner's rule.
  **The held-item series is complete** apart from the status-move items. **Order decided by the owner (2026-12-02)**:
  1. the exact speedups, starting with a fresh v4 profile (the last profile, `runs/017-evidence/scratchpad/prof4/`, was v2);
  2. the status-move work (Light Clay, the weather rocks, Dream Eater, and Big Root's status heals);
  3. the v4 retune, on the settled model.

  See FUTURE-FEATURES, above the priority list.
  **The v4 profile is done** (2026-12-02, 3:22 PM): `runs/038-evidence/prof5/REPORT5.md` (local; copy it into the 038 spec folder).
  - Speed: 1.94 gauntlets/s single process under Shift.
  - Candidates: D, F and H at 3-4% each, E about 2%, and a new I (the `damageTable` memo key) at 1-2%; about 12 to 16% together.
  - Next: specify 038.

  Details are in `specs/037-h5-light-ball-big-root/validation-log.md`.
- **RESUME (end of session 2026-12-01/02).** `main` (8a5364f plus this save) is checked out in the main checkout, in sync with
  origin; clean apart from the owner's untracked files (`.specify/assessments/`, `.specify/extensions*`,
  `.claude/skills/speckit-assess-*`, `held_items.md`, the deleted `.claude/scheduled_tasks.lock`). Nothing is running; no stash.
  Merged this session: 032 seeds-test fix, 033 Lum Berry, 034 Choice items, 035 Metronome (the H4 series complete), 036 Quick Claw /
  Zoom Lens / Black Sludge (the first H5 batch). The session scratchpad is copied to
  `runs/036-evidence/session-scratchpad-2026-12-01/` (38 files, sha256 manifest verified).
  **Next, the owner's choice**: the rest of H5 (Light Ball, Big Root, Leppa Berry; Light Clay and the weather rocks wait for the
  status-move work), the speedups, the v4 retune (own-flinch valuation, second-ply samples, second-ply switches for everyone, Struggle's
  recoil, Lum's side-effect and confusion cures, the move-hit record on sleep/paralysis/freeze turns). Start with `git checkout -b
  037-<name>` from `main`. Hand checks first: `git status -sb` shows `main...origin/main`; `pgrep -a -x node` and `pgrep -a pytest` empty.
  **Working rules from the owner (2026-11-30 to 12-02)**: Claude runs the /speckit stages itself (specify, clarify, plan, tasks,
  analyze, implement, converge); the owner answers clarify questions and decides scope; clarify and analyze always run; analyze's
  recommended fixes are applied without asking; a feature whose full pytest passes (with the Node suite and its merge rule) is merged
  and pushed without asking; a stopped feature (a supported loss, an open question) waits for the owner. Merge gate: Node + fast
  pytest, plus the full pytest when the battle worker is affected (every player change).
  **Counts now**: Node 467; fast 664 passed; full 696 passed + 4 xfailed (1 h 47 min). Ledger version sha256:4e4ef950762e7d6d (78
  entries; `mech-metronome-count` corrected by `sim/item_patches.mjs`).
  **Standing traps**: read the clock with `date`; decisions on fresh seeds; never pipe a gating command into tail; never amend or
  force-push; stage only the files meant (no `git commit -a`); never edit `src/` or `sim/` (or tracked docs) while a run or suite is
  going: stage in the scratchpad; new signature or cache-key content only when an item is held (signatures seed the AI samples); an
  option set to off must also ignore live battle state (034's leak); `compareBattlerSpeed` caches the speed pair per decision (use
  `compareBattlerSpeedDirect` to vary it); hand-written ledger entries live in `src/platsim/divergence/mechanics.py`, then
  `platsim divergences` regenerates the ledger; a new extra kind goes into `run.EXTRA_KINDS`; each new trailing item breaks the
  earlier features' whole-list pins (update their strip lists); the latest scripts are in `specs/036-h5-battle-items/scripts/`.
- **Feature 036 `036-h5-battle-items` (branch from `main` 7a214c3): Quick Claw, Zoom Lens, Black Sludge** (one feature by the
  owner's choice). Commits 7357e4e (pre-feature evidence), 5ee07cf (the player models all three; the Quick Claw reading corrected; a
  defect found and fixed: 017's speed-pair memo kept the first claw reading, so the claw branch calls the direct comparison), 1762106
  (offered). Engine equal to the game on all three. Player checks on fresh seeds: QC 63/57 p 0.65, ZL 17/25 p 0.28, BS 48/51 p 0.84.
  Acceptance (8:47 to 9:06 PM EST): winner identical, items offered (46 more teams) and none chosen, equal levels 0.9420 both, 0
  defects. Fast suite 664 passed. Gates (9:07 to 10:57 PM EST): Node 467 pass; full pytest 696 passed + 4 xfailed (1 h 47 min). **Merged to `main` 2026-12-02 12:04 AM EST on
  the owner's go (fast-forward to 019c5f9, pushed).** Remaining H5: Light Ball, Big Root, Leppa Berry; Light Clay and the weather
  rocks wait for the status-move work.
- **Feature 035 `035-h4-metronome` (branch from `main` 81a5fe5): Metronome, the last H4 group.** Commits de73329 (pre-feature
  evidence), f06be1c (the battles follow the game's count: load-time patch `sim/item_patches.mjs`, ledger entry
  `mech-metronome-count` corrected, ledger version sha256:4e4ef950762e7d6d), 0baf11a (the player models the count, knob `metronome`),
  069ee39 (Metronome offered last). Owner's decision: correct League-relevant engine differences, accept the rest. Player check on
  `035-fresh1`: **a supported gain** 0.9570 vs 0.9425 (51/22, p 0.0009), Metronome on Garchomp. Acceptance (5:11 to 5:31 PM EST):
  winner identical, Metronome offered (32 more teams) and not chosen, equal levels 0.9450 both, 0 defects. Fast suite 661 passed.
  Gates (5:32 to 7:19 PM EST): Node 459 pass; full pytest 693 passed + 4 xfailed (1 h 45 min). **Merged to `main` 2026-12-01 7:20 PM EST on the owner's
  go (given in advance: "merge once the gates pass"; fast-forward to 48d3157, pushed).** Next (owner): the next batch of items, H5
  in FUTURE-FEATURES section 0.
- **Feature 034 `034-h4-choice-items` (branch from `main` df14184): Choice items.** Commits 450510f (pre-feature evidence),
  44e2339 (lock model), 2a6f6e7 (first player check: loss pooled 17/32, stopped), a261496 (second-ply switch for a locked holder;
  the knob now also ignores a live lock: the first check's reference arm had leaked it), 82a49f7 (player check on fresh3 passes,
  21/17 p 0.63), 9dc23ad (Specs offered; Specs extra set by the coverage rule; Band/Scarf under the post-game option). Owner's
  decisions 2026-12-01: Wise Glasses rule for Specs; a Specs extra set (coverage rule); Band and Scarf under the post-game option;
  diagnose then decide; stop-and-report on a loss. Acceptance (1:40 to 2:00 PM EST): winner identical, Specs offered (12 more
  teams) and not chosen, equal levels 0.9430 both, 0 defects. Fast suite 659 passed. Gates (2:01 to 3:47 PM EST): Node 449 pass; full
  pytest 691 passed + 4 xfailed (1 h 43 min). **Merged to `main` 2026-12-01 4:12 PM EST on the owner's go
  (fast-forward to 3cc620a, pushed).** Remaining H4 group: Metronome. New rules today: Claude runs the /speckit stages itself; the owner answers questions
  and decides; clarify and analyze always run; analyze's recommendations are applied without asking.
- **RESUME (end of session 2026-11-30).** `main` (684bd33 plus this save) is checked out in the main checkout, in sync with
  origin; clean apart from the owner's untracked files (`.specify/assessments/`, `.specify/extensions*`,
  `.claude/skills/speckit-assess-*`, `held_items.md`, the deleted `.claude/scheduled_tasks.lock`). Nothing is running; no stash.
  Merged today: 032 seeds-test timestamp fix (12:40 PM EST) and 033 Lum Berry (5:08 PM EST). The session scratchpad is copied to
  `runs/033-evidence/session-scratchpad-2026-11-30/` (21 files, sha256 manifest verified).
  **Next, the owner's choice**: the remaining H4 groups (Metronome, then the Choice items last: the player must model move
  locking), the speedups before the next long run, the v4 retune (own-flinch valuation, second-ply samples, the move-hit record
  on sleep/paralysis/freeze turns, and now Lum's side-effect and confusion cures). Start a feature with `git checkout -b
  034-<name>` from `main`, then `/speckit-specify`. Hand checks before starting: `git status -sb` shows `main...origin/main`;
  `pgrep -a -x node` and `pgrep -a pytest` empty.
  **Merge gate (owner's rule, 2026-11-30, README "Merge rule")**: Node `npm test` + fast pytest (`-m "not battle_sim"`) before
  every merge; the full pytest as well when a change affects the battle worker (alters `sim_code_hash` or touches
  `src/platsim/sim/`). Current counts: Node 431, fast 655 passed, full 687 passed + 4 xfailed (1 h 46 min).
  Standing traps: read the clock with `date`, never estimate times; decisions on fresh seeds (`--master-suffix`) when seeds were
  examined; the paired script compares policies (an equal-levels script with its own master compares teams); never pipe a gating
  command into tail; never amend or force-push; stage only the files meant (a `git commit -a` swept in the lock-file deletion
  once on 2026-11-30; reverted in a new commit); measurements alone; never edit `src/` or `sim/` while an acceptance, check or
  suite runs; a new extra kind must be added to `run.EXTRA_KINDS`; never key a cache on `id()` alone; use 033's copies of the
  acceptance scripts (`specs/033-h4-lum-berry/scripts/`, with `exposure.py` and `one_gauntlet.py` for full-log runs).
- **Feature 033 `033-h4-lum-berry` (branch from `main` cf36585): Lum Berry.** Commits 3a404f6 (pre-feature evidence), 1bb697b
  (player models Lum, knob `lum`), e423cea (Lum offered last). Engine = game in 7 cases (no ledger entry). Player check on fresh
  seeds, B2 with Lum on Garchomp (the most-statused member, `exposure.py`): fresh1 28/44 p 0.076 (leaned against), fresh2 36/38
  p 0.91, pooled 64/82 p 0.16: no supported difference. Acceptance (2:01 to 2:20 PM EST): winner identical, Lum offered (32 more
  teams screened) and not chosen, equal levels 0.9375 both, 0 defects. Fast suite 655 passed. Gates (2:22 to 4:10 PM EST): Node 431 pass;
  full pytest 687 passed + 4 xfailed (1 h 46 min). **Merged to `main` 2026-11-30 5:08 PM EST on the owner's go
  (fast-forward to 890fcff, pushed).** Next H4 groups: Metronome, then the Choice items. Evidence
  `runs/033-evidence/`, log `specs/033-h4-lum-berry/validation-log.md`.
- **Feature 032 `032-seeds-test-timestamp` (branch from `main` 5013374): seeds-test timestamp flake fixed.** Only
  `sim/test/seeds.test.mjs` changed: logs compared after `stripTimestamps`; self-check added. Proof: `main`'s test fails with
  `Date.now` shifted 1 s between replays, the new one passes. Gates (12:07 to 12:32 PM EST): Node `npm test` 418/418 five runs
  in a row; fast pytest 650 passed, 32 deselected, 4 xfailed; both hashes equal `main`'s. **Merged to `main` 2026-11-30 12:40 PM EST on the
  owner's go (fast-forward to f7d0c56, pushed).**
  **New merge-gate rule (owner, 2026-11-30, replaces 012 FR-007):** Node suite + fast pytest (`-m "not battle_sim"`) before
  every merge; the full suite as well when a change affects the battle worker (alters `sim_code_hash` or touches
  `src/platsim/sim/`). Count note: `npm test` gives 417 real tests on 031's code; the 418 recorded before also counted the
  helper `test/ai_fixtures.mjs` (bare `node --test`). Use `npm test`.
  **Next after 032, the owner's choice**: the remaining H4 groups (Metronome, Lum Berry, the Choice items last), the speedups,
  the v4 retune (own-flinch valuation, second-ply samples, the move-hit record on sleep/paralysis/freeze turns).
  Standing traps: read the clock with `date`, never estimate times; decisions on fresh seeds (`--master-suffix`) when seeds were
  examined during a diagnosis; the paired script compares policies (use an equal-levels script with its own master to compare
  teams); never pipe a gating command into tail; never amend or force-push; measurements alone; never edit `src/` or `sim/` while an
  acceptance, check or suite runs; a new extra kind must be added to `run.EXTRA_KINDS` (guard test); never key a cache on `id()`
  alone; feature 018's `paired_policies.py` plays Set: use 030's copy with `--battle-style` and `--master-suffix`; Showdown writes split
  log lines twice.
- **RESUME (end of session 2026-11-24, kept for history).** 029, 030 and 031 merged to `main`; assessment
  `player-own-flinch-value` closed (kill for now; experiments on branch `assess-own-flinch-experiments`, pushed, not merged). A
  power cut rebooted the machine at 6:24 PM EST on 2026-11-24 after all work was pushed; nothing was lost.
- **Feature 031 `031-h4-kings-rock` (branch from `main` 5d8650d): King's Rock / Razor Fang.** Engine checked against the game (no
  difference); offered last for sets with an affected move, one option with 2 copies (realize gives a second holder the Razor Fang);
  multi-hit extra sets only where live (owner's decision: same-type swap, dead-move rule kept: only Torterra's Bullet Seed). Bug found
  by B5 quick and fixed: the screen's EXTRA_KINDS lacked `flinch_item` (guard test added). Acceptance (11:09 to 11:27 AM EST): B2
  identical, offered not chosen, equal levels 0.9410 both, 0 defects. Multi-hit measurement (report only): B5 Torterra Bullet Seed set
  0.8185 with King's Rock vs 0.8080 with Sitrus (p 0.41). Gates (11:50 AM to 1:27 PM EST): Node 418 pass, full pytest 682 passed + 4 xfailed. **Merged to `main` 2026-11-24 about 6:30 PM EST on the owner's go (fast-forward to cb63cf8, pushed).** Next: the remaining H4 groups (Metronome, Lum Berry, the Choice items last), the seeds-test timestamp fix, the v4 retune (FUTURE-FEATURES). Note: the
  seeds test (`sim/test/seeds.test.mjs`) fails now and then on its `|t:|` timestamp line (seen in 030 and 031); worth a small fix.
- **Feature 030 `030-player-flinch` built 2026-11-23 on its branch from `main` 9877958.** v4 models the foe's flinches on the player
  (`flinch: 'defend'`, the owner's decision after the player check and diagnosis); both sides stays available as `flinch=1`. Fixed:
  the flinched Pokemon's move-hit record is cleared. Measured on fresh seeds `fresh3`: ref 26/20, bench 35/24, B2 7/17 (no supported
  loss); about 7% slower. Acceptance (10:29 to 10:47 PM EST): snapshot identical, equal levels 0.9375 both, winner one level moved
  between Staraptor and Floatzel. Gates (10:48 PM to 12:25 AM EST): Node 414 pass, full pytest 675 passed + 4 xfailed. **Merged to `main` 2026-11-24 about 12:30 AM EST on the owner's go (fast-forward, pushed).** Assessment `player-own-flinch-value` (2026-11-23/24, `.specify/assessments/`): **kill for now**; on fresh seeds `fresh4`, turning the
  leaf's Full Restore rule off made the attack side worse (p 0.009) and more AI samples on flinch states changed nothing; knobs on
  branch `assess-own-flinch-experiments` (pushed, not merged). 031 proceeds on defence only. Diagnosis
  knobs in the v4 candidate syntax: `flinch=attack|defend|0|1`, `crn=1`, `flinchAtk=<0..1>`; paired script `--master-suffix`.
  Traps: decisions on fresh seeds only; never edit `sim/` or `src/` while a run or suite is going.
- **Feature 029 `029-h4-resist-berries` built 2026-11-23 on its branch from `main` 58f1570.** Commits: pre-feature evidence and
  scripts; the player models resist berries (v4 knob `resistBerries`, engine checks: no difference, so no ledger entry; player
  check under Shift 0.8570 vs 0.8560, p 0.63, not worse); the ranking (Defense or Special Defense per threat, ability immunities)
  and the top two appended after Shell Bell; then acceptance and docs. Acceptance (12:00 to 12:19 PM EST): berries offered (item
  deviations 142, 64 more teams screened) and none chosen; the B2 winner identical; 0 defects; identity identical. Gates (12:20 to 1:57 PM EST): Node 402 pass,
  full pytest 675 passed + 4 xfailed. **Merged to `main` 2026-11-23, about 2:05 PM EST on the user's go (fast-forward
  to 31f4795, pushed).** Next: the remaining H4 groups (King's Rock / Razor Fang, Metronome, Lum, the Choice items). Traps found: the paired script takes `file:<path>` for a team file; the damage input's move record has no
  type (take it from the move record).
- **Feature 028 `028-h4-shell-bell` built 2026-11-20 on its branch from `main` 634e270.** Commits: pre-feature evidence and
  scripts, 6d49591 (player models Shell Bell, v4 knob `shellBell`, engine checks, ledger `mech-shell-bell-substitute`, player
  check), 9c58e3c (Shell Bell offered by hold effect), then the acceptance and docs commit. Player check under Shift: 0.9565 vs
  0.9515 (p 0.41, not worse). Acceptance (11:06 to 11:23 AM EST): offered and not chosen; the B2 winner identical; 0 defects;
  identity identical. Gates (11:24 AM to 12:57 PM EST): Node 395 pass, full pytest 669 passed + 4 xfailed; sim and platsim
  hashes and the ledger version changed as expected. **Merged to `main` 2026-11-20, about 1:05 PM EST by the user (fast-forward to 269897f,
  pushed).** Next: the remaining H4 groups (King's Rock / Razor Fang, Metronome, Lum and resist berries, the Choice items). Trap: feature 018's `paired_policies.py` sends no
  battle style, so it plays Set; use 028's copy with `--battle-style`.
- **Feature 027 `027-extras-dead-moves` built 2026-11-18 on its branch from `main` 63d6329.** Commits: pre-feature evidence and
  scripts, 583d824 (extras under the dead-move rule), then the acceptance and docs commit. Acceptance (12:17 to 12:34 PM EST):
  the B2 winner identical on both codes (0 discordant pairs), 0 defects (base sets unchanged), dead moves in extras 208 → 56 all
  with filler reasons, 53 extras no longer offered, team build 6.9 s. The first full suite found a defect from 026 (id-keyed caches serving a freed
  object's entry); fixed in c4977a3 with two regression tests, acceptance rerun identical. Gates run 2 (2:29 to 3:57 PM EST):
  Node 384 pass, full pytest 665 passed + 4 xfailed. **Merged to `main` 2026-11-18, about 4:05 PM EST on the user's go (fast-forward
  to 4fa68e4, pushed).** Next: the FUTURE-FEATURES order (H4+ groups, Shell Bell first; speedups before the next long run;
  the v4 retune last). Assessment `precomputed-movesets` (2026-11-18, `.specify/assessments/`): kill
  (candidate building about 3% of a quick run; sets vary with level and team).
- **RESUME (after the reboot; updated 2026-11-20 end of session).** `main` is checked out in the main checkout, clean apart
  from the pre-existing untracked files (`.specify/assessments/`, `.specify/extensions*`, `.claude/skills/speckit-assess-*`,
  `held_items.md`, the deleted `.claude/scheduled_tasks.lock`), in sync with origin (the end-of-session docs commit is the
  head). No measurement, suite or server is running; no stash. Merged: 025 (84299da), 026 (fb0e09f), 027 (4fa68e4, with the
  fix for 026's id-keyed caches), 028 (269897f, Shell Bell: player model, offered by hold effect, ledger
  `mech-shell-bell-substitute`). Assessments closed: `dominance-list` (kill), `precomputed-movesets` (kill). Next feature: the
  user's choice; the remaining H4 groups each need player work: King's Rock / Razor Fang (flinch odds, move order), Metronome
  (consecutive use), Lum and the resist berries (single-use triggers), the Choice items last (move locking); then the speedups
  before the next long run, the v4 retune, plain-language output. Start with `git checkout -b 029-<name>` from `main`, then
  `/speckit-specify`. Session scratchpad copy: `runs/scratchpad-session-550e51a5/` (local). Standing traps: never pipe a gating
  command into tail; never amend or force-push; measurements alone; never edit `src/` or `sim/` while an acceptance, check or
  suite runs; new report fields go on the acceptance script's volatile list; never key a cache on `id()` alone; a test that
  must catch id reuse must not keep the objects alive; **feature 018's `paired_policies.py` plays Set (it sends no battle
  style): use feature 028's copy with `--battle-style`**, and add a conditions control (a known team's clear rate) to any
  paired check; Showdown writes split log lines twice, so dedupe before counting in engine tests; Earthquake's data effect is
  DOUBLE_DAMAGE_DIG; Weavile's evolution consumes a Razor Claw copy.
- **Feature 026 `026-marginal-coverage-sets` built 2026-11-13 on its branch from `main` 7c466ae (main checkout).** Commits:
  pre-feature evidence and scripts, 06ff0a4 (marginal pool, dead-move rule, cost tiers, extras), 93fe636 (filler-move note in
  the report), ce7cc91 (team-level allocation of contested TMs). Acceptance run 2 (6:46 to 7:01 PM EST) FR-012 pass: the branch's B2 winner two levels lower on average
  (51.69 vs 52.79 expected final), 0.9485 vs 0.7555 at equal levels (p 5e-66), 0 defects, 0 baseline repairs, identity rows
  identical. Gates (T019, 7:02 to 8:26 PM EST): vendored and sim diffs empty, sim hash and ledger version unchanged,
  platsim hash changed, Node 384 pass, full pytest 655 passed + 4 xfailed in 1 h 21 min. Closed with the docs commit. **Merged to `main` 2026-11-13, about 8:35 PM EST on the user's go (fast-forward,
  pushed).** Next: the FUTURE-FEATURES order (H4+ held-item groups: Shell Bell, King's Rock / Razor Fang, Metronome, the Choice
  items, Lum and the resist berries; exact speedups; the v4 retune last; plain-language output); open from 026: the 024 and 025
  extras keep dead moves (FR-007), a defence-aware move value, the user-conditioned cross-category dominance idea.
  Design corrections found at implementation (validation-log.md T003-T010): cost tiers for pool entry; a set is never dropped
  for a lower-coverage all-live one; the marginal-sum tie-break dropped; SC-006 fails as written (4.8 s with the allocation vs
  0.9 s), proposed bound 10 s for the owner's review. Evidence `runs/026-evidence/` (local), copies under
  `specs/026-marginal-coverage-sets/evidence/`. Traps: never edit `src/` while an acceptance or suite runs (the snapshot and
  the CLI subprocess tests import the code at run time); the allocation's source lookup must stay memoised (32.8 s uncached).
- **Feature 025 `025-h4-wide-lens-razor-claw` built 2026-11-13 on its branch from `main` 3a91eac (main checkout).** Commits
  fda56c9 (pre-feature evidence), a8f7792 (candidates: crit term, item-conditioned move value, Wide Lens and Razor Claw with
  item-conditioned extra sets, widened dominance rule, screen kinds, switch-reset Node test), 1f894e5 (`provenance.member_defaults`),
  then Commit 4 (acceptance and docs). **Acceptance run 2 (1:56 to 2:12 PM EST) FR-010 pass**: B2 quick same species, no member
  holds a new item, branch better at equal levels (0.923 vs 0.886, p 6e-5), level diff 0, identity rows identical, attributed diff
  0 defects over 36 members (run 1 had 10 helper-side "defects": a re-added item-conditioned set; helper fixed, rerun identical).
  Evidence `runs/025-evidence/` (local), copies `specs/025-h4-wide-lens-razor-claw/evidence/`. **Gates (T023, 2:12:57 to 3:57:23 PM EST): vendored diff empty, `sim` diff only the new test, sim hash and
  ledger version unchanged, platsim hash changed, Node 384 pass, full pytest 634 passed + 4 xfailed in 1 h 41 min. Closed with the
  docs commit. **Merged to `main` 2026-11-13, about 4:05 PM EST on the user's go (fast-forward to 84299da, pushed).** The merge command was: `git checkout main && git merge --ff-only 025-h4-wide-lens-razor-claw
  && git push`. Traps found: `report/provenance.py` must not import `candidates` (circular through `optimizer.api` → `evaluate`);
  Weavile's evolution consumes a Razor Claw copy; Earthquake's data effect is `DOUBLE_DAMAGE_DIG` (secondary, not plain); the
  acceptance script's identity comparison must be called (it was defined and unused in run 1). **After the merge: the next feature
  is the marginal-coverage candidate fix (FUTURE-FEATURES section 6, specify text drafted 2026-11-13 in the session; the user pastes
  it on a new branch from `main`).** Nothing is running.
- **Assessment `dominance-list` closed 2026-11-13 (`.specify/assessments/dominance-list/`, verdict kill as a standalone feature)**:
  a read-only probe found 17 strictly dominated attacks (three pairs) over 803 on the benchmark, 1 in a chosen set, no optimizer time
  at stake; the Lum-only berry rule and a `dominates` ride-along are recorded in FUTURE-FEATURES section 0 (H4+) and section 8.
  **Next: H4 (the first held-item group); the user asked for no specify draft yet.** `main` d75b5d5 plus this docs commit.
- **Feature 024 `024-variable-power-moves` closed on its branch 2026-11-09 (from `main` cf4a9ff; `main` has not moved). Gates (T020, 1:36 to 3:05 PM EST): vendored tree
  unchanged, Node 381 pass, full pytest 621 passed + 4 xfailed in 1 h 27 min; the three fingerprints changed (pre-024 checkpoints refused).
  Merged to `main` 2026-11-09, 3:15 PM EST on the user's go (fast-forward to f884bd2, pushed).** Next: the FUTURE-FEATURES order
  (exact speedups D, F, E, H; held-item groups; the v4 retune last, on Shift; plain-language output). Built: `sim/variable_power.mjs`, greedy-v1 scoring the four moves, `decomp/weights.py`,
  additive candidates (prefix proven), the screen superset (the user's decision after a first acceptance failed on screen sampling),
  ledger `mech-weight-tier-boundary`. Acceptance rerun: the first 81 screened teams identical to today's, 14 extras screened, the B2
  quick winner identical to today's (0 discordant at equal levels), unaffected teams identical. The moves are offered, not chosen on
  B2 quick. Evidence `runs/024-evidence/` with copies under `specs/024-variable-power-moves/evidence/`. Nothing else is running.
- **Feature 024 `024-variable-power-moves` specified 2026-11-09 (`/speckit-specify`, user's paste), branch from `main` cf4a9ff in the
  main checkout.** `specs/024-variable-power-moves/spec.md` + `checklists/requirements.md` (all pass, 0 markers). Three stories: US1
  the screening player values Return, Grass Knot, Low Kick and Gyro Ball from one shared helper (decomp formulas; recorded results
  byte-identical; a ledger entry for the weight-tier boundary), US2 the optimizer offers them in an additive candidate list (today's
  sets first and unchanged), US3 the B2 quick pair on both codes with the equal-levels paired check (a supported loss blocks the
  merge). Survey facts (2026-11-09): Showdown computes every variable move at run time; expectimax2 already models the four;
  greedy-v1 scores power-1 moves 0; `candidates.is_attack` excludes power <= 1; the 010 record blamed candidate-list displacement
  (K_MOVESETS 3 + diversity), not the moves. Next: `/speckit-clarify` (user runs it). Nothing is running.

- **RESUME (after the reboot).** `main` is checked out in the main checkout, clean, in sync with origin (the end-of-session docs
  commit is the head). No measurement, suite or server is running; no stash. Features 019 to 023 are merged; feature 023 made
  Shift the default battle style (Set behind `--battle-style set`), so every result from before 2026-11-04 is a Set result and
  pre-023 optimizer checkpoints do not resume. Next feature: the user's choice from the FUTURE-FEATURES suggested order (2. exact
  speedups D, F, E, H; 3. variable-power moves from the decomp; 4. held-item groups; 5. the v4 retune last, on Shift, with a
  threshold team; 6. plain-language output). Start it with `/speckit-specify` on a new branch from `main` (the create script no
  longer makes branches: `git checkout -b 024-<name>`). Session scratchpad copy: `runs/scratchpad-session-550e51a5/` (local).
  Standing traps: never pipe a gating command into tail; never amend or force-push; measurements alone on the machine; a worker
  response without `battle_style` is Set; fake pools must echo the style under Shift.
- **README headline rerun (docs only, user's go, 2026-11-04 10:21 PM EST)**: `evaluate tests/fixtures/reference_team.json
  --runs 2000 --seed fixed --workers 16` under today's defaults (v4, adaptive 0.98, Shift): clear rate 0.9715 [0.9642, 0.9788],
  107 s (was 0.9445, 769 s under v2/full/Set); `runs/readme-shift/ref-2000` (local); README has both blocks. The optimize
  headline (`runs/final-defaults`, 2026-10-08, Set, v2) is not rerun. No code change.

- **Feature 023 `023-shift-battle-style` closed on its branch 2026-11-04 (from `main` 581e836; `main` has not moved).
  Shift battle style: `--battle-style {set,shift}` on evaluate and optimize, **Shift the default on the user's go
  (5:25 PM EST)**, Set the reference. Acceptance (T020): Shift better on all four teams (ref 0.951 -> 0.974, b2-main
  0.912 -> 0.987, b2-branch 0.776 -> 0.979, B3 0.761 -> 0.985; control 0 discordant; B2 quick two levels lower). Gates
  (T023, 6:11 to 7:36 PM EST): vendored tree unchanged, Node 372 pass, full pytest 614 passed + 2 fake-pool tests fixed
  (test file only) and rerun green. Hashes and the ledger version changed (pre-023 checkpoints do not resume). Nothing
  is running. Merged to `main` 2026-11-04, 7:50 PM EST on the user's go (fast-forward to ab5a06d, pushed).**
  Commits b565099, 78102b9, 2006ad3, 58406ea, 670ce6d, then the closing commit. Evidence `runs/023-evidence/` (local)
  with copies under `specs/023-shift-battle-style/evidence/`. Traps: a worker response without `battle_style` is Set
  whatever the Python default (`style_of`); fake pools must echo the style under Shift; Scizor/Bronzong are Steel in
  fixtures; set `switchFlag` before `makeRequest`; never pipe a gating command into tail. Next: the FUTURE-FEATURES order
  (exact speedups D, F, E, H; variable-power moves; held items; the v4 retune last, on Shift).
- **Feature 022 `022-confirm-adaptive-sampling` closed on its branch 2026-11-04 (from `main` 93ac7c8; `main` has not moved).
  Gates (T021, 1:36 to 3:06 PM EST): sim hash unchanged, `diff main -- sim` empty, Node 351 pass, full pytest 610 passed + 4 xfailed
  in 1 h 28 min. **Merged to `main` 2026-11-04, 3:15 PM EST on the user's go (fast-forward to a989b62, pushed).** Nothing is running. Next feature: the user's choice from the FUTURE-FEATURES suggested order (lead named in every output
  is the small go item; v4 retune near the threshold; Shift). Traps: never amend or force-push (classifier denies both); `discarded`
  counts are logged only, never in result.json (chunk-size dependent); any test asserting a default uses the constant, not a literal.

- **Feature 022 `022-confirm-adaptive-sampling` built 2026-11-04 on its branch (from `main` 93ac7c8): `optimize --sampling adaptive`
  (+ `--floor`) for the confirmation stage, the runner-up paired by kind and seed, the borderline extension in `run_adaptive`, provenance
  `sampling_per_stage`, canonical key order for the provenance's stage records; `full` the default; `sim/` untouched.** Acceptance (T017):
  confirm alone 2.33x on b2-main / 1.00x on B3 (contained, agree); pairing control exact; resume control byte-identical; B2 quick end to
  end failed containment by 0.002 at the quick count (full borderline and bumped, adaptive passed one level lower, same team at equal
  levels). **User decision (T020, 1:40 PM EST): keep `full` as the optimizer's default; adaptive behind the flag.** Pending: the
  full-suite gate (T021, about 1 h 20 min) and the closing commit; merge on the user's go. Commits 851c9cb (code + tests), then the acceptance commit. Evidence `runs/022-evidence/` (local) with copies
  under `specs/022-confirm-adaptive-sampling/evidence/`. Correction to 021 found here: `discarded` depended on the chunk size and is
  now logged, not written to result.json.
- (previous) feature 021 merged to `main` 2026-11-04; adaptive sampling is evaluate's default.

- **Feature 021 `021-adaptive-e4-sampling` built 2026-11-03 on its branch (from `main` c7cb162): `evaluate --sampling adaptive`
  (+ `--floor`), new `src/platsim/sampling.py`, reports and web view carry the run mix, the top-up starts from the sampling runs;
  `full` unchanged and the default; `sim/` untouched (sim hash `299b1b…` unchanged).** Acceptance (T017, 8:22 to 8:50 PM EST): all
  five legal teams contained and agreeing; ref 1.94x at floor 0.99, B2 teams 1.70 to 2.06x at floor 0.98 (never switch at 0.99), B3
  1.0x. Controls pass. **User decision (T021, 9:00 PM EST): adaptive is evaluate's default at floor 0.98** (`evaluate_team` keeps full for
  the optimizer). **Gates green (T022: Node 351 pass; full pytest 599 passed + 1 web-view key-set pin fixed and rerun green). Merged to `main` on the user's go (7c84f9c, a merge commit: main had gained the FUTURE-FEATURES order commit after the branch point).** Commits 728c914, 20ed8a3, 1a04009. Evidence
  `runs/021-evidence/` (local) with copies under `specs/021-adaptive-e4-sampling/evidence/`. Trap: the policy benchmark fixture
  cannot go through `evaluate` (placeholder sources); the 018 v2 B2 team equals 014 b2-branch.
- (previous) features 019 and 020 merged to `main` 2026-11-03.

- **Feature 020 `020-lead-spike` implemented 2026-11-03 on its branch (from `main` ade9f9d), measurement only: no file under `sim/` or
  `src/platsim` changed.** Six leads × 2,000 paired gauntlets (v4) on three optimizer-built teams (014 b2-main, 014 b2-branch, 018 v2
  B2): spreads 9.2 / 10.2 / 8.7 points; split-sample test (best lead on pairs 0..999, McNemar on 1000..1999): no supported gain on any
  team (b2main Staraptor +2.0 points p 0.121; the other two already Garchomp-first best); control 0 discordant. **Verdict: no-go for a
  confirmation-stage lead check; the "lead named in every output" follow-on stands (go, small).** Evidence `runs/020-evidence/` (local)
  with summaries under `specs/020-lead-spike/evidence/`; log `specs/020-lead-spike/validation-log.md`. Gate: fast-mode pytest + Node
  suite + hash check. **Merged to `main` 2026-11-03 (0564c7d) on the user's go.** Next: 021 (adaptive Elite Four sampling in `evaluate`, delta-method interval, go) or the
  lead-reporting follow-on, user's choice.
- (previous) feature 019 merged to `main` 2026-11-03 (user decision: delta-method interval; 021 is go).

- **Feature 019 `019-e4-sampling-spike` implemented 2026-11-03 on its branch (from `main` 1ca9bb3), measurement only: no file under
  `sim/` or `src/platsim` changed (hashes `sha256:299b1b…` / `sha256:e01c1c…` unchanged).** Three questions answered: (1) the composite
  estimator reproduces the ten stored point estimates but its Bonferroni interval makes four threshold teams borderline (FAIL as
  specified; the delta interval agrees on all ten); (2) the replay on two fresh 2,000-run recordings passes (reference: 81 to 91%
  Cynthia-only at floors 0.99 / 0.98, verdict unchanged; B3: never switches); (3) Elite Four 0.72 of battle time on the pool, harness
  proven by identical digests. Projection 1.85 to 2.87x on a reference evaluation. **Verdict: no-go as specified, conditional go:
  the owner decided (4:50 PM EST) to adopt the delta-method interval: 021 is go**; 019 merged to `main`. Evidence
  `runs/019-evidence/` (local, gitignored) with summaries under `specs/019-e4-sampling-spike/evidence/`; log
  `specs/019-e4-sampling-spike/validation-log.md`. Merge gate per clarification: fast-mode pytest + Node suite + hash check (full
  suite skipped on that evidence). Merge on the user's go. Next: the user's decision on the interval, then 020 (lead spike).
- (previous) feature 018 merged to `main` 2026-11-03; v4 is the default player.

- **Feature 018 merged to `main` 2026-11-03 (user's go "merge if it passes").** T037 full suite on 0edba14: 561 passed, 4
  xfailed, 2 failed in 54 min 46 s; the two failures were `battle_sim` tests pinning the literal `expectimax2-v2` as the
  report's player (`test_evaluate.py::test_determinism_fast`, `test_optimize_small.py::test_optimize_quick_deterministic_and_legal`),
  fixed to `DEFAULT_PLAYER_POLICY` and rerun green (2 passed, 22 min 29 s). Code unchanged between runs. Fast-forward
  0edba14 + test fix + docs → e2bbf2a. Nothing is running. **Trap**: any test asserting the default player must use
  `platsim.evaluate.DEFAULT_PLAYER_POLICY`, never the literal; the fast set does not reach the `battle_sim` ones. Next
  feature: the user's choice from FUTURE-FEATURES (section 7 follow-up (a) milder v4 set near the threshold; exact items
  D, F, E, H as 019+; section 3 Shift; section 4 plain-language output; section 0 H4+ item groups).

- **Feature 018 `018-expectimax2-v4` implemented 2026-11-02/03 (T001-T035 done; T036 gates in progress, T037 full suite
  and the merge wait for the user).** Branch from `main` 7a88ae6, main checkout, pushed. Code commits `518fe1f` (US1: v4,
  per-version budget, candidate names), `412783d` (US3 plumbing: `DEFAULT_PLAYER_POLICY`, `optimize --player-policy`),
  `6e00512` (ladder script + ladder), `718002f` (final `V4_OPTS` 4/1/2/0.05, fixture entry `05fa8cb1…`, strength tests);
  then the docs/B2 commits and commit 5 (default flipped to v4 on the user's decision, 12:46 PM EST). Numbers: v4 1.64x single
  process, 1.35x pool; ladder: beam 1 dropped (worse on b2main), the rest passed; **caveat**: near the 0.75 threshold v4 is
  2-3 points weaker (p 0.006; pooled 0.007) and B2 quick settled +1 level on 5 of 6 members (407 → 350 s). Evidence
  `runs/018-evidence/` (pairs cache, b2-*, bench/pool JSON), log `specs/018-expectimax2-v4/validation-log.md`.
  Remaining: T036 gates (Showdown diff, Node suite, fast mode) then commit 5; T037 `uv run pytest -q --durations=25 >
  runs/018-evidence/full.log 2>&1` (about 1 h; the strength test now runs v4 at 2,000) on the user's go; merge on the
  user's second go (`git checkout main && git merge --ff-only 018-expectimax2-v4 && git push`). `sim_code_hash` and
  `platsim_code_hash` changed (checkpoints before 018 will not resume; the job fingerprint adds `player_policy` only when
  it differs from the default). `data/generated/` unaffected. Hand checks: `node sim/bench.mjs` (now v4 by default) prints
  `digest_full 05fa8cb1…`; `--policy expectimax2-v2` prints `db6d20cf…`. Next feature: FUTURE-FEATURES section 7
  follow-ups (a milder v4 set near the threshold) or the exact items D, F, E, H as 019+, user's choice.
- **Feature 018 `018-expectimax2-v4` specified 2026-11-02, 1:53 PM EST (`/speckit-specify`, user's go).** Branch from `main`
  7a88ae6, main checkout; `specs/018-expectimax2-v4/spec.md` + `checklists/requirements.md` (all items pass, 0
  clarification markers). Four stories: US1 the new policy by name (v1/v2 unchanged, determinism, own replay entry),
  US2 the reference-first ladder (each knob alone, then combinations; 2,000 paired runs vs v2 on four fixed teams,
  McNemar exact, pairing control), US3 the B2 optimizer end to end at equal levels (010 rule, wall ratio), US4 the
  default-player switch only after US2 and US3 pass. `/speckit-clarify` (2 answers: full 2,000 x 4-team protocol for every
  candidate; speed reported, not gated). `/speckit-plan` 2:22 PM EST: plan.md, research.md (R1-R9), data-model.md,
  contracts/{policy-api,python-and-cli}.md, quickstart.md. Design: the four knobs as version options (`V4_OPTS`),
  candidate names `expectimax2-v4?kRoot=..&kPly2=..&beam=..&floor=..` resolved by the gauntlet (seeded from the base
  name), `scripts/paired_policies.py` for the ladder, `DEFAULT_PLAYER_POLICY` as the single Python default plus
  `optimize --player-policy`; five commits; about 4-5 h of local pool time. `/speckit-tasks` 3:06 PM EST: tasks.md, 37 tasks
  (15 runs/gates/commits): T001-T003 setup + replay gate, T004-T010 US1 policy (commit 1), T011-T015 US3 plumbing (commit 2),
  T016-T023 US2 ladder (commit 3, the long part), T024-T028 US1 final + fixture (commit 4), T029-T037 US3 runs, US4 gated
  switch, docs, full suite. Next: the user runs `/speckit-analyze` (optional) then `/speckit-implement`. Nothing is running.
- **User decision 2026-11-02 (1:50 PM EST): the next feature is 018 = `expectimax2-v4` (approximations), ahead of the exact
  items D, F, E, H.** Sizing runs done read-only (in-memory parameter patches, `runs/017-evidence/scratchpad/prof4/REPORT4.md`
  appendix, `v4_*.json`): K_PLY2 1 → 1.25x, beam 1 → 1.22x, K_ROOT 4 → 1.08x, floor 0.02 → 1.07x (0.05 → 1.20x),
  K_PLY2 1 + beam 1 → 1.49x, all four → 1.75x; clear counts over 40 gauntlets within noise. Specify draft:
  `runs/017-evidence/scratchpad/prof4/specify_018_v4.txt` (reference-first acceptance: paired 2,000-run comparisons vs v2
  on four teams + the B2 optimizer at equal levels; v4 becomes the default only if not worse). Next: the user runs
  `/speckit-specify` with that text. Nothing is running; `main` 6ab83b5+docs, code untouched.
- **Post-017 re-profile done 2026-11-02, 1:40 PM EST (read-only; `main` 6ab83b5 untouched by code).** Same 40-gauntlet set
  and harness, hooks verified (hooked == plain digest); report `runs/017-evidence/scratchpad/prof4/REPORT4.md`, manifest
  `runs/017-evidence/prof4.sha256` (git-ignored). Headline 9.9 ms/decision; AI prediction 44.1% (adapter 20.4,
  interpreter 7.7), turn resolution 11.9 (`resolveTurn` 6.7 self), real-battle Showdown 11.5, damage tables 7.8, gc 5.0.
  Measured for D-G: `Constants.get` 5.9% self; the merge's cheap pre-key repeats for only 37,424 of 1,046,054 branches
  (3.6%), so a bucketed merge is exact and skips 96% of the 1.05 M signatures; `damageOutcomes` 66% repeats of 3.6%;
  G (`IfLoadedEqualTo` 294 short runs, longest 7) is worth under 1% and is deferred; new item H (adapter read memos,
  est. 4-5%) recorded. **Proposed next feature (user's call, user runs the stages): exact round four = D constants
  hoisting + F bucketed merge + E damage-outcome memo; specify text at
  `runs/017-evidence/scratchpad/prof4/specify_018.txt`** (if it takes 018, the approximations move to 019). FUTURE-FEATURES
  section 7 carries the measured list. Nothing is running.
- **Feature 017 merged to `main` 2026-11-02 (user's go: "if there are no issues with the full suite, then merge"): fast-forward
  f6d845c → `3b4b3b1`, pushed; branch `017-exact-dispatch-speedups` kept (local + GitHub). T033 full suite
  11:55:41 AM to 12:50:51 PM EST: 556 passed, 4 xfailed, exit 0, 55 min 07 s (1 h 05 min after 016, 1.19x). Nothing is
  running. `data/generated/` needs no re-extract. Next feature, only when the user asks (user runs the `/speckit-*`
  stages): FUTURE-FEATURES section 7, either the remaining exact items D-G (re-profile first) or 018 = `expectimax2-v4`
  approximations; H4 held items after.**
- **Feature 017 `017-exact-dispatch-speedups` implemented 2026-11-02 (T001-T033 done; merged, see above).** Branch from `main` f6d845c, main checkout, pushed; code commits `6ed38a3` (instrumentation:
  `INTERP_STATS`, bench `interp_steps`), `e10e818` (US1 dispatch tables + argument index + one interpreter loop),
  `ea727ec` (US2 policy damage inputs from the root adapter's memo, CHECK covers the structs), `3d3cb09` (US3 speed pair
  memo, `compareBattlerSpeedDirect` reference, `speedInfo` once per state), then the docs commit. Exact: replay test
  against the unchanged 015 fixture green after every commit (digests `db6d20cf…` / `1273b694…`, every choice, every
  draw count); exhaustive dispatch equivalence 10 tables x 279 values, 0 mismatches; speed-pair equivalence 1,001 real
  views x 3 callers, 0 differences; full-set CHECK runs 35.2 M (v2) / 50.2 M (v1) comparisons, 0 mismatches; freeze run
  174/174. **Speed on the fixed set, same session: v2 1.014 → 1.244 gauntlets/s single process (1.23x, 12.4 → 9.8
  ms/decision), v1 1.22x, 16 workers 4.07 → 4.55 (1.12x, 9.8 → 8.8 s); interpreter steps 143.0 M → 15.9 M (9.0x
  fewer); results byte-identical throughout.** Node suite 347/347 (one known `seeds.test.mjs` timestamp flake on the
  first run, rerun clean). Log `specs/017-exact-dispatch-speedups/validation-log.md`, evidence `runs/017-evidence/`.
  Remaining: the user's hands-on testing, then T033 (`uv run pytest -q --durations=25 > runs/017-evidence/full.log 2>&1`,
  about 1 h 05 min, nothing else running), then merge on the user's go (`git checkout main && git merge --ff-only
  017-exact-dispatch-speedups && git push`). `sim_code_hash` changed again (checkpoints before 017 will not resume);
  `data/generated/` unaffected. Hand checks: `node sim/bench.mjs --policy expectimax2-v2` prints `digest_full
  db6d20cf…` and `interpreter steps` about 15.9 M; `PLATSIM_AI_CHECK=1 node sim/bench.mjs --policy expectimax2-v2`
  reports `0 mismatches`. Traps: never commit or switch while a run is going; the replay fixture and the golden
  fixtures are never re-recorded; `pgrep -a -x node` before measurements (never `pgrep -f` with the script name);
  tests that hand-edit an instruction copy must rebuild `ins.a` (`withArg` in `ai_cmds_misc.test.mjs`); tests that
  change `speedRand` on an adapter must call `beginDecision()`. Next feature after the merge: FUTURE-FEATURES section 7
  (D-G exact items, or 018 = `expectimax2-v4` approximations), user's choice.
- **Feature 017 `017-exact-dispatch-speedups` specified 2026-11-02, 10:26 AM EST (`/speckit-specify`, user's go).** Branch from
  `main` f6d845c, main checkout; `specs/017-exact-dispatch-speedups/spec.md` + `checklists/requirements.md` (all items
  pass, 0 clarification markers). Three stories: US1 one-step effect dispatch in the trainer-AI interpreter (both loops,
  plain and tracing), US2 live-Pokemon conversions shared per player decision, US3 one speed pair per hypothetical state;
  US4 measurement. Acceptance = the unchanged 015 replay fixture (digests `db6d20cf…` / `1273b694…`, every choice and
  draw count), SC-002 >= 1.15x single process vs the same-session `main` figure. `/speckit-clarify` 10:30 AM EST (2 answers:
  the in-script speed comparison shares the per-state speed values; the bench tool reports interpreter steps).
  `/speckit-plan` 10:43 AM EST: plan.md, research.md (R1-R7), data-model.md, contracts/{interp-api,adapter-api,policy-and-bench}.md,
  quickstart.md. Design: parse-time dispatch tables on effect-check runs (split at entry points) + `ins.a`/`ins.jt`
  argument index + one interpreter loop with an `onStep` hook; the policy's `damageTable` reads the root adapter's 015
  memo and copies before `fix()`; one speed pair per adapter per decision (`ai.speedPair`, `compareBattlerSpeedDirect`
  kept as reference) + `speedInfo` once per state via a thunk; `INTERP_STATS` reported by `bench.mjs`. Five commits
  (instrumentation, US1, US2, US3, docs). `/speckit-tasks` 10:47 AM EST: tasks.md, 33 tasks (12 gates/measurements/commits),
  5 commits: T001-T003 baseline on `main`, T004-T007 replay gate + instrumentation commit, T008-T014 US1, T015-T020 US2,
  T021-T028 US3, T029-T033 US4 + full suite. Next: the user runs `/speckit-analyze` (optional) then `/speckit-implement`.
  `data/generated/` needs no re-extract (no extractor change). Nothing is running.
- **Resume checklist (2026-11-02, 10:18 AM EST; superseded by the 017 note above for the branch state).** Session goal: continue the expectimax2 speed work. `main` f67ff1e is checked out,
  in sync with `origin/main`; nothing is running; no feature branch yet. Health check on `main` this morning: Node suite
  334/334 (139 s), `node sim/bench.mjs --policy expectimax2-v2` digest `db6d20cf…`, 1.019 gauntlets/s, 12.4 ms/decision.
  **Post-016 re-profile done (read-only; repo untouched):** same 40-gauntlet set and harness as 015's, hooks verified
  (hooked == plain digest), report `runs/016-evidence/scratchpad/prof3/REPORT3.md`, evidence manifest
  `runs/016-evidence/prof3.sha256` (git-ignored, local only; scratchpad copy in `prof3/`). Headline: AI prediction 45.8%
  of time (adapter 18.7, interpreter 10.7, choose 6.6, damage 5.8), turn resolution 10.8, real-battle Showdown 9.4,
  policy damage tables 9.2, shadow views 5.5, matchupScore 4.9, gc 4.4. New counters: the interpreter runs 143 M
  instructions per bench run, 128 M of them `IfCurrentMoveEffectEqualTo` (two script runs of 178 and 152 instructions);
  `battlerFromShowdown` built 677 k times for ~34 k distinct (live mon, decision) pairs; `speedInfo` 247 k calls for
  55 k views; a `matchupScore` memo would hit 0 of 12,269 (killed); a `damageOutcomes` memo would hit 66%. Ranked list
  and estimates: FUTURE-FEATURES section 7 ("Exact, next in line", A-F). **Proposed next feature (user's call, user runs
  the stages): exact round three = A interpreter effect dispatch + B policy damage-input memo + C one speed pair per
  view; specify text drafted at `runs/016-evidence/scratchpad/prof3/specify_017.txt`** (if it takes the number 017, the
  `expectimax2-v4` approximations move to 018). D (`Constants.get` hoisting), E, F after. Acceptance as in 015/016: the
  replay fixture unchanged, digests `db6d20cf…` / `1273b694…`, every choice and draw count equal; no Showdown diff.

- **Resume checklist (2026-11-01, 10:40 PM EST).** `main` is checked out in the main checkout, in sync with
  `origin/main` (015 and 016 merged today; last commits are doc-only: RUN-STATE, README testing section,
  FUTURE-FEATURES section 5 after a stale-docs pass). Nothing is running; no stash. The only uncommitted files are
  the user's own (see "Uncommitted on purpose" below). `data/generated/` is current for `main` (no extractor change
  in 015/016). Every session scratch file has a copy under `runs/015-evidence/` or `runs/016-evidence/` (manifests
  `scratchpad.sha256` in each; git-ignored, local only). No feature is in progress; the next one is the user's
  choice (FUTURE-FEATURES section 7: 017 `expectimax2-v4` approximations or the remaining exact items; then H4).
  Quick health check on resume: `(cd sim && node --test test/*.test.mjs)` expects 334 pass (about 2.5 min);
  `node sim/bench.mjs --policy expectimax2-v2` expects `digest_full db6d20cf…` and about 1.0 gauntlets/s.

- **Feature 016 merged to `main` 2026-11-01, 9:25 PM EST (user's go): fast-forward 19519ed → `b15dbb2`, pushed.**
  `main` is checked out in the main checkout, in sync with `origin/main`; branch `016-exact-damage-speedups` is kept
  (local + GitHub, same commit). Nothing is running. `data/generated/` needs no re-extract (no extractor change).
  `sim_code_hash` changed (015 and 016), so optimizer checkpoints made before them will not resume. Merge-rule gates
  on the merged code: Node 334/334, fast mode 528 passed / 4 xfailed, full suite 556 passed / 4 xfailed in 1 h 05 min
  (2 h 09 min before 015). Speed on the fixed set: v2 0.386 (before 015) → 0.725 (after 015, same-day re-measure) →
  1.049 gauntlets/s single process; 16 workers 2.91 → 3.99 after 016; results byte-identical throughout.
  Next feature, only when the user asks (user runs the `/speckit-*` stages): FUTURE-FEATURES section 7, either
  017 = `expectimax2-v4` approximations (paired B1-B5 runs vs v2, McNemar) or the remaining exact items (matchupScore /
  damageOutcomes memo, interpreter argument index, `K()` hoisting); H4 held items after. The `seeds.test.mjs`
  timestamp flake is still a separate test-only item. Hand checks: `node sim/bench.mjs --policy expectimax2-v2` prints
  `digest_full db6d20cf…`; with `PLATSIM_AI_CHECK=1` it reports `0 mismatches`.
- **Feature 016 `016-exact-damage-speedups` implemented 2026-11-01 (T001-T025 done; merged, see above).** Branch from `main` 19519ed, main checkout, pushed; code commits `ba9fd21` (US1 type-chart
  plan), `d4e6276` (US2 AI pre-variance memo + `PLATSIM_AI_CHECK` control mode), `a9ddfcf` (US3 shared id mappers),
  then the docs commit. Exact: replay test against the unchanged 015 fixture green after every commit (digests
  `db6d20cf…` v2 / `1273b694…` v1, every choice, every per-decision draw count); randomized equivalence test (20,000
  synthetic + 1,500 real-data matchups x 16 rolls, 0 mismatches, positive control); full-set CHECK runs 5.59 M (v2)
  and 7.90 M (v1) comparisons, 0 mismatches; freeze run 157/157. **Speed on the fixed set, same session: v2 0.725 →
  1.049 gauntlets/s single process (1.45x, 17.8 → 12.0 ms/decision), 16 workers 2.91 → 3.99 (1.37x, 13.7 → 10.0 s),
  v1 0.475 → 0.706 (1.49x).** Node suite 334/334. Log `specs/016-exact-damage-speedups/validation-log.md`, evidence
  `runs/016-evidence/`. **T025 full suite passed 2026-11-01, 8:19 to 9:24 PM EST: 556 passed, 4 xfailed, exit 0, 1 h 05 min (vs 1 h 20 min
  on `main` after 015).** Remaining: merge on the user's go (`git checkout main && git merge --ff-only 016-exact-damage-speedups && git push`). `sim_code_hash` changed again (checkpoints before
  016 will not resume); `data/generated/` unaffected. Next feature after the merge: 017 = `expectimax2-v4`
  approximations (FUTURE-FEATURES section 7), or the remaining exact items there, user's choice.
  Hand check: `node sim/bench.mjs --policy expectimax2-v2` must print `digest_full db6d20cf…`;
  `PLATSIM_AI_CHECK=1 node sim/bench.mjs --policy expectimax2-v2` must report `CHECK mode  N checks, 0 mismatches`.
- **Feature 015 merged to `main` 2026-11-01, 1:20 PM EST (user's go): fast-forward c751fb2 → `3c77f0e`, pushed.**
  `main` is checked out in the main checkout, in sync with `origin/main`; branch `015-exact-ai-speedups` is kept
  (local + GitHub, same commit). Nothing is running. `data/generated/` needs no re-extract (identical on both
  branches, `runs/015-evidence/extract_{main,branch}.log`). `sim_code_hash` changed, so optimizer checkpoints made
  before 015 will not resume. Full merge-rule gates on the merged code: Node 326/326, fast mode 528 passed /
  4 xfailed, full suite 556 passed / 4 xfailed in 1 h 20 min (was 2 h 9 min on c751fb2). Speed on the fixed set:
  v2 0.386 → 0.779 gauntlets/s single process (2.02x), 16 workers 1.91 → 3.22 (1.68x), results byte-identical.
  Next feature, only when the user asks (user runs the `/speckit-*` stages): FUTURE-FEATURES section 7 lists the
  follow-ons (a3 second-level damage memo, a4 persisting damageTable/matchupScore, hoisting the ~250 `K()` sites,
  feature 016 `expectimax2-v4`); H4 (section 0) is 017+; the `seeds.test.mjs` timestamp flake is a test-only item.
  Hand check at any time: `node sim/bench.mjs --policy expectimax2-v2` must print `digest_full db6d20cf…`.
- **Resume checklist (2026-10-31, 8:25 PM EDT; superseded by the merge note above, kept for the commands).** Feature 015 (`015-exact-ai-speedups`) is implemented, T001-T034
  done, **T035 (full suite) and the merge are open and wait for the user**. Branch `015-exact-ai-speedups` is checked
  out in the main checkout, in sync with `origin/015-exact-ai-speedups`. Last code commit `7f21e14` (five commits:
  `dcf620c`, `fb4634a`, `6bfe692`, `61341b6`, `7f21e14`); only `docs(015): resume checklist` commits sit on top of it. `main` is still `c751fb2`. Nothing is running; no stash. The only
  uncommitted files are the user's own (see "Uncommitted on purpose" below). `data/generated/` is identical on
  `main` and the branch (same 11 file hashes, `runs/015-evidence/extract_{main,branch}.log`), so no re-extract is
  needed when switching between them; 015 changed only `sim/`, not the extractor. Every session scratch file
  (profiles, suite logs, baseline JSONs) has a byte-identical copy under `runs/015-evidence/` (git-ignored; manifest
  `runs/015-evidence/scratchpad.sha256`), so losing the scratchpad on reboot loses nothing.
  **To pick up testing in a new session**, from the repo root on the branch:
  1. `git status --short` (expect only the user's files); `git log --oneline -3` (expect `7f21e14` under the
     resume-checklist doc commits); `git status -sb | head -1` (expect no ahead/behind).
  2. Quick gates: `(cd sim && node --test test/*.test.mjs)` expects 326 pass (about 5 min; the replay test alone
     takes 35-45 s on 16 worker threads); `uv run pytest -q -m "not battle_sim"` expects 528 passed, 4 xfailed
     (about 10 min). Known flake, not 015: `sim/test/seeds.test.mjs` compares raw logs with `|t:|` timestamps and
     fails when two battles straddle a second (seen once, 325/326; rerun was 326/326).
  3. Speed check by hand: `node sim/bench.mjs --policy expectimax2-v2` (40 gauntlets, about 1 min) must print
     `digest_full db6d20cf59008d32640358a6a143eb94d5102b46ebcc0d116f39c2856fd504d3` and about 0.78 gauntlets/s;
     `uv run platsim bench --workers 16` adds the pool half (about 2 min) and must end with `digests agree  True`.
     Before/after numbers and logs: `specs/015-exact-ai-speedups/validation-log.md`, `runs/015-evidence/`.
  4. **T035 done 2026-11-01 (user's go): `uv run pytest -q --durations=25`, 10:40 AM to 12:00 PM EST, 556 passed,
     4 xfailed, exit 0, 1 h 20 min (vs 2 h 9 min on `main`, 1.61x).** Log `runs/015-evidence/full.log`, times in
     `full.start`, details in the validation log. All gates for the merge rule are now green on the branch.
  5. **Merged 2026-11-01, 1:20 PM EST** (fast-forward to `3c77f0e`, pushed; see the top note). `sim_code_hash` changed, so optimizer checkpoints made before 015 will not resume.
  Follow-ons already written down: FUTURE-FEATURES.md section 7 (a3 second-level damage memo, a4 persisting
  damageTable/matchupScore, hoisting the ~250 `K()` sites, feature 016 `expectimax2-v4`); the seeds.test.mjs
  timestamp flake is a separate test-only Spec Kit item.

- **In progress (2026-10-30, session started 2:54 PM EDT): expectimax2-v2 speed work, measurement phase.**
  Goal: make the player policy faster by algorithmic changes (not a port). User decisions: run the full
  pytest suite on `main` first: **done, passed** (c751fb2; `uv run pytest -q` 551 passed, 4 xfailed, exit 0,
  2:54-5:04 PM EDT, 7764 s; `node --test` 314/314, exit 0, 257 s; logs in the session scratchpad `suite/`);
  this closes the "Open gap: merge rule" item below for 013/014. Exact speedups =
  feature 015, approximations = feature 016 (H4 moves to 017+); any decision-changing policy is registered as
  `expectimax2-v4` (never `-v3`, archived 007's name). Plan: `~/.claude/plans/pasted-content-id-245a-goal-make-eager-squid.md`.
  Step 1 = profile (`node --cpu-prof`, fixed gauntlet set, a module load hook that patches the policy source in
  memory for counters; repo untouched; harness in the scratchpad `prof/`: run_gauntlets.mjs, hooks.mjs,
  register.mjs, analyze_profile.mjs). Smoke test (1 Aaron battle) passed: 16 hook patches each matched once,
  hooked and plain runs give the same result digest. Profile set: N=20 gauntlets x 2 teams (benchmark fixture,
  reference fixture), seed blocks `prof-a-*` and `prof-b-*`, all 5 trainers, stop_on_loss false: **done 5:15 PM EDT**
  (report + logs + .cpuprofile copied to `runs/015-evidence/scratchpad/prof/` (summary `REPORT.md`, specify text
  `specify_015.txt`) and the suite logs to `runs/015-evidence/scratchpad/suite/`; git-ignored, local only). Headline: v2 0.386 gauntlets/s single process, 34.2 ms/decision, 44.7 AI
  calls/decision; greedy-v1 6.75 gauntlets/s on the same seeds. 72% of time is the opponent-AI prediction
  (aiDecide); inside it 36% of ALL time is `fromShowdown`/`battlerFromShowdown` input conversion (redone per
  move per sample, incl. live `Pokemon.getTypes` -> runEvent on the root view) and 11-15% is `constants.get`
  string lookups (`effectIn` in sim/ai/calcdamage.mjs). Killed by measurement: cloning (0.7%), prediction-cache
  keys (0.35% hit rate now, coarse-key bound <= 12% of ply-2 calls), end-state merge (collapses 0.5%).
  Hook/plain digests identical (db6d20cf...). Step 2 ranked list presented 5:20 PM EDT. **User decision
  (5:25 PM EDT): feature 015 = exact items (a1) memoise the AI damage-calc inputs per adapter/decision and
  (a2) pre-resolve `constants.get` lookups (`effectIn`, hot `K()` sites) in sim/ai.** v2's decisions must stay
  identical: acceptance = a Node test replaying the profile seed set (`prof-a-*`, 20 x 2 teams) against the digest
  recorded on `main` (db6d20cf59008d32640358a6a143eb94d5102b46ebcc0d116f39c2856fd504d3) plus every p1 choice;
  existing determinism + AI golden tests. Follow-ons (a3 second-level damage memo, a4 persist damageTable/
  matchupScore) and feature 016 (`expectimax2-v4`: K_PLY2 1, branch floor, beam 1) wait. `/speckit-specify` run 5:30 PM EDT: branch
  `015-exact-ai-speedups` (from `main` c751fb2, main checkout), `specs/015-exact-ai-speedups/spec.md` +
  `checklists/requirements.md` (all items pass). `/speckit-clarify` 5:35 PM EDT: replay test runs the full 40-gauntlet
  set in the default Node suite; the benchmark harness ships with the sim (`sim/bench.mjs` + `platsim bench`).
  `/speckit-plan` 5:50 PM EDT: plan.md, research.md (R1-R7), data-model.md, contracts/{adapter-api,bench-tool}.md,
  quickstart.md. Design: adapter `damageInput()` memo + `beginDecision()` at `decide()` and `makeContext()` (the
  root view's adapter is the per-battle mirror's); `Constants.get` fast path + resolved effect Sets; proof chain
  = fixture recorded at the instrumentation commit whose v2 digest must equal `main`'s db6d20cf...
  `/speckit-tasks` 2026-10-31: tasks.md, 35 tasks (11 gates/measurements/commits), commit order 1 instrumentation
  + fixture, 2 US1 memo, 3 US2 constants, 4 `platsim bench` + docs. `/speckit-analyze` 2026-10-31: 0 critical;
  user decided FR-006 covers the effect-table checks only, hoisting the ~250 `K()` sites is a future plan (spec
  Clarifications 2026-10-31; FUTURE-FEATURES section 7); draw counts recorded per decision (analyze I2, user).
  **`/speckit-implement` 2026-10-31, 3:47-4:30 PM EDT: T001-T031 done**, log `specs/015-exact-ai-speedups/validation-log.md`,
  evidence `runs/015-evidence/`. Commits (all pushed): `dcf620c` bench tool + `STATS.aiDraws` + fixture
  `sim/test/replay_prof_a.json` + replay test (v2 digest = `main`'s db6d20cf..., v1 = 1273b694...); `fb4634a` US1
  memo (`ai.damageInput`/`beginDecision`); `6bfe692` US2 constants (`Constants.get` fast path, `effectSet`);
  `61341b6` `platsim bench`. Results byte-identical throughout (digests, every p1 choice, AI draws per decision).
  **Speed on the fixed set: v2 0.386 → 0.779 gauntlets/s single process (2.02x, 34.2 → 16.6 ms/decision);
  16 workers 1.91 → 3.22 gauntlets/s (1.68x); v1 0.273 → 0.523.** Node suite 326/326 (replay adds ~35-45 s);
  frozen run (`PLATSIM_AI_FREEZE=1`) 154/154. T032-T034 done 4:47 PM EDT: docs, Node 326/326, fast mode 528 passed /
  4 xfailed (`runs/015-evidence/node-suite.log`, `fast.log`). Known flake (not 015): `sim/test/seeds.test.mjs` compares
  raw logs with `|t:|` timestamps and fails when two battles straddle a second (seen once, 325/326; rerun clean).
  T035 full suite passed 2026-11-01 (556 passed, 4 xfailed, 1 h 20 min; see the resume checklist). Remaining: merge on the user's go.
  Traps: `sim_code_hash` changed (checkpoints before 015 will not resume); `uv run platsim extract` after every
  branch switch; never commit or switch while a run is going; the replay fixture is re-recorded only for an
  intended decision change (`node sim/bench.mjs --policy <name> --record sim/test/replay_prof_a.json`).

- **Resume checklist (2026-10-29, end of session).** On `main` at `92187d8`+, everything committed and pushed;
  `data/generated/` built from `main`. Nothing is running; web server stopped. Branches `013-no-single-use-items`
  and `014-damage-boost-items` are merged (kept local + GitHub). Next feature: H4 (FUTURE-FEATURES §0), only when
  the user asks; the user runs the `/speckit-*` stages. Reusable comparison scripts (B1-B5 candidate snapshot,
  equal-levels McNemar) are committed under `specs/014-damage-boost-items/scripts/`; the session's other scratch
  files are copied to `runs/014-evidence/scratchpad/` (git-ignored, local only).
- **Open gap: merge rule (closed 2026-10-30: full suite passed on `main` c751fb2, see above).** README "Merge rule" says the full pytest suite (~2.5 h) and Node pass before every
  merge. 013 and 014 were merged on fast mode + Node only (their specs and the user's plan asked for that); the
  last full suite is still 2026-10-27 (012). The 26 `battle_sim` tests (incl. `test_optimize_small.py`) have not
  run on 013/014 code. Ask the user whether to run the full suite on `main` before H4.
- **State.** `main` (pushed) = pre-007 code plus feature 011 (held-item sources, merged 2026-10-26, `116008a`), feature 012 (fast test mode, merged 2026-10-27, `321cd02`), feature 013 (no single-use held items, merged 2026-10-29, `dd7b8eb`) feature 014 (damage-boost held items, merged 2026-10-29, `b68b794`) feature 015 (exact expectimax2 speedups + `platsim bench`, merged 2026-11-01, `3c77f0e`) and feature 016 (exact damage-path speedups round two, merged 2026-11-01, `b15dbb2`). Before 011: revert commit `b07ed2d`, code identical to pre-007 (`f88cdd0`); 007 spec/plan/tasks as of
  `2fa6059` (before the first `/speckit-implement`; all 007 tasks unchecked). See "Revert to pre-007" at the
  end of this file. Nothing is running; the web server is stopped.
- **Archive.** Branches `007-status-moves-items`, `008-ledger-item-sources`, `009-move-item-classes`,
  `010-variable-power` (local + GitHub). Specs and findings for 008-010 are under `specs/`; evidence under
  `runs/*-evidence/` (git-ignored).
- **History (2026-10-27 to 2026-10-29).** Feature 012 merged to `main` (fast-forward to `321cd02`, user's go). Fast mode:
  `uv run pytest -q -m "not battle_sim"` (~10 min). Next: held items H2 (H1 = 011, merged).
  **H2 revised (user, 2026-10-29):** no single-use held items in the optimizer's options (berries allowed); not Focus Sash. See FUTURE-FEATURES.
  **H2 = feature 013** (branch `013-no-single-use-items`, spec written 2026-10-29; plan written 2026-10-29 with one same-seed team (B2), user's call; implemented 2026-10-29: T001-T020 done, code `18b48f8` pushed; B1-B5 candidates and same-seed B2 identical to `main` apart from code hash and commit; fast mode 516 passed, 4 xfailed; Node 314/314; evidence `runs/013-evidence/`, log `specs/013-no-single-use-items/validation-log.md`. **Merged to `main` 2026-10-29 on the user's go (fast-forward to `dd7b8eb`, pushed).** Next: H3+ (backlog in FUTURE-FEATURES)).
  **H3 = feature 014** (branch `014-damage-boost-items`, spec written 2026-10-29: Expert Belt, Wise Glasses, Muscle Band by hold effect; B2 equal-levels comparison; plan written 2026-10-29, quick budget for B2 (user); implemented 2026-10-29: T001-T019 done, code `681daa9` pushed; B1-B5 candidates differ only by added Expert Belt (351 lists) / Wise Glasses (162); B2 quick: Rotom takes Expert Belt, wall 1198 s vs 1495 s on main; equal levels 0.8195 vs 0.7650, only 356/247, p 1.0e-5 (branch better), mean final level 53.34 vs 53.40; fast mode 525 passed, 4 xfailed; Node 314/314; evidence `runs/014-evidence/`, log `specs/014-damage-boost-items/validation-log.md`. **Merged to `main` 2026-10-29 on the user's go (fast-forward to `b68b794`, pushed).** Next: H4+ (FUTURE-FEATURES)).
- **Stale-docs pass (2026-10-27, on `main`, user's choice "everything now").** README, RUN-STATE history,
  FUTURE-FEATURES, test docstrings, and comment-only edits in `src/` and `sim/` (both code hashes changed:
  `platsim_code_hash` `sha256:16a8d875...`, `sim_code_hash` `sha256:77802319...`; pre-pass checkpoints won't resume).
  Checked: `cli.py` AST identical; `.mjs` diffs comment-only; fast mode 504 passed, 4 xfailed (592 s); Node 314/314.
  The battle set was not rerun (comment and docstring changes only).
  Backlog: `FUTURE-FEATURES.md` (Shift battle style, plain-language output, follow-ups).
- **Tooling (2026-11-02):** Spec Kit project files upgraded to 1.2.6 (`specify self upgrade`, then `specify init --here --force`, `specify integration upgrade claude`, `specify extension update`; `.specify/init-options.json` records 1.2.6; constitution and templates unchanged in content; the assess extension at 1.0.2 is the user's, untracked). `/speckit-taskstoissues` is deprecated upstream.
- **Working rules** (memory): Spec Kit for every change, via `/speckit-implement`; keep features small;
  feature branch merged only after the user's test; push code commits; times in Eastern; `data/generated/`
  must be rebuilt (`uv run platsim extract`) after switching branches.
- **Uncommitted on purpose:** the user's deletion of `.claude/scheduled_tasks.lock`, and untracked Spec Kit
  extension files (`.claude/skills/speckit-assess-*`, `.specify/extensions*`, `.specify/assessments/`) and
  `held_items.md`, which are the user's. `held_items.md` is a 2026-10-14 snapshot: its "Optimizer candidate"
  column predates 013/014 (Expert Belt, Wise Glasses now offered; single-use items excluded) and its header
  names `optimizer/item_classes.py`, which is not on `main` (007 reverted). Untracked, so not backed up by git.

# RUN-STATE: Champion Team Optimizer

## Goal
Optimize six species for the lowest average level after beating Cynthia (first-run Elite Four +
Champion), clear rate ≥ 75% (user-settable), final level gap ≤ 10, pre-Champion single-cartridge
resources only. Spec: `specs/001-champion-team-optimizer/spec.md`.

## Method
- Python (`src/platsim`): decomp extraction, availability ledger, legality, optimizer, stats,
  reports, and the web UI.
- Node (`sim/`): Showdown in-process battles, plus a game layer (decomp trainer-AI interpreter,
  Full Restore, exp/level-up) and the `expectimax2-v1` player.
- Plan: `specs/001-champion-team-optimizer/plan.md`. Tasks: `.../tasks.md`.
- Validation evidence: `.../validation-log.md`.

## Done
- 2026-10-07: spec, plan, tasks, and analysis fixes committed (`4ed6c45`).
- 2026-10-07: Phase 1 setup (T001–T007). See validation-log.
- 2026-10-07: Phase 2a spikes T008–T010; **Checkpoint A reached**. Numbers are in research.md R5/R8.
- 2026-10-08: US2 (evaluate), US1 (optimizer + web; player fixed as expectimax2-v2), US3 (explain), Polish (README, quickstart V1–V9, constitution review).
- 2026-10-07: Phase 2 complete (T011–T057): decomp readers, availability ledger (no National Dex, per the user),
  legality validator, Showdown worker with decomp stats/PP/exp, the decomp trainer AI (default opponent), greedy-v1
  and expectimax2-v1 (52.0% vs 15.8%, p=3.6e-129), pool, Cynthia top-up, divergence ledger, report writers.

## Next
- **All 78 tasks are complete** (2026-10-08). The feature works end to end: extract, validate, evaluate, optimize, explain, serve.
- **Headline result** (2026-10-08, defaults: no egg moves, no trade evolutions): the six reference species qualify at
  average final level **58.23** (start 58/57/57/58/58/59, clear 0.8645). Output in `runs/final-defaults/`. The earlier
  56.10 used egg moves and the old TM counts and is superseded.
- **Optional follow-ups** (see validation-log T077; now tracked in `FUTURE-FEATURES.md`):
  - ~~two stale comments in `sim/`~~ fixed 2026-10-27 in the stale-docs pass (user chose to change the hashes);
  - with `--allow-trade-evolutions`, an NPC-trade pre-evolution (e.g. Gaspar's Haunter) is not offered as a source for
    the trade evolution (Gengar). Allowing it would need the Everstone removed and the NPC OT kept, so the traded-exp boost still applies;
  - ~~`sim/` code hash in provenance~~ done 2026-10-08 (`d52b24d`);
  - fix the "? (unlimited)" item-source text;
  - optimize resume test;
  - cartridge or emulator comparison.

## Traps
- Battle mechanics also live in `res/battle/scripts/**/*.s` subscripts that compare RAW numbers (e.g. resist berries in `subscript_type_resist_berry.s`). Never conclude "not in the decomp" from a name-only grep.
- Showdown applies 3 PP Ups to every move (`sim/pokemon.ts:361`); T034 must reset PP.
- Showdown Taunt blocks the Full Restore pseudo-move; T047 must patch this.
- The session scratchpad disappeared mid-session; `/dev/shm` was used once for throughput output and
  was cleaned up.
- Showdown `npm ci` reports 37 audit vulnerabilities (server-side deps). The sim runs locally and
  offline; not acted on.
- Always pass `--skip-build` if `pokemon-showdown simulate-battle` is ever used; otherwise it
  rebuilds.
- Dex data must be patched before the first `Dex.*.get()` (results are cached).
- `pokeplatinum` has no build dir: read sources (`res/`, `generated/*.txt`), not headers.

# 002 Web UI redesign (started 2026-10-09)

## Goal
Redesign the `platsim serve` page with the specification in `specs/002-webui-redesign/spec.md`:
- run setup on the left and results on the right;
- a short summary, a per-trainer chart and sprite team cards;
- a run picker;
- progress with an ETA and Cancel.

Reports must stay byte-identical (FR-030).

## Method
The plan is `specs/002-webui-redesign/plan.md` and the task list is `tasks.md` (T001–T037).
Tests are written before the code. Each web job runs in a spawned child process with its own
process group, so Cancel can stop it and its Node workers within 10 s. Sprites come from the
decomp PNGs, with transparency added when they are served. The constitution was amended to v1.1.0
(Principle IV: report files vs. views).

## Done
- 2026-10-09: spec, plan and tasks written, plus 5 analyze passes (the last had no critical or high findings).
- 2026-10-09: T001: the `playwright` dev dependency and the `browser` marker were added.
- 2026-10-09: T002–T005 (Phase 1 and 2): baseline recorded (8 passed, report hashes in validation-log), fixture `tests/fixtures/web_final_defaults/` created, test helpers split, job state extended. The web tests still give 8 passed.
- 2026-10-09: US1 + US2 (T006–T019): result view, sprites, two-column page, budget, seed tooltip. 11 + 9 tests pass, and screenshots were checked at 1920 and 360 px.
- 2026-10-09: US3 (T020–T029): eta.py, job_process.py (spawn + setsid + parent-death guard), cancel endpoint, shutdown hook. Cancel, shutdown (SIGINT 0.2 s, SIGKILL 0.1 s) and child-vs-in-process determinism (byte-identical) all pass.

- 2026-10-09: US4 (T030–T031), browser walkthrough (T032), report hashes unchanged (T034).
- 2026-10-09: T033 full suite: 381 passed, 2 deselected in 2:27:51; browser 2 passed. FR/SC map in validation-log.
- 2026-10-09: T035 real quick jobs via `platsim serve`: cancel of a running job took 0.2 s with all 16 worker pids gone; job B (`runs/job-20261009T193751Z-1fdb5e`) is byte-identical to the CLI result.json (cmp exit 0). The status line was stale after a finish; fixed and covered by a new browser test (3 passed).
- 2026-10-10: /speckit-converge found 4 gaps, now fixed (T038–T041): control-name check, full "obtained from" text, ability-tie label for more than two abilities, empty-runs test. Browser 4 passed, web 21 passed.
- 2026-10-09: T036 README, T037. 002 is complete and committed on branch `002-webui-redesign`, not merged.

## 002 handoff (written 2026-10-10; resolved 2026-10-11: tested, then merged into main with 003)
- **State:** all 41 tasks (T001–T041) are done and committed on branch `002-webui-redesign`.
  - `c872971` is the redesign; `25b41b1` has the converge fixes; a later docs commit refreshes stale docs.
  - `main` is still at `f55e5d8`, so the branch is a fast-forward of main. There was no git
    remote then (origin on GitHub was added later).
- (Historical.) The user tested and gave the go-ahead; main was fast-forwarded on 2026-10-11 (see the 003 section).
- **To test:**
  - `git switch 002-webui-redesign`, then `uv run platsim serve`, then open http://127.0.0.1:8000.
  - The search returns 503 for about 35 s while the ledger builds.
  - Each web job adds about 35 s at its start (the child rebuilds the ledger).
  - Stop with Ctrl-C. Shutdown stops a running job and records it as failed ("server stopped while running").
- **Web jobs in `runs/`** (the picker lists only these; CLI runs like `final-defaults` are not listed):
  - `job-20261008T115114Z-feb186`: the T076 quick job, from before 002;
  - `job-20261008T235244Z-2d8f18`: a standard job, qualified;
  - `job-20261009T193750Z-a1822a`: the T035 throwaway (6× Garchomp), cancelled;
  - `job-20261009T193751Z-1fdb5e`: the T035 reference quick job, not qualified (quick never qualifies),
    byte-identical to the CLI.
- **Things the user may notice (by design, or open questions rather than spec defects):**
  - The status line keeps its last message (e.g. "Run cancelled") while an older run is picked.
  - (Resolved: 0.2.0 since 003.) The version always read "platsim 0.1.0" until `pyproject` was bumped (R5). Runs from before
    002 say "platsim version not recorded".
  - The ETA is rough. Confirm-stage time on standard varied 1.3k–11.4k s (R2).
  - (Resolved in 003: the page cleans requirement ids from recorded text.) The final-defaults warning text contains "(FR-019)". That is feature 001's requirement id,
    and it comes from `result.json`, not the page.
  - Cards are taller because the full "obtained from" text now wraps (T039).
- **After user testing:**
  - Fix any findings on the branch.
  - Run the web subset + browser tests (about 2 min): `uv run pytest -q tests/integration/test_web*.py`
    and `uv run pytest -q -m browser tests/browser/`.
  - Merge only on the user's go-ahead (`git switch main && git merge --ff-only 002-webui-redesign`).
- **Not in any commit, on purpose** (not part of 002; leave them alone unless the user asks):
  - `.claude/skills/speckit-assess-*`
  - `.specify/extensions.yml`, `.specify/extensions/`, `.specify/assessments/`
  - the deleted `.claude/scheduled_tasks.lock`
- **Lost with the old session's scratchpad** (results already in
  `specs/002-webui-redesign/validation-log.md`):
  - the screenshots;
  - the CLI comparison output (sha256 `d71fbb32…` is recorded);
  - the Playwright driver for quickstart V7. To redo V7, follow quickstart V7 by hand, or rewrite
    the driver: serve, then submit A and B via the page, `pgrep -f sim/worker.mjs`, click
    `#progress button.danger`, poll `/api/jobs/<id>`.

## Traps
- Any edit under `src/platsim/web/*.py` changes `platsim_code_hash`. An unfinished `state.json`
  written before such an edit refuses to resume without `--force-new` (research R8). (As of 2026-10-10 all
  five `runs/*/state.json` files had finished; there are 9 on 2026-10-27, not rechecked.)
- A web job runs in its own session (`setsid`), so Ctrl-C on the server no longer reaches it.
  The shutdown hook and the parent-death guard (T026/T027) must be in place, or the job keeps
  running after the server stops (analysis U1).
- Bump `pyproject.toml` with each feature, or the page's version label doesn't change between runs (R5). It was 0.2.0 at 003 and is 0.3.0 since 004; 005-012 did not bump it.
- `/proc/<pid>/task/<pid>/children` doesn't exist on this kernel; use `pgrep -P` to find child processes.
- The id `results` is already used by the species list (`index.html`), so the new right column
  is `#results-col`.

# 003 Web UI refinements (started 2026-10-11)
- Source: `webui_changes.md`, removed after the merge; see `git show 24df0df:webui_changes.md` (the user's notes from testing 002). Spec: `specs/003-webui-refinements/spec.md`,
  with both clarifications answered. `.specify/feature.json` pointed at 003 then.
- No separate branch was made: 003 was built on `002-webui-redesign` (the user's choice) and merged with it.
- It reverses 001's Munchlax exclusion (`ledger.EXCLUDED_SPECIES`). Leftovers is allowed only when Munchlax or
  Snorlax is on the team.
- 2026-10-11: spec clarified (post-game pokemon and post-game items are separate rules; reports carry the new
  source text; one post-game Leftovers counts with post-game items on; earliest location = badge gates).
- 2026-10-11: plan written: plan.md, research.md R1–R14, data-model, contracts, quickstart. It stays on branch
  002 (the user's choice).
- 2026-10-11: tasks.md written (T001–T062).
- 2026-10-11: /speckit-analyze found 1 critical, 3 high, 5 medium and 6 low issues. All 15 were fixed on the user's
  go-ahead:
  - constitution amended to v1.2.0 (Principle III: explicit, off-by-default rules may widen the output);
  - added T002a (constitution check) and T042a (re-render the stored web runs; originals untouched). As built,
    the new runs use normal job ids, not `-r003` folders (see validation-log);
  - FR-018 now guarantees unchanged sets and battle numbers, not "nothing else changes";
  - honey-tree pokemon (Aipom, Burmy, Cherubi, Combee, Heracross) are available today only as a level-1
    Day Care egg; checked live, research R5 corrected;
  - story ranks go into `data/generated/story_rank.json`;
  - the synthetic source kind is `outside_platinum`.
- 2026-10-11: /speckit-implement started. Done so far:
  - T001–T002a: baseline in `specs/003-webui-refinements/baseline/` and the validation log;
  - Phase 2 (display_text, a catalogue per options value);
  - US1 (wording, always-listed excluded pokemon, trade tooltip). Web 56 passed, browser 4 passed.
  - A background agent is building story_rank (T033/T038/T039).
- 2026-10-11: US2 done: rules, Munchlax/Leftovers, unreachable maps, Frontier exchange, data regenerated. Story rank
  done by an agent (31 passed, 4 xfailed with decomp evidence).
- 2026-10-11: US3, US4 and US5 done. T001–T057 and T061 are done.
  - Three stored web runs were re-rendered: *-75665e, *-c86e64, *-0c1874.
  - The version is 0.2.0.
- 2026-10-11: T059 full suite: 448 passed, 1 failed, 4 xfailed (2 h 22 min). The failure was a stale assertion in
  `test_evaluate.py::test_determinism_fast` (expected 2 legality keys, reports now carry 5). Fixed; rerun 1 passed.
  Browser 4 passed. Coverage table in `specs/003-webui-refinements/validation-log.md`. T058, T059, T061 marked.
- 2026-10-11: T060 passed. The web job `runs/job-20261011T222457Z-c4aa1b` and the CLI run (seed t058, quick)
  give byte-identical result.json (`cmp` exit 0, sha256 b665cfa9…). It has five legality keys and platsim 0.2.0,
  and every T001 baseline hash is OK. T001–T062 are all done.
- 2026-10-11: user follow-up: "Pokémon" spelling in all page text, and the double box on trainer hover (SVG
  <title> native tooltip) removed. Web 35 passed, browser 4 passed; server on :8000 restarted with the change.
- 2026-10-11: committed as 24df0df on 002-webui-redesign; main fast-forwarded to it on the user's go-ahead
  (f55e5d8..24df0df, includes the 002 commits). Not pushed.
- Open for the user: story rank is per map. Route 218 and Ravaged Path rank 0 by their early edge, though their
  grass is later.
- Traps found in research (all fixed in 003 unless noted; kept for the reasoning):
  - Honey-tree entries had level=None, so movesources skipped them as wild sources and named a level-1 Day Care
    egg instead (corrected R5, analysis H3). Fixed: levels 5–15 are parsed from the decomp.
  - `Ledger.species_sources` and `breed_mothers` caches were not keyed on options (R2). Fixed: keyed on options.
  - POST also covered maps that are never reachable (UNUSED_*, condominium) (R3). Fixed: `Classified.unreachable`.
  - Encounter rates were lost in `_merge_wild` (R8). Fixed: `rate_percent` is summed.
  - `mapgraph.py` treats sea water as land, so its hop counts are useless for story order (R9). Still true; story order
    comes from `story_rank.py`, which has its own Surf- and badge-aware graph. Don't use mapgraph hops for it.
  - The Battle Frontier BP exchange (`scrcmd.c` `ScrCmd_PokeMartFrontier`) was not extracted, so TM04, TM08, TM61
    and TM73 looked as if they had no source at all (R3). Fixed: `frontier_exchange_entries` (41 items, post-game).
  - Wild Gabite is only on Victory Road, but Gible is in Wayward Cave B1F (17–20, pre-Champion). The earliest
    location wins across evolution stages (user, 2026-10-11), so Garchomp is named from Gible.

## 004 breeding and fossil choices (started 2026-10-13)
- **Branch**: `004-breeding-source-limits`. Nothing is committed yet. The spec, plan, research,
  data-model, contracts and quickstart are in `specs/004-breeding-source-limits/`.
- **Status** (2026-10-13): all 36 tasks are done. The full suite gave `478 passed, 4 xfailed`
  (2:27:46, exit 0). Committed on `004-breeding-source-limits` (`efbb110`). **Merged into `main`**
  by fast-forward on 2026-10-13, at the user's request.
- **How to test by hand**:
  - Run `uv run platsim serve` on this branch. Restart any old server first, because it runs
    the old code.
  - Then try these teams:
    - Torterra + Infernape + 4 others → refused ("only one starter").
    - Infernape + Monferno → accepted.
    - Rampardos + Bastiodon → refused (Trainer ID).
  - "Obtained from" for a bred member names the parent's source.
- **Not committed on purpose** (they predate 004 and are unrelated):
  - the `.claude/scheduled_tasks.lock` deletion;
  - `.claude/skills/speckit-assess-*`;
  - `.specify/assessments/`, `.specify/extensions*`.
- **Lost with the session scratchpad**: the probe scripts and the HM knockout scripts. The
  method for the HM answer: patch `story_rank.move_stage`, then flood per badge stage seeded
  at the Pokémon Centers already reached.
- **Done**:
  - (group, choice) on entries and options;
  - starter lines limited to one per team (validator, optimizer, web 422);
  - fossils grouped by Trainer ID parity, with revivals unlimited and each using up a fossil;
  - breeding requires a compatible father (`compatible_father`) and a mother that can be female
    (`female_possible`, the game's gender formula);
  - breed text names the parent's source;
  - the engine team count is 55,192,424,630 (a test);
  - the 188 allowed species and 98 final forms are unchanged (a test);
  - version 0.3.0, and the README is updated.
- **Defect** (observed 2026-10-13): Day-Care breed options have no `exclusive_group`. As a
  result, Torterra (gift) + Infernape (bred) is accepted, and so is any mix of starter lines.
  Fossil revivals ignore the Trainer ID parity (`mining.c:647-648`) and are capped at one copy.
- **Target**: species-only teams of six distinct species go from 56,574,476,596 to
  55,192,424,630 (starter rule alone: 55,379,676,751). Two closed forms agree.
- **Scratch scripts** (lost with the session scratchpad):
  - the allowed-list generator, which produced `allowed_pokemon.md`;
  - the team counter;
  - the breed probes.

  The method is written in research R9.
- **Traps**:
  - Breeding from one female is legal for one-time parents (Eevee, Riolu, Togepi, Drifloon,
    Spiritomb). Do not remove those breed sources.
  - Run probe scripts with `python -u`, or the output buffers and looks hung.
  - `allowed_pokemon.md` at the repo root was generated on 2026-10-13 and is committed with 004.
    It is the reference for `test_allowed_final_forms` and must not change under 004.
  - Each story_rank stage floods from Twinleaf. To test whether an HM is still needed late, seed
    at the Pokémon Centers already reached, not at every door of a town; every door also includes
    doors behind obstacles.

## 005 second-game option (started 2026-10-13)
- **Branch**: `005-second-game-option`, from `main` at `dccb3a4`. Nothing is committed yet. The
  spec, plan, research, data-model, contract and quickstart are in `specs/005-second-game-option/`.
- **Goal**: rename `allow_unobtainable_pokemon` to "Allow Pokémon unobtainable in one Platinum
  game". With it on, lift the 004 starter and fossil one-choice rules, and label later members
  "(from a second Platinum game, allowed by rule)".
- **Status** (2026-10-14): all 19 tasks are done. The full suite gave `490 passed, 4 xfailed`
  (2:27:23, exit 0). Committed on `005-second-game-option` (`d8f90e9`). **Merged into `main`** by
  fast-forward on 2026-10-14, at the user's request.
- **How to test by hand**: run `uv run platsim serve` on this branch. Then:
  - check "Allow Pokémon unobtainable in one Platinum game" and run Torterra + Infernape;
    expect it to be accepted, with the later member's "Obtained from" ending "(from a second
    Platinum game, allowed by rule)";
  - uncheck it; expect a 422 "only one starter".
- **Not committed** (unrelated, as before): the `.claude/scheduled_tasks.lock` deletion,
  `speckit-assess-*`, `.specify/extensions*` and `hm_requirements.md`. The last one goes with
  006.
- **Targets**: with the option on, 1,174,080,931,485 = C(310,6) teams (it was 1,163,212,171,902).
  With it off, 55,192,424,630, unchanged.
- **Trap**: a first attempt edited code directly without speckit. The user stopped it and every
  edit was reverted (the 004 branch was reset to `efbb110`).


## 006 required HMs (started 2026-10-13)
- **Where**: git worktree `../platinum_sim-006`, branch `006-required-hms`, from `main` at
  `dccb3a4`. `pokeplatinum` and `pokemon-showdown` are symlinks to the main checkout (excluded in
  `.git/info/exclude`).
  - `data/generated/` and `.venv` don't exist here yet. Run `uv sync` and `uv run platsim extract`
    before any test.
- **Why a worktree**: the 005 full suite was running in the main checkout.
- **Status** (2026-10-14): all 28 tasks are done. The full suite gave 488 passed and 2 failed.
  One failure was a test fix (summary keys). The other was environmental (no `runs/` in the
  worktree); both pass on rerun, see `validation-log.md`. A quick end-to-end optimize with Surf and
  Waterfall required passed, and its result validates. After the user's testing (label and 4x2
  layout fixes, T029-T031), `main` was merged in (`bf28dc4`; full suite 502 passed, plus the known
  worktree-only ETA failure, which passes against the real runs). **Merged into `main`** by
  fast-forward on 2026-10-14.
- **How to test by hand**:
  - From the worktree, run `uv run platsim serve --port 8001`; the main checkout serves 005 on
    8000.
  - Step 3 has 8 HM toggles. Check Fly with Garchomp ×6 → expect a 422 "No team member can learn
    Fly".
  - Check Surf with a team that can learn it → the result carries Surf, and the summary shows
    "Required HMs: Surf".
- **Merge note**: 005 (`d8f90e9`) and 006 both branch from `main` `dccb3a4`. Both touch
  `index.html`, `app.js`, `cli.py`, `movesources.py`, `validator.py`, `resources.py`, `README.md`
  and the test files; expect small conflicts. Merge 005 first, then rebase or merge 006 and rerun
  the suite.
- **Includes** `hm_requirements.md` (linked from the README).
- **Design**: required HMs are placed inside `resources.realize`, replacing the cheapest attack slot; a filter is not enough, because Defog never enters the move pool and 4 rewrite paths can drop an HM.
- **User decisions**:
  - A required HM must be in a final moveset, not merely learnable.
  - The web gets a new step 3 with eight toggles, all off by default.
  - A required HM that no team member can learn is refused before the run.

## 007 status moves and held items (started 2026-10-14)

- **Goal.** Offer status moves, variable-power attacks and every useful held item. Judge them with expectimax2-v3. Add the Route 221, Pastoria and Amity Square item sources. Constitution v1.4.0 Principle VI applies: build an expensive reference first, then accept cheaper versions against it.
- **Branch.** `007-status-moves-items`, worked in the main checkout and pushed (latest code commit `4dccb8d`). Never merged; archive only since the revert of 2026-10-20.
- **Split (user, 2026-10-16).** 007 ships what is built, with the alternatives stage **off by default** (`--candidates off|reference`). **Feature 008** (not yet specified; renumbered 2026-10-19, now `FUTURE-FEATURES.md` item 2) takes: the reference benchmark (T066, T066b, T067), the prefilter (T068, T069), FR-017 step 2, SC-002, SC-006 and the FR-019 checks. Recorded in spec Clarifications "Session 2026-10-16" and the contract.
- **Hours.** One-time budget raised to about 110 h (user 2026-10-16), carried over to 008. Used: 32.2 h (validation-log hours table, including the 6.7 h stopped B4 reference run). Smoke tests are outside the budget.
- **Done:** T001-T065 (except those moved to 008), T070-T071, T075-T080. Evidence in `specs/007-status-moves-items/validation-log.md`.
  - Stats fix (T075/T076): the stopped B4 reference run showed selection bias (finalists tested on the seeds that selected them: Blissey stall 91.5% vs 79.5% there, 82% vs 77.5%, p 0.31, on fresh seeds). Finalists now use a fresh seed block `<seed>|alternatives-final|<slot>`, 800 paired runs per arm (qualifying budget), Holm; no confirm block; per-seed `screening_bits` kept in state.json for 008's offline prefilter comparison.
- **Done 2026-10-16:** T072 (full suite; one stale web test fixed), T073 (SC-005, both modes), T074 (summary in the validation log). Every 007 task is done except the five moved to 008.
- **Saved for the reboot (2026-10-17).** Scratchpad evidence copied to `runs/007-evidence/` (git-ignored; README.txt inside): T063 per-seed player comparison JSON, T067 log, T073 pair, scripts (t063.py, t067.py, positions.mjs, speed.py, ...), suite logs. The stopped T067 run state is in `runs/bench-007-reference/B4` (old design, not resumable). Baselines: `runs/bench-007-baseline/`.
- **Hands-on testing found a regression (2026-10-19).** The user's B2 run: 86.5 min (time OK), but avg final level 55.27 vs 53.49 before 007. Paired check: the player is not the cause (v3 >= v2); the 007 team's movesets are worse (4 of 6 changes add Return/Grass Knot/Hidden Power, dropping coverage). Evidence in the validation log and `runs/007-evidence/b2cmp/`. 007 is not merged as is; the user is considering re-slicing it onto main (`FUTURE-FEATURES.md` item 1).
- **(Historical; superseded by the revert of 2026-10-20, see "Revert to pre-007".)** **Next** at the time: the user's hands-on testing (restart `uv run platsim serve` from this branch on request). Not measured yet: a standard-budget off-mode run time against the T005 baseline (the user's 2.0× cap); the user's standard test run measures it. Merge only after the user's testing. Then propose `/speckit-specify` for 008, split small (memory `feature-size-limits`).
- **Traps:**
  - Don't `git commit -a`: the user's uncommitted deletion of `.claude/scheduled_tasks.lock` must stay out of commits.
  - Any `sim/*.mjs` edit changes the code hash, so old checkpoints won't resume.
  - The golden v1/v2 test takes about 5 min.
  - On Node 22 use `node --test sim/test/*.test.mjs` (a directory argument exits at once).
  - The Pickup ability is a known unmodelled source, out of scope.
  - Never wait on a run with `pgrep -f <name>` from a shell whose own command line contains `<name>`: it matches itself and waits forever. This lost 3 h on 2026-10-15 (the T063 B4/B5 queue). Wait on the PID instead.
  - The reference player (v3-ref) is not uniformly better than the cheap ones (worse than v2 on B4, p 0.03); don't treat it as ground truth without per-team checks.

## 008 ledger item sources — re-slice 1 of 007 (started 2026-10-19)

- **Why.** The user's B2 test of 007 found a regression (worse movesets); 007 is not merged as one piece. It lands on `main` as small slices, each tested against `main` (`FUTURE-FEATURES.md` item 1).
- **Branch.** `008-ledger-item-sources` from `main` `f88cdd0`, main checkout. The web server is stopped.
- **Done (2026-10-19).** Spec, plan, tasks; constitution v1.4.0 brought over (`7deb5d9`). T001-T009: `a8b529b` applied byte-identically (src/tests only); counts 66/37/55 → 74/40/44 (11 items, all from Route 221 / Pastoria); 114 focused tests pass; held-item candidates for B1-B5 identical; same-seed quick B2 run identical except the two provenance hashes. Evidence: `specs/008-ledger-item-sources/validation-log.md`, `runs/008-evidence/`.
- **Finding.** The same script reading also adds Amity (9 non-held berries), Route 208 house, News Press and Flower Shop entries; none changes a held item's availability.
- **Merged 2026-10-19, reverted on `main` 2026-10-20** (redone from scratch as 011). Merged after the user's test (`explain` of Focus Sash, Occa, Belue): `main` = `de102fa` (fast-forward). Full suite 509 passed, node 314.
- **Traps.** `data/generated/` is shared between branches: rebuild with `uv run platsim extract` after every checkout. `pkill -f "platsim serve"` from a shell whose command line contains that text kills the shell itself (exit 144); stop the server by PID.

## 009 move and item classification — re-slice 2 of 007 (started 2026-10-19)

- **Branch.** `009-move-item-classes` from `main` `de102fa`. Brings 007 commit `9e1f065` (src/tests only, byte-identical): `move_classes.py`, `item_classes.py`, their tests, `MemberSpec.adopted` and HM-placement tiers, small refactors. Groundwork; no behaviour change.
- **Done.** Spec, plan, tasks. T001-T009: 114 classification tests + 13 HM tests pass; B1-B5 candidates identical (93 entries); HM placement identical (7,440 cases, 2,301 replacing a move); same-seed quick B2 identical except the code hash. Evidence `specs/009-move-item-classes/validation-log.md`, `runs/009-evidence/`.
- **Merged 2026-10-19, reverted on `main` 2026-10-20** (`main` was `27d51b0`, fast-forward). Full suite 627 passed, node 314.
- **Note.** The first version of `move_classes.py` reads the player's MODELLED table, which `main` does not have yet; it returns `{}` and nothing calls it until the player slice.

## 010 variable-power attacks without regression — re-slice 3 of 007 (started 2026-10-19)

- **Branch.** `010-variable-power` from `main` `27d51b0`; code commit `a0e90a9` (pushed).
- **Cause of the 007 B2 regression (research R3-R4, paired 2,000 runs):** Return and Grass Knot are fine in battle; Infernape losing Close Combat costs ~10 points. 007 produced a Close-Combat-less candidate set and the greedy screen (scores variable-power moves as 0) picked it.
- **Fix (user: A + B):** greedy-v2 screen (variable power at real power; greedy-v1 byte-identical) and an additive pool. Offered: Return, Grass Knot, Low Kick, Gyro Ball. Not offered: Hidden Power (user: IVs are a uniform 15), Magnitude / Wring Out / Crush Grip / Punishment (no player computes their power; 007 offered them anyway).
- **Ran (2026-10-19 9:34 PM - 2026-10-20 7:28 AM EDT), finished.** `runs/010-evidence/accept_chain.sh`: standard B4, B5, B3, B1, B2 (seed bench-007, same commands as the baseline) into `runs/bench-010/<B>`, then `accept_pair.py` (each final team vs `runs/bench-007-baseline/<B>`, 2,000 paired, expectimax2-v2). Progress: `runs/010-evidence/accept_chain.log`. About 10-12 h.
- **Outcome.** All five qualified within 1.10x baseline time at equal or lower average final level; at equal levels B1, B3, B5 better, B4 equal, **B2 worse** (−7 points). Diagnosis: candidate-list displacement (each member keeps 3 sets; variable-power sets pushed out sets `main` offered). A fix C (additive candidate lists) was drafted outside Spec Kit, then reverted (memory `speckit-for-every-change`). Stopped by the user 2026-10-20. Details: `specs/010-variable-power/validation-log.md`.
- **Note.** The known-bad Infernape set (Focus Blast instead of Close Combat) is still a candidate (diversity rule); the quick smoke run's screen ranked it second. The acceptance decides.

## Revert to pre-007 (user, 2026-10-20)

- **What.** One commit on `main` sets every tracked file to the tree of `2fa6059` (the last 007 commit before the first `/speckit-implement`, `70e3471`): code identical to `f88cdd0` (pre-007), plus the 007 spec, plan, tasks, research, contracts, quickstart and constitution v1.4.0. Kept on top (user): `FUTURE-FEATURES.md`, this file's 007-010 history, and `specs/008-*`, `specs/009-*`, `specs/010-*`. No force-push; history intact.
- **Undone on `main`:** slices 1 (008 ledger item sources) and 2 (009 move and item classification). Slice 3 (010) was never merged.
- **Archive.** Branches `007-status-moves-items`, `008-ledger-item-sources`, `009-move-item-classes`, `010-variable-power` kept locally and on GitHub. Evidence in `runs/007-evidence/`, `runs/008-evidence/`, `runs/009-evidence/`, `runs/010-evidence/`, `runs/bench-010/` (git-ignored). Fix C draft and analysis scripts: `runs/010-evidence/scripts/` (README.txt inside).
- **After the revert.** `data/generated/` must be rebuilt (`uv run platsim extract`): the ledger code went back to pre-008. The 007 tasks in `specs/007-status-moves-items/tasks.md` are all unchecked again (as at `2fa6059`).
- **Then (2026-10-20).** The user decided: held items redone in small slices (011 = H1, merged), then 012; see START HERE. Lessons on record: keep features small (memory `feature-size-limits`); every change, including a fix found during acceptance, goes through Spec Kit, and tasks run via `/speckit-implement` (memory `speckit-for-every-change`); the acceptance rule must compare teams at equal levels (010 spec, Session 2026-10-20).


## 011 held-item sources — held items slice H1 (started 2026-10-26)

- **Plan (user, 2026-10-26).** Redo the held-item work in small, separately testable features, held items first. Proposed slices: H1 ledger sources (this); H2 offer items the player already models (Focus Sash, Life Orb if obtainable); H3+ one item group per feature with the player learning it. Items tied to status moves (Light Clay, weather rocks, Chesto) wait for the status-move work.
- **Branch.** `011-held-item-sources` from `main` `73af068`, main checkout. Spec: `specs/011-held-item-sources/spec.md` (3 stories, 9 FRs). Prior art: `a8b529b` / `specs/008-ledger-item-sources/`; this time the explain output must carry no internal labels (FR-007).
- **Merged (2026-10-26).** T001-T025 done; code `0fb05fc`, `6d56b01`, `c81bb5b` pushed. Held-item counts 66/37/55 -> 74/40/44; B1-B5 candidates and same-seed B2 identical apart from provenance. Amity partner note dropped (user). Full suite: 517 passed, 4 xfailed, node 314/314; the 1 failure (web process determinism) came from a commit made mid-run, passes alone. **User tested (explain focus_sash, occa_berry, belue_berry) and merged to `main` 2026-10-26 (fast-forward to `116008a`).** Next after it: 012 (fast test mode, user's choice), then H2. Trap: never commit while the full suite runs (repo_commit is cached per process). Evidence `runs/011-evidence/`, log `specs/011-held-item-sources/validation-log.md`.

## 012 fast test mode without the battle simulations (started 2026-10-26)

- **Goal.** `uv run pytest -m "not battle_sim"` runs every test that does not start the battle worker
  (`node sim/worker.mjs`), in at most 30 min (user); the full suite + Node suite stay the merge gate. User: take extra
  care that the split is correct.
- **Branch.** `012-fast-test-mode` from `main` (main checkout). Docs: `specs/012-fast-test-mode/` (spec with
  Clarifications, plan, research R1-R8, data-model, contracts/test-modes.md, quickstart, tasks T001-T018).
- **State (2026-10-27, built).** All tasks T001-T018 done, pushed. Fast mode: 504 passed, 4 xfailed, 26 deselected
  in 600 s. Full gate on `39fb40e`: pytest `530 passed, 4 xfailed` in 8,886 s; Node 314/314; split: 177 worker starts,
  26 marked reached it, 0 under / 0 outside / 0 over. Code hashes identical to main (the `pyproject.toml` marker
  line was removed because `platsim_code_hash` covers `pyproject.toml`; the plugin registers the marker).
  Hands-on checks run 2026-10-27 at the user's request (fast mode 623 s; unmarked start caught). **User approved; merged to `main` 2026-10-27 (fast-forward to `321cd02`).**
- **Method (plan).** A stand-in `node` (`tests/node_shim/node`) first on `PATH` logs every start of `sim/worker.mjs`
  with the current test and fixture (`<baseid>::<name>`), then `exec`s the real node; plugin `tests/_battle_split.py`
  fails unmarked starts (teardown `ERROR`), shared-fixture misses, starts outside a test, and over-marked tests
  (session end). Checked 2026-10-26: the `PATH` stand-in catches `Popen(env=...)` and `spawn`-child starts.
- **Traps.** Any edit to `pyproject.toml` changes `platsim_code_hash`. Two module fixtures are both named `pool` (`test_champion_topup.py:49`, `test_ability_screen.py:23`):
  match fixtures by location + name. The guard test's inner pytest runs need `--basetemp` (else `/tmp`). Never
  commit while a full run is going.
