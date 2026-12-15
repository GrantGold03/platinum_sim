# Architecture

How `platsim` is put together: the pieces, how one `platsim optimize` run flows through them, the invariants the project
depends on and where each is enforced, and the recipes for the changes this project keeps making. Written 2026-12-08
from a read of `main` after feature 043; updated for 044a the same day and for 045 on 2026-12-09.

This file names files and functions, not line numbers, so it stays true across edits. It carries no test counts, timings
or "next" lines: those live in `README.md` (counts, timings, the feature record), `RUN-STATE.md` (state and next) and
`FUTURE-FEATURES.md` (the owner's order). Principles are in `.specify/memory/constitution.md`.

## 1. The pieces

| Layer | Where | What it does |
|---|---|---|
| Game data | `src/platsim/decomp/*`, `src/platsim/extract.py` | Reads `pokeplatinum/` at the pinned commit; `platsim extract` writes `data/generated/*.json` (gitignored, reproducible) and `manifest.json` (pins and a sha256 per file). Every fact carries a `path:line` into the decomp (`decomp/_util.py`). |
| Availability | `src/platsim/availability/` (`ledger.py`, `sources.py`, `gates.py`, `mapgraph.py`, `story_rank.py`) | What a player can obtain before the first Champion win: map reachability (strict; warp-on-wall), story gates (scripts explored with and without the game-completed flag), copy counts (one-time flags counted once, daily gifts, shops, HMs unlimited). `build_ledger()` is cached per process and rebuilt from the decomp (about 35 s); `Ledger.with_options()` gives the view for the five off-by-default rule flags (`legality/models.py` `LegalityOptions`; the phase filter is `Ledger.admits`). |
| Legality | `src/platsim/legality/movesources.py`, `validator.py` | `movesources.sources()` lists every legal source of a move for a species, level and source option; `validate()` is the independent validator (team-wide copies, one-of-a-kind sources, level gap, required HMs). It never imports `platsim.optimizer`. |
| Battle worker (Node) | `sim/worker.mjs`, `sim/gauntlet.mjs`, `sim/team.mjs`, `sim/gamedata.mjs`, `sim/exp.mjs`, `sim/item_patches.mjs` | One process; NDJSON over stdin/stdout (`hello`, `gauntlet`). Showdown's gen4 engine in process, never edited: the decomp data and the ledger's corrections are patched into the Dex before the first lookup (`prepareDex`); stats, PP (no PP Ups) and exp/level-up follow the decomp. `runGauntlet` plays Aaron, Bertha, Flint, Lucian, Cynthia; HP and status heal between battles, PP carries over; anything but a win is a loss. Set or Shift battle style. |
| Trainer AI (Node) | `sim/ai/` (`parse.mjs`, `interp.mjs`, `cmds/*`, `adapter.mjs`, `opponent.mjs`, `choose.mjs`, `switch.mjs`, `patches.mjs`; `INTERFACE.md`, `OPCODES.md`) | Interprets the decomp's `trainer_ai/script.s` against the Showdown state, with its own copy of the game's RNG. Full Restore is a patched pseudo-move. Per-decision memos (`beginDecision()` clears them); `PLATSIM_AI_CHECK=1` recomputes every memo and throws on a difference. |
| Player policies (Node) | `sim/policy/greedy.mjs`, `sim/policy/expectimax2.mjs` | `greedy-v1` (expected damage, never switches) screens; `expectimax2-v4` (the default) plays every reported number. Expectimax2 is a two-ply search that samples the real trainer AI on a shadow battle for the opponent's replies; v1, v2, v4 and v5 differ only in their option objects (`V2_OPTS`, `V4_OPTS`, `V5_OPTS`; 050: `expectimax2-v5` = v4 + `kPly2` 2 + `hitClear` + `horizon` 1, seeded from `expectimax2-v4` so it equals that candidate, a named player while v4 stays the default). v5 retune knobs are measured as candidate keys on `expectimax2-v4?...` (046: `hitClear`, the move-hit record cleared after every action in `resolveTurn`'s mover loop; 047: `horizon`, `leafValue` scores a copy rolled through H `endOfTurn` steps; 048: `horizonAttack`, each step also applies both actives' best expected damage; 049: `matchW`, `leafValue` scores a copy after `replaceFainted` plus a weighted, clamped damage race of the actives; all off in v4). `PLATSIM_X2_CHECK=1` checks the player's memos. |
| Python battle side | `src/platsim/sim/pool.py`, `seeds.py`, `champion.py`; `src/platsim/evaluate.py`, `sampling.py` | `WorkerPool` starts one worker per CPU, checks every `hello` agrees (commits, code hash, policies), returns results in request order. `evaluate_team` runs full gauntlets (or the adaptive Elite Four sampling), extends to the preset's interval target and the borderline cap, tops up Cynthia, and names loss causes. |
| Statistics | `src/platsim/stats.py`, `src/platsim/budget.py` | Wilson intervals; McNemar exact (two-sided, exact arithmetic) for every paired comparison; the presets quick / standard / thorough. |
| Divergence ledger | `src/platsim/divergence/compare.py`, `mechanics.py`; `data/divergences.json` | Every Showdown-vs-game difference, each corrected (patched at worker start, or by the game layer in `sim/`) or accepted with its impact. Data diffs are computed; mechanics entries are hand-written in `mechanics.py`; `platsim divergences` regenerates the file, `--check` fails on any change or unresolved entry. |
| Optimizer | `src/platsim/optimizer/` (`api.py`, `run.py`, `candidates.py`, `allocation.py`, `resources.py`, `abilities.py`, `screen.py`, `levels.py`, `pairing.py`) | Below. |
| Reports | `src/platsim/report/` | `write_all`: `result.json` (everything, provenance included), `result.xlsx`, `result.csv`, `team.txt`. `report --rerender` re-renders source texts and re-runs the validator without re-running battles. |
| Web UI | `src/platsim/web/` | FastAPI on 127.0.0.1; one FIFO job at a time, each in its own spawned process group (cancel kills the group); the job calls `optimizer.api.run_optimization` with the optimizer's defaults apart from the request's species, budget, seed, threshold, rule flags and required HMs. |
| CLI | `src/platsim/cli.py` | `extract`, `divergences`, `validate`, `evaluate`, `optimize`, `explain`, `serve`, `report --rerender`, `bench`. |

## 2. One `platsim optimize` run

`cli.py` builds an `OptimizeRequest` (`optimizer/api.py`), and `optimizer/run.py` `run_optimization` does the rest. The
module docstring of `run.py` is the long form of this table.

| Stage | Code | Player | Seed master | Decides |
|---|---|---|---|---|
| resolve | `candidates.resolve_species`; `movesources.unlearnable_moves` | – | – | six species constants; an impossible required HM is refused before any battle |
| checkpoint | `run.job_fingerprint`, `run._State`, `version.code_fingerprint` | – | – | resume or refuse (section 3) |
| candidates, pass A | `run._build_cands(…, 100)`, `resources.repair` | – | – | a baseline with moves legal at Lv 100 |
| calibrate | `run._run` | greedy-v1 | `<seed>\|calibrate` | U_g, the lowest uniform level where the baseline clears at least 50% (bisection) |
| candidates, pass B | `candidates.member_candidates` at U_g − 5, then `allocation.allocate`, then `resources.repair` | – | – | each member's source variants, attack sets (marginal coverage), extra sets, held items, setup set, role sets, field offers (044a: weather sets, attacks under each weather, screen options), heal offers (045: heal moves, the sleep offer, best 1 to 3 attacks); contested single-copy TMs and items given to the member that gains most |
| ability screen | `abilities.choose_ability` | greedy-v1 | `abilities.screen_master(seed, slot)` | one ability per member and variant |
| screen | `run._run` builds up to `N_CANDIDATES` teams (baseline, single-member variations, seeded random combinations) plus the extras beyond the cap (`EXTRA_KINDS`); `screen.successive_halving` | greedy-v1 | `<seed>\|screen` | every candidate validated before it plays; the best two are the finalists |
| level bisection | `levels.LevelSearch.bisect_uniform` | request policy | `<seed>\|levels` | the lowest passing uniform level; each level vector passes or fails on Wilson bounds, its runs doubling up to a cap; points memoised |
| role check (043) | `run._role_check`, `run.sequential_verdict`, `run.role_set_item` (off: the setup check, the code before 043) | request policy | `<seed>\|setup` (batch b on run indices [b·N, (b+1)·N)) | per member in slot order, its role sets in shape order; adopted only on McNemar p < 0.05 with the set ahead. 044a field phase after it (`run._field_phase`, `run.weather_team`, `candidates.field_plan`; off: `--no-field-offers`): weathers by score on up to two setters as weather teams, one weather, then one screen setter; same seeds, test and outcome cache. 045 heal phase last (`run._heal_phase`, `run.heal_set`, `run.heal_item`; off: `--no-heal-offers`): each member once, its best heal or sleep set built on its current set, members by score, Big Root to the first adopted raised set |
| descent | `levels.LevelSearch.descend` | request policy | `<seed>\|levels` | each member lowered one level at a time, highest first, until frozen |
| confirm | `run._confirm`, `evaluate.evaluate_team` | request policy | `<seed>\|confirm` | at least the preset's runs, extended to its target; up to two +1-level retries; then the runner-up on the same seeds, chosen only if significantly better and passing the same checks |
| report | `run._report` | – | – | the validator on the final team (a failure is a hard error), then `report.write_all` |

The screen never qualifies a team; only the strong player's runs are reported. Search tuning (coverage weights, role
thresholds, status values, set shapes) only decides what is tried; adoption is always decided by paired battles.

