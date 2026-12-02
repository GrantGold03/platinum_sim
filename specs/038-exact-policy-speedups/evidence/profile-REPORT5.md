# expectimax2-v4 profile before the speedups, 2026-12-02 (main ede7791 = 037 merged + docs, single process)

The set is the same fixed set as `runs/017-evidence/scratchpad/prof4/REPORT4.md`: 20 gauntlets × 2 teams (bench, ref), seeds
`prof-a-*`, all 5 trainers, `stop_on_loss` false. Two things differ from the November profile: the policy is now **expectimax2-v4**
(the default) rather than v2, and the battle style is **Shift** (`--style`, added to the copied harness). The batch ran alone,
3:22:21 to 3:23:04 PM EST (`batch5.status`).

**Headline** (`plain_a`): 40 gauntlets, 38 cleared, 200 battles, 2,217 turns, 3,144 decisions.
- Speed: 20.66 s, **1.9363 gauntlets/s**, 5.375 ms per decision.
- AI calls: 15.7 per decision. The AI takes 42.9% of policy time, and the policy takes 81.8% of wall time.
- Digest: `ebf93dca…` is identical in the plain run, the `--cpu-prof` run (1.906 gauntlets/s) and the hooked run (1.859).

**Category split** (exclusive, % of sampled time, `analysis_a.txt`):
- AI prediction 31.8%: adapter 14.4, AI damage calc 5.7, interpreter and commands 5.4, choose 2.6, switch 1.6;
- Showdown engine 16.4%;
- turn resolution (rest) 13.5%;
- policy damage tables 9.3%;
- shadow views 6.4%;
- gc 4.6%;
- matchupScore 4.1%;
- signature and merge 3.5%;
- cloning 2.6%;
- live AI 2.4%.

Choosing who goes in at a Shift prompt (`scoreShift`) is 9.3% inclusive and new since November. It is the same search as every other
decision, so it has no separate cost to cut.

**Top functions by self time**:

| Function | Self |
|---|---|
| resolveTurn | 6.4% |
| Constants.get | 4.7% |
| gc | 4.6% |
| signature | 4.3% |
| Showdown getCallback | 4.1% |
| damageOutcomes | 3.9% |
| damageTable | 2.7% |
| preVariance | 2.2% |
| cloneMon | 2.2% |
| typeChartPlanP | 2.1% |
| viewOf | 2.0% |
| moveEffectsMask | 1.8% |
| planFor | 1.5% |
| sideOfBattler | 1.1% |
| battlerAbility | 1.1% |
| memo (adapter) | 0.9% |

**Counters** (`hooks5.mjs`, a source patch in memory; anchors matched once each; the nonzero counts are the positive control; the
digest is unchanged, so the hooks change no decision):
- **Merge**: 183,585 `resolveTurn` calls with 681,046 live branches. 656,648 pre-keys are distinct (turn plus both actives' idx, hp and
  status), and only **48,447 branches (7.1%) share a pre-key** with another branch of the same call.
- **damageOutcomes**: 396,500 calls, of which **219,469 (55%) repeat** within one decision context on (table entry, t.hp, t.maxhp,
  effect, berry).

## Ranked exact candidates

Each keeps the replay test byte-identical. The estimates are upper bounds minus the cost of the new lookup.

| | Candidate | Where | Evidence | Estimate |
|---|---|---|---|---|
| D | Resolve the constant names once per module into frozen fields | `sim/ai` | `Constants.get` 4.6% self. Callers: the calcdamage `mv()` switch labels 1.2% (every case label re-resolved per call); `battlerSpeed` and `LoadBattlerAbility` in cmds/battler; adapter `battlerAbility` / `createAdapter`; `moveType`; cmds/damage. | 3-4% |
| F | Bucketed end-state merge in `resolveTurn`: the full signature only for branches whose cheap pre-key repeats in the call | policy | `signature` 4.3% self, 3.4% of it from the merge, plus the Map work on long keys inside `resolveTurn`'s 6.4%. Only 7.1% of branches need the full key. Exact: equal full keys imply equal pre-keys, and the insertion order is kept. | 3-4% |
| H | Per-decision, per-battler memos for the adapter's reads from an immutable shadow state (015-017 lifecycle, freeze guard, CHECK mode) | `sim/ai` adapter | `moveEffectsMask` 1.8%, `sideOfBattler` 1.1%, `battlerAbility` 1.1% (also partly D), `memo` 0.9% | 3-4% |
| E | `damageOutcomes` memo per decision on (table entry, t.hp, t.maxhp, effect, berry) | policy | 55% repeats of a 3.9% self | about 2% |
| I (new) | A cheaper `damageTable` memo key: today a ~100-character template string is built on every lookup, including hits | policy | `damageTable` 2.7% self, 2.1% of it via `damageOutcomes` | 1-2% |

Not actionable:
- the Showdown engine, 16.4% (the real battle);
- gc, 4.6%;
- `scoreShift`, which is the same search as every other decision.

Still killed, as in November: cloning and copy-on-write (2.6%), better prediction-cache keys, the end-state merge's collapse rate. G
(compare-and-jump dispatch) is under 1% of the interpreter's 5.4% and stays deferred.

**Together**: about 12 to 16% of single-process time, an upper bound; it should give roughly 1.13 to 1.19×. These are estimates, not
measurements. Each candidate is measured on its own in the feature, as in 015 to 017.

Files:
- `plain_a`, `prof_a` and `hooked5_a` (`.json` and `.log`);
- `cpu_a/`;
- `analysis_a.txt` and `analysis_a.json`;
- the harness: `run_gauntlets.mjs` (from prof4, plus `--style`), `hooks5.mjs` / `register5.mjs`, `analyze_profile.mjs`,
  `callers.mjs`, `subtree.mjs`.
