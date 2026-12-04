# Validation log: feature 040, weather in the battle player

Branch `040-weather-in-player` from `main` 4477fd3, in the main checkout. Times are US Eastern, read from the clock.

## Spec Kit stages (2026-12-04)

- **Scope**: set by the owner, 2026-12-04 (040 to 043, then the retune).
- **specify**: weather in v4's search, with Light Clay and the rocks modelled. The measurement follows 030: three check teams, then
  acceptance on both codes.
- **clarify**: no question asked. Scope, measurement and the default-on rule were already decided.
- **plan**: three research passes (the decomp rules, the engine rules, the player's code map). The engine equals the game on every
  League-relevant rule. There are two accepted differences outside League play: Hail against Snow Warning and the Solar Beam rounding.
  Leaf Guard against Rest was checked during T001 and is equal (`subscript_rest.s` has no Leaf Guard check).
- **tasks**: 18 tasks.
- **analyze**: 0 critical. Three fixes were applied (the task count, the resolved "if Gen 4" points, the edge cases stated from the
  decomp).

## T001 Setup (10:20 AM EST)

Diffs against `main` (`src sim tests data pyproject.toml`): 0 lines. Before-values:

```
sim_code_hash platsim_code_hash: sha256:58db96a7b31448053d9546fe567955fdc05f556259212762c8ab3ea5a2922570 sha256:b32198e67915886ea8e2f4254200d7b5c53e436924bf2e788f56e46b463245d5
divergence_ledger_version: sha256:4e4ef950762e7d6d
```

Scripts, copied from 037:
- `acceptance.py`: `runs/040-evidence`, seed `040-ident`, `NEW_ITEMS` empty. Identity differences are reported but are not part of
  the pass rule (030's rule: weather changes play).
- `attribution.py`: nothing may be appended or added.
- `equal_levels.py`: master `040-equal|B2`.
- `paired_policies.py`: adds `lost_at` and a per-trainer tally per side. Its cache requires `lost_at`.
- `one_gauntlet.py`: unchanged.

`hand_check.py` was dropped: no item is offered.

## T002 Pre-feature side (10:20:20 to 10:33:54 AM EST, alone, exit 0; code identical to `main` 4477fd3)

- B2 quick: the same winner as 035 to 037 (garchomp, infernape, staraptor, rotom, floatzel, weavile at 52/50/51/50/50/53), clear
  0.9280 [0.9019, 0.9475], n 500, 2 attempts, 645 s.
- The snapshot has 36 member variants (`evidence/candidates-main.json`).
- Copies are in `evidence/pre/`.

## T003 Knob-off reference

- One full-log gauntlet of the **reference team** (`tests/fixtures/reference_team.json`) with plain `expectimax2-v4`, master
  `040-switchoff`, on `main`'s code (sim_code_hash 58db96a7...): cleared, 5 battles, 900 log lines.
- Copy: `evidence/switchoff-ref-main.json`.
- Deviation from the task text: the benchmark team's fixture is worker-shaped and the script loads a validated team file, so the
  reference team is used. It also plays Flint and Bertha.

## T004 and T005 Engine against game (10:35 AM EST)

`sim/test/weather.test.mjs`, engine part. All results agree with research R1:
- **W1/W3**: the turn count is 4 after the move's turn, 7 with Smooth Rock.
- **W1**: the same weather fails; a different weather replaces it with fresh turns.
- **W2**: the engine fails Hail against Snow Warning (the game succeeds). Accepted.
- **W4**: no sand chip on the turn the weather ends.
- **W6**: Sand Stream replaces move weather and is permanent.
- **W12**: Thunder never missed in rain over 40 seeds and hit about half the time in sun.
- **W14**: Synthesis heals 2/3 in sun and 1/4 in sand.
- **W17**: Rest goes through Leaf Guard in sun, as in the game.
- **W9**: measured through the game's formula, the two Solar Beam methods differ by at most 2 HP per roll. Accepted.

Ledger: `mech-hail-vs-snow-warning` and `mech-solar-beam-weather-rounding` added (accepted). There are now 80 entries, and the
version changed from sha256:4e4ef950762e7d6d to **sha256:5db963727e2e46e6**. `tests/integration/test_divergences.py`: 5 passed,
exit 0.

## T006 to T011 The model (knob `weather`, off by default)

- **Code**: `sim/policy/expectimax2.mjs` and `sim/gauntlet.mjs` (`CANDIDATE_KEYS.weather`).
- **Off by default**: V4_OPTS has no `weather` key (absent = off). The first try added `weather: false`, and the 018 options pin
  (expectimax2.test.mjs test 7) failed on it, so the key is added only at the flip (T013).
- **Signature, damage key and shadow field**: these carry the weather only in a branch where the model changed it (`wxDirty`). A
  branch that only counted down is fixed by the turn, which is already in the signature.
- **Tests**: weather 20/20; replay, expectimax2, weather and policy_speedups 36/36, exit 0. The replay reproduces the fixture with
  the knob off (120 gauntlets, 8,965 decisions, 22.0 s).
- **Switch-off check** (reference team, master `040-switchoff`):
  - `weather=0` equals `main`'s log apart from `|t:|`;
  - `weather=1` differs, first in battle 1 (Bertha) at the Shift offer before Hippowdon: stay 2.873 against 2.815, because the model
    now foresees Sand Stream.
- **Control modes**, `PLATSIM_X2_CHECK=1 PLATSIM_AI_CHECK=1`, `expectimax2-v4?weather=1`, the benchmark set (40 gauntlets, 10:38 to
  10:39 AM): adapter checks 20,472,287 with 0 mismatches; merge checks 190,164, key checks 420,757, 0 mismatches.
  `evidence/check-weather1.json`.
- **Greedy**: `sim/policy/greedy.mjs` is unchanged (diff against `main` empty). It scores status moves 0 and reads no weather.

## T012 Player check (10:39:51 to 10:57:10 AM EST, alone, all exit 0)

The paired script under Shift, model `expectimax2-v4?weather=1` against reference `expectimax2-v4?weather=0`, the same seeds per
pair, master suffix `040-wx1` (fresh seeds).

| Control or check | n | Model | Reference | only model / only reference | p | verdict | lost at (model / reference) |
|---|---|---|---|---|---|---|---|
| pairing control (`--self`, bench) | 2,000 | 0.9535 | 0.9535 | 0 / 0 | 1 | OK | identical |
| benchmark team | 2,000 | 0.9535 | 0.9535 | 26 / 26 | 1 | indistinguishable | Aaron 5, Bertha 13, Cynthia 73, Lucian 2 on both sides |
| reference team | 2,000 | 0.9750 | 0.9765 | 17 / 20 | 0.74 | indistinguishable | Cynthia 48 / 45; Aaron 2 / 2 |
| **today's B2 winner** (T002's, `runs/040-evidence/teams/b2-today.json`) | 2,000 | 0.9480 | 0.9450 | 45 / 39 | 0.59 | indistinguishable | Lucian 35 / 42; Cynthia 68 / 67; Aaron 1 / 1 |
| 014's B2 main team (extra) | 2,000 | 0.9885 | 0.9860 | 11 / 6 | 0.33 | indistinguishable | Cynthia 19 / 24; Lucian 4 / 4 |

- **The third team.** The first run used the script's `b2main`, which is 014's B2 team. 030's protocol names *today's* B2 winner, so
  it was run as well (run2), and it is the team of record. 014's team is kept as an extra row.
- **The benchmark team's equal tally** was checked against the raw outcomes. Its discordant pairs split 26 / 26, with the same
  trainers on each side: Cynthia 20 and Bertha 6 on both. That is a coincidence of these seeds, not a tally error.
- **Flint** caused no loss on any team, with the model on or off. Bertha appears only on the benchmark team, equally on both sides.
- **Conditions control**: the reference arm on today's B2 winner, 0.9450, lies within the optimizer's 0.928 [0.902, 0.948] for that
  team (T002).
- **Rule**: no supported loss; no team leans against the model at p < 0.2, so no second set is run. **The check passes.**
- **Speed** (pool, 16 workers; the model side ran first in every pair, so the order is not controlled):

  | Team | Model (gauntlets/s) | Reference (gauntlets/s) | Ratio |
  |---|---|---|---|
  | benchmark | 16.46 | 17.25 | 0.95 |
  | reference | 19.22 | 20.01 | 0.96 |
  | today's B2 winner | 18.79 | 20.37 | 0.92 |
  | 014's B2 team | 21.24 | 21.58 | 0.98 |

  The model is about 2 to 8% slower: the extra views and damage entries in branches where the weather changes.

## T013 Default on; replay v4 re-recorded (10:57 AM EST)

- V4_OPTS gains `weather: true`, and the 018 options pin gains it too.
- **Before re-recording**, `expectimax2-v4?weather=0` on the replay set gave `digest_logs` equal to the old fixture's v4
  (a54ad5b8...). Every battle log is identical. The `digest_full` differs only because the result carries the policy's name
  (`expectimax2-v4?weather=0`).
- **v4 re-recorded** (`node sim/bench.mjs --policy expectimax2-v4 --record sim/test/replay_prof_a.json`): digest_full
  3c589a27... becomes **c86f8b5e7327...**, and digest_logs a54ad5b8... becomes **a614ef8352e8...**. v1 (1273b694...) and v2
  (db6d20cf...) are unchanged. The old fixture is kept in the scratchpad.
- **Tests**: three weather-test cases used plain `V4_OPTS` as the knob-off arm and now use an explicit `OFF`. replay, expectimax2
  and weather: 30/30, exit 0.

## T014 and T015 Branch side and the merge rule (10:59:22 to 11:17:01 AM EST, alone, exit 0)

- **B2 quick on the branch**: the same species and sets as `main`'s winner at 52/**51**/**50**/50/50/53 (Infernape and Staraptor
  swap a level against `main`'s 52/50/51/50/50/53). Clear 0.9280 [0.9019, 0.9475], n 500, 2 attempts, 638 s (main 645 s).
- **Screen**: 423 teams on both codes, all overlapping.
- **Snapshot**: all 36 member variants identical (0 defects); generation 1.9 s and team build 7.1 s (main 1.9 and 7.0).
- **Equal levels** at the branch's levels: 0.9415 on both, 0 / 0 discordant, p 1.
- **Expected average final level**: branch 51.69 against main 51.69 (diff −0.01).
- **Identity evaluations** (200 runs each; expected to differ, because weather changes play):

  | Team | `main` clear | branch clear | `main` final level | branch final level |
  |---|---|---|---|---|
  | reference | 0.98 | 0.97 | 60.35 | 60.34 |
  | 014 b2-main | 0.99 | 0.99 | 54.155 | 54.157 |

- **Merge rule (FR-009)**: no supported equal-level loss, a level difference of −0.01 (at most 1.0 allowed), and an identical
  snapshot. **It holds.**
- Copies are in `evidence/post/` and `evidence/candidates-branch.json`.

## T017 Gates (11:17:55 AM to 1:00:09 PM EST, alone)

- The vendored engine diff against `main` is empty. The `sim`, `src` and `data` diffs are as planned: expectimax2, gauntlet, the
  two tests, the replay fixture, the ledger source and the regenerated ledger.
- Hashes: sim sha256:a3dafcd2..., platsim sha256:a42ec110...; ledger sha256:5db963727e2e46e6.
- **Node** `npm test`: **502 pass, 0 fail, exit 0** (11:17:55 to 11:20:04 AM).
- **Full pytest** `uv run pytest -q --durations=25`: **708 passed, 4 xfailed, 1 warning in 6,001 s (1 h 40 min), exit 0**. The
  warning is a third-party deprecation (Starlette's test client and `httpx`), not from this feature.
- Record: `evidence/gates.txt`.

**Merge rule holds** (T015, plus both gates pass): fast-forward `main` by the owner's rule.