## 3. Invariants and where they are enforced

| Invariant | Enforced by | Guarded by |
|---|---|---|
| **Determinism for any worker count**: same inputs, seeds and pinned code give byte-identical `result.json`. | Every request carries its own seed; callers consume results in index order and discard work past a stopping point (`evaluate.run_full_gauntlets`, `sampling.run_adaptive`, `champion.champion_topup`, `levels.LevelSearch.test`); no `Math.random` in `sim/`; the trainer AI uses its own seeded RNG; the player's samples are seeded from hashes; `result.json` holds no wall time or path (stage records such as the role check's entries are copied into it through `provenance.optimizer.stages`, so timings go to `state.json` only: 044a's first gate caught a per-entry wall time). | `tests/integration/test_pool.py`, `test_evaluate.py` (two worker counts), `test_optimize_small.py` (run twice), `test_web_process_determinism.py`; `sim/test/determinism.test.mjs`, `sim/test/replay.test.mjs` (pinned digests per policy). |
| **Seeds** are `derive_seed(master, run, battle)` = `"sodium," + sha256(f"{master}\|{run}\|{battle}")[:32]`, identical in Python and Node; battle index 98 is the adaptive Cynthia-only runs, 99 the Cynthia top-ups. | `src/platsim/sim/seeds.py`, `sim/seeds.mjs`; inside a run, battle b uses `deriveSeed(request_seed, 0, b)` (`sim/gauntlet.mjs`). | `tests/unit/test_seeds.py` (Python against Node), `sim/test/seeds.test.mjs`. |
| **Pairing by seed**: two teams compared on the same masters and run indices; adaptive Cynthia-only runs paired by ordinal. | Stage seed masters above; `optimizer/pairing.py`; the role check extends the current team's outcomes batch by batch. | `tests/unit/test_confirm_pairing.py`, `tests/unit/test_role_offers.py`. |
| **Not "better" without support**: every adoption or switch needs McNemar exact p < 0.05 with the new option ahead. | `stats.mcnemar_exact`; the role and setup checks, the ability screen, the runner-up comparison. | `tests/unit/test_stats.py`, `test_role_offers.py`. |
| **Legality of every output**: the validator is independent and runs on every output. | `validator.validate` on every screened team, the final team, evaluate's input and every re-render; `resources.realize` never builds past a copy limit. The optimizer shares `movesources` and the ledger with the validator, so a bug there is shared: the extraction and ledger controls are what catch it. | `tests/unit/test_validator.py` (including the no-optimizer-import check), `test_legality_options.py`, `test_team_groups.py`, `test_required_hms.py`; `tests/integration/test_availability_controls.py`, `test_extract.py`. |
| **Resume never mixes code**: a checkpoint resumes only with the same job and the same behaviour fields. | `run.job_fingerprint` (new options enter only when non-default, so older default jobs keep their fingerprint; `workers` never enters); `version.BEHAVIOUR_KEYS` (both code hashes, Node and Python versions, pins, data hash, ledger version and patches, PP rule); `--force-new` moves the old files to `superseded-N/`. | `tests/unit/test_optimizer_resume.py`. |
| **Code hashes**: `sim_code_hash` covers `sim/**/*.mjs` and `sim/package.json` except `sim/test/`, `sim/spikes/`, `node_modules/`; `platsim_code_hash` covers `src/platsim/**/*.py` and `pyproject.toml`. Any edit there, a comment included, breaks older checkpoints. | `src/platsim/version.py`, `sim/version.mjs`; all workers must agree (`pool.py`). | `tests/unit/test_version.py`, `sim/test/version.test.mjs`. |
| **Every divergence is corrected or accepted.** | `divergence/compare.problems()`; `platsim divergences --check`. | `tests/integration/test_divergences.py` (with positive controls). |
| **The off switch restores the old behaviour.** Optimizer: an option off takes the code path from before the feature (043: `status_offers=False`; 044a: `field_offers=False`; 045: `heal_offers=False`; each switch turns off only its own phase, so reproducing an older feature takes every later switch off too; `move_value(weather=None)` is a separate, untouched path); new candidate lists are appended, never inserted. Player: every knob is gated, and the search state's signature grows only when the feature's state is present, so knob-off states hash as before. | `run.py` (the `req.status_offers` branch), `candidates.member_candidates`; `sim/policy/expectimax2.mjs` (`V4_OPTS`, the knob sites, `signature`). | `tests/unit/test_role_offers.py` against `tests/fixtures/role_offers_off_summaries.json`; `tests/unit/test_field_offers.py` against `field_offers_off_summaries.json` and `move_values_main.json`; `tests/unit/test_heal_offers.py` against `heal_offers_off_summaries.json`; `sim/test/expectimax2.test.mjs` pins `V2_OPTS` and `V4_OPTS`; each player feature's test has a knob-off arm; `replay.test.mjs`. Gap: the held-item knobs (028 to 037) are on for v1 and v2 too, and the replay teams hold no items (README, Known limitations). |
| **The battle split**: every test that starts the worker is marked `battle_sim`, so `-m "not battle_sim"` is a true fast mode. | `tests/_battle_split.py` and `tests/node_shim/node` (logs every worker start). | `tests/unit/test_battle_split.py`; checked again in every run. |
| **Merge rule** (process): the Node suite (`npm test` inside `sim/`) and the fast mode before every merge; the full pytest when the change affects the battle worker (`sim_code_hash` or `src/platsim/sim/`); the feature's own merge rule. Then fast-forward `main` and push. | README "Running tests"; the owner's working rules in `RUN-STATE.md`. | – |

