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