## 4. Couplings between Python and Node

- **Seeds**: two twins of one function (section 3); the Python side also rejects bools, floats and ints past 2^53.
- **The player's tables**: `candidates.expectimax_self_boosts()` and `expectimax_foe_drops()` read `SELF_BOOSTS` and
  `FOE_DROPS` out of `sim/policy/expectimax2.mjs` with a regex, so the optimizer offers exactly the boosts and drops the
  player models. Keep those object literals in their current one-entry-per-key shape.
- **Leaf weights**: `candidates.STATUS_PENALTY` and `STAGE_WEIGHT` copy the player's leaf weights by hand (043); a retune
  that changes the leaf must update them.
- **Data**: the worker reads `data/generated/` and identifies it by the sha256 of `manifest.json` only; it reads some decomp
  files directly at runtime, which `sim_code_hash` does not cover (they are pinned by the decomp commit).
- **The hello**: the worker reports policies, battle styles, commits, code hash, data hash and ledger version; the pool
  refuses workers that disagree, and `run.py` refuses a policy or battle style the worker does not offer.

## 5. Recipes

**A new player model (a v4 knob)**, as in features 028 to 042:
1. Add the model behind an option that is off by default; gate every site; let the state signature grow only when the
   feature's state is present.
2. Show the switch-off is exact: the replay digests unchanged, identity on the standing teams, the control modes
   (`PLATSIM_X2_CHECK=1 PLATSIM_AI_CHECK=1`).
3. Measure reference-first (Principle VI): paired gauntlets on fresh seeds, Shift, with the level cost stated.
4. Flip the default in `V4_OPTS`, re-record the v4 replay fixture if decisions change, update the pin in
   `sim/test/expectimax2.test.mjs`.
5. The full pytest gate applies (`sim_code_hash` changes).

**A new offered item or move** (features 024 to 037, 043):
1. Append it; never reorder existing lists (`candidates.held_item_candidates`, `extra_item_candidates`, the extra sets, the
   role shapes). A new extra-set kind goes into `run.EXTRA_KINDS`.
2. Copy limits: single-copy resources go through `allocation.allocate` and `resources.realize`/`repair`; the validator
   re-checks.
3. A role set's held item is chosen by `run.role_set_item`.
4. Keep an off switch that reproduces `main`, and a merge rule on the B2 quick request (winner and levels identical, or
   an adoption with a level that is not higher).

**A new ledger entry**: hand-written entries go in `divergence/mechanics.py`; run `platsim divergences` to regenerate
`data/divergences.json` (its version changes, so checkpoints do not resume).

**Anything under `src/platsim/` or `sim/`** that changes behaviour goes through Spec Kit (constitution, Development
Workflow). A comment or docstring there changes no behaviour, but it does change a code hash and so breaks checkpoints: fix
those inside the next feature that touches the file rather than in a commit of their own.
