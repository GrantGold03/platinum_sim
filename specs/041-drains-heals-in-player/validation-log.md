# Validation log: Drains and over-time heals in the battle player (041)

Times are US Eastern, read from `date`.

## T001 Before-values and scripts (1:20 PM EST)

- `main` 4c394d3 (040 merged). Branch `041-drains-heals-in-player`; the `sim`, `src`, `data` and vendored-engine diffs against `main`
  are empty.
- Hashes: sim sha256:a3dafcd2e407207ae0273945f95f33467bd5bf50fbeb96a1d3a056c35e508b84, platsim
  sha256:a42ec1100c53a946e3135378723a987a67000f0b8ccc9cc9fab7bc9a4f8831ea; ledger sha256:5db963727e2e46e6.
- Scripts copied from 040 into `scripts/`:
  - `acceptance.py` (`runs/041-evidence`, seed `041-ident`, `NEW_ITEMS` empty). Its pass rule now also requires the identity
    evaluations and the B2 winner (species, moves, items, levels, clear rate, average level) to be identical (FR-011).
  - `attribution.py` (no appended items, no new extras), `equal_levels.py` (master `041-equal|B2`), `one_gauntlet.py`.
  - `paired_policies.py`, extended:
    - each gauntlet's per-battle log hashes (the engine's timestamp-free hash), with `identical_logs` in the row;
    - `--count-moves`: full logs, the player's uses of Leech Seed, Ingrain, Aqua Ring, Wish and Dream Eater, and Dream Eater's
      failures.
  - `build_check_team.py` (T002).

## T002 The check team (1:20 PM EST)

`runs/041-evidence/teams/check.json`, built from 037's `b4-bigroot.json` by `scripts/build_check_team.py`, through `realize` and the
independent validator (no violations):

| Member | Item | Moves (source) |
|---|---|---|
| Roserade 60 | Big Root | Leech Seed (Roselia Lv 16), Ingrain (Roselia Lv 34), Giga Drain (Roselia Lv 25), Sludge Bomb (TM36) |
| Blissey 58 | Sitrus Berry | Ice Beam, Fire Blast, Thunderbolt, Water Pulse (B4) |
| Gliscor 58 | Earth Plate | Earthquake, Ice Fang, Rock Slide, Fire Fang (B4) |
| Milotic 59 | Sitrus Berry | Aqua Ring (Lv 49), Hydro Pump, Ice Beam, Aqua Tail |
| Gardevoir 60 (Synchronize) | Sitrus Berry | Wish (move relearner, Gardevoir Lv 17), Hypnosis (Lv 60), Dream Eater (TM85, Valor Lakefront), Psychic (Lv 33) |
| Lucario 59 | Fist Plate | Close Combat, Ice Punch, Iron Tail, Stone Edge (B4) |

Today's B2 winner (040's branch winner, now `main`'s: Garchomp 52, Infernape 51, Staraptor 50, Rotom 50, Floatzel 50, Weavile 53) is
saved as `runs/041-evidence/teams/b2-today.json`.

## T003 Pre-feature runs on `main`'s code (1:21:05 to 1:36:05 PM EST, alone, both exit 0)

- **Acceptance, main side**: B2 quick gives Garchomp, Infernape, Staraptor, Rotom, Floatzel, Weavile at 52/51/50/50/50/53, clear
  0.9280 [0.9019, 0.9475], n 500, 2 attempts, 639 s; generation 1.9 s, team build 7.0 s. It is 040's branch winner, as expected.
  Copies in `evidence/pre/`.
- **Switch-off references** (deviation from T003's text, an extension): instead of one full-log gauntlet per team, 200 gauntlets per
  team with plain `expectimax2-v4`, master `041-switchoff`, recording every battle's timestamp-free log hash (paired script). The
  branch is compared against these hashes battle by battle (T012, T014). The check team is included, as the knob-off reference for it.

  | Team | Clear | Lost at | gauntlets/s |
  |---|---|---|---|
  | benchmark | 0.9550 | Bertha 1, Cynthia 8 | 12.35 |
  | reference | 0.9650 | Cynthia 7 | 15.21 |
  | today's B2 winner | 0.9350 | Aaron 1, Lucian 5, Cynthia 7 | 18.55 |
  | check team | 0.6950 | Lucian 6, Cynthia 55 | 15.20 |

  (The second side of each row is a cache hit on the same file: the same policy on the same seeds.)

## T004 and T005 Engine against game (1:37 PM EST)

`sim/test/drainheal.test.mjs`, engine part; every result agrees with research R1:
- **L1a/L1b**: Leech Seed drains max(1, floor(maxHP/8)) from the foe to the seeder; re-seeding fails.
- **L1a**: no effect on a Grass type (Cynthia's Roserade).
- **L1c/L1f**: after the seeder switches out, the Pokemon in its position gets the heal.
- **L2a/L2b/L7**: Ingrain heals 1/16 (×130/100 with Big Root) and sets the request's `trapped` flag.
- **L2d**: Earthquake is `-immune` against a Levitate Carnivine before it roots and hits after (294 to 278 HP).
- **L3**: Aqua Ring heals 1/16; a second use fails.
- **L4**: Wish lands at the end of the next turn and heals the recipient (a switched-in Snorlax) half of its own max HP; a pending
  wish makes Wish fail; Big Root does not raise it.
- **L5**: Dream Eater is `-immune` on an awake target; on a sleeping one it heals max(1, floor(damage/2)), ×130/100 with Big Root
  (the test requires at least one measured heal; the first version used Houndoom, a Dark type immune to Dream Eater, and skipped
  silently; fixed to Rapidash).

Not tested by an engine battle, because no League battle can reach them: L1d (Liquid Ooze on a seeded League Pokemon), L1e (Magic
Guard), L2e (Roar), L6 (the order, which matters only at caps or faints). These rest on the source reading in R1, and the player's
model of L1d, L1e and L6 is unit-tested.

Ledger: `mech-roar-vs-ingrain-with-other-effects` added (accepted). 81 entries, version sha256:5db963727e2e46e6 →
**sha256:cbcf87eed795b7fc**. `tests/integration/test_divergences.py`: 5 passed, exit 0.

## T006 to T011 The model (knob `drainHeal`, absent from V4_OPTS = off)

- Code: `sim/policy/expectimax2.mjs` (state, signature, status moves, Dream Eater, the end of turn, ply-2 switches, the shadow view,
  header notes and KNOWN GAPS) and `sim/gauntlet.mjs` (`CANDIDATE_KEYS.drainHeal`).
- **Found while writing the KNOWN GAPS**: the planned note "no allowed Ingrain user has Levitate" was wrong. Carnivine is allowed,
  has Levitate and learns Ingrain (learnsets, checked 1:37 PM), and seven League Pokemon use Earthquake. So the predicted root now
  feeds the damage code's existing `ingrain` input (Levitate and Magnet Rise lose their Ground immunity: `sim/damage.mjs:267, 619`),
  and the damage key gains the root only when one side is rooted. Tests on both the engine and the player.
- `sim/test/drainheal.test.mjs`: 21 tests (9 engine, 12 player), exit 0.

## T012 Checks (1:38 to 1:45 PM EST, alone, all exit 0)

- **Suites**: replay, expectimax2, drainheal, weather and policy_speedups: 57 pass, 0 fail. The replay matches the fixture (knob absent
  = off).
- **Switch-off and identity** against `main`'s T003 hashes (200 gauntlets per team, master `041-switchoff`, every battle's log
  hash):

  | Team | `drainHeal=0` = main | `drainHeal=1` = main | Clear on / off | Discordant (on / off) |
  |---|---|---|---|---|
  | benchmark | yes | yes | 0.9550 / 0.9550 | 0 / 0 |
  | **reference** | yes | **no** | 0.9450 / 0.9650 | 4 / 8 (p 0.39) |
  | today's B2 winner | yes | yes | 0.9350 / 0.9350 | 0 / 0 |
  | check team | yes | no | **0.8500 / 0.6950** | **47 / 16 (p 0.0001)** |

  **The reference team's Gardevoir knows Wish** (`tests/fixtures/reference_team.json`: Psychic, Calm Mind, Magical Leaf, Wish). The
  spec assumed no standing team carried the five moves. Corrected: the reference team gets the 2,000-pair check (T013); the identity
  checks keep the benchmark team and the B2 winner; the replay's v4 entry will change at the flip; acceptance expects the reference
  team's identity evaluation to differ (spec FR-010, FR-011, SC-004; tasks T013 to T017; the acceptance script).

  Move uses per side (model on / off, 200 gauntlets):
  - reference team: Wish 398 / 10;
  - check team: Leech Seed 40 / 27, Ingrain 120 / 3, Aqua Ring 33 / 5, Wish 179 / 18, **Dream Eater 103 / 1,053, of which failed
    0 / 998**.

  So today's player wastes Dream Eater on awake targets nearly every time; that alone explains much of the check team's gain.
- **Control modes** `PLATSIM_X2_CHECK=1 PLATSIM_AI_CHECK=1`, `expectimax2-v4?drainHeal=1`:
  - on the benchmark set (40 gauntlets, which include the reference team's Wish): AI checks 20,832,782, 0 mismatches; merge checks
    193,500, key checks 427,639, 0 mismatches (`evidence/check-dh1-bench.json`).
  - on the check team through the worker pool (100 gauntlets, `--self`, every move in use: Leech Seed 17, Ingrain 51, Aqua Ring 13,
    Wish 76, Dream Eater 39): exit 0, 0 discordant pairs. The modes were active in the workers: 2.7 to 3.3 gauntlets/s against about
    15 without them, and a mismatch throws, which would have failed the request.
- **Greedy**: `sim/policy/greedy.mjs` unchanged (diff against `main` empty).
- **Speed note**: the benchmark team ran at 11.60 (on) against 15.98 (off) gauntlets/s with identical logs; it was the first team in
  the pool (the model side runs first), so the order is not controlled. T014 measures speed with the order controlled.

## T013 Player check (1:46:05 to 1:58:38 PM EST, alone, all exit 0)

The paired script under Shift, model `expectimax2-v4?drainHeal=1` against reference `expectimax2-v4?drainHeal=0`, same seeds per
pair, master suffix `041-dh1` (fresh seeds), with the move-use counts.

| Control or check | n | Model | Reference | only model / only reference | p | verdict | lost at (model / reference) |
|---|---|---|---|---|---|---|---|
| pairing control (`--self`, check team) | 2,000 | 0.8455 | 0.8455 | 0 / 0 | 1 | OK | identical |
| **check team** | 2,000 | **0.8455** | **0.6535** | **557 / 173** | **7.1e-48** | **model better** | Cynthia 306 / 605, Lucian 3 / 86, Flint 0 / 2 |
| reference team | 2,000 | 0.9730 | 0.9785 | 29 / 40 | 0.23 | indistinguishable | Cynthia 52 / 43, Bertha 2 / 0 |

Move uses (model / reference, 2,000 gauntlets):
- check team: Leech Seed 380 / 259, Ingrain 1,342 / 30, Aqua Ring 301 / 49, Wish 1,622 / 158, Dream Eater 931 / 9,891, of which
  failed **0 / 9,383**;
- reference team: Wish 3,796 / 110.

- **Rule**: no supported loss. The reference team leans against the model at p 0.23, above the 0.2 threshold for a second set, so no
  second set runs (the rule as written). Recorded for the owner: the model uses Wish about twice per gauntlet on the reference team
  (Gardevoir), against 0.05 times without it, and the clear rate is 0.55 points lower, not supported.
- **What drives the check team's gain**: the reference player chose Dream Eater 9,891 times and it failed 9,383 times (95%), because
  today's player scores it as a plain 100-power hit against awake targets. The model also roots with Ingrain 45 times as often.
- **Speed in the pool** (the model side first, so the order is not controlled): check team 15.42 against 12.87, reference team 15.37
  against 17.13 gauntlets/s.

## T014 Identity and speed on the unaffected teams (1:58:51 to 2:04:49 PM EST, alone, exit 0)

500 gauntlets per team, master `041-speed`, run in both orders:

| Team | Logs identical (both orders) | Model on, gauntlets/s (first / second) | Model off (first / second) | Mean ratio on / off |
|---|---|---|---|---|
| benchmark | yes, 0 / 0 discordant | 12.52 / 14.98 | 13.05 / 14.59 | 0.995 |
| today's B2 winner | yes, 0 / 0 discordant | 14.82 / 17.11 | 15.36 / 16.51 | 1.00 |

With T012's 200 per team, 700 gauntlets per team have every battle log identical with the model on. Whichever side runs second is
faster (warm workers); averaged over both orders there is no measurable cost (SC-007).

## T015 Default on; replay v4 re-recorded (2:05 PM EST)

- V4_OPTS gains `drainHeal: true`; the 018 options pin gains it too.
- **Before re-recording**, `expectimax2-v4?drainHeal=0` on the replay set gave `digest_logs` equal to the old fixture's v4
  (a614ef83...): every battle log is identical.
- **v4 re-recorded** (the replay set includes the reference team, whose Gardevoir now uses Wish): digest_full c86f8b5e7327... becomes
  **dba32d6c934d...**, digest_logs a614ef8352e8... becomes **a4c1c695daad...**. v1 (1273b694...) and v2 (db6d20cf...) are unchanged.
  The old fixture is kept in the scratchpad.
- Tests: replay, expectimax2, drainheal and weather: 51 pass, 0 fail, exit 0.

## T016 and T017 Branch side and the merge rule (2:06:24 to 2:25:46 PM EST, alone, exit 0)

- **B2 quick on the branch**: the same winner as `main`'s (Garchomp, Infernape, Staraptor, Rotom, Floatzel, Weavile at
  52/51/50/50/50/53), clear 0.9280 [0.9019, 0.9475], n 500, 2 attempts, 692 s (main 639 s). Winner identical on species, moves,
  items, levels, clear rate and expected average final level.
- **Screen**: 423 teams on both codes, all overlapping. **Snapshot**: all 36 member variants identical (0 defects); generation 2.0 s,
  team build 7.3 s (main 1.9 and 7.0).
- **Equal levels**: 0.9305 on both, 0 / 0 discordant, p 1. Expected average final level 51.69 on both.
- **Identity evaluations** (200 runs each):
  - 014's B2 team: identical apart from the code-version fields.
  - reference team: differs, as expected (its Gardevoir's Wish). Clear 0.98 on both; expected average final level 60.34 (main)
    against 60.32 (branch); the largest final-level gap 1.0 against 2.0; the per-battle detail differs.
- **Merge rule (FR-011)**: the snapshot, the B2 winner and levels, and 014's B2 identity evaluation are identical; the reference team's
  difference is reported. **It holds.** Copies in `evidence/post/` and `evidence/candidates-branch.json`.

## T019 Gates (2:26:38 to 4:06:57 PM EST, alone)

- Vendored engine diff against `main` empty; the `sim`, `src` and `data` diffs as planned (expectimax2, gauntlet, the new test, the
  options pin, the replay fixture, the ledger source and the regenerated ledger).
- Hashes: sim sha256:ecb8e501..., platsim sha256:508f4ed4...; ledger sha256:cbcf87eed795b7fc.
- **Node** `npm test`: **523 pass, 0 fail, exit 0** (2:26:38 to 2:29:04 PM).
- **Full pytest** `uv run pytest -q --durations=25`: **708 passed, 4 xfailed, 1 warning in 5,870 s (1 h 38 min), exit 0**. The
  warning is the third-party Starlette / `httpx` deprecation, as at 040.
- Record: `evidence/gates.txt`.

**Merge rule holds** (T017, plus both gates pass): fast-forward `main` by the owner's rule.

## After the merge: a second set on the reference team (owner's request, 2026-12-05 11:22:24 to 11:26:54 AM EST, alone, exit 0)

Master suffix `041-dh2` (fresh seeds), 2,000 pairs, on `main` 1eb9ca7:

| Set | Model | Reference | only model / only reference | p |
|---|---|---|---|---|
| 041-dh1 (T013) | 0.9730 | 0.9785 | 29 / 40 | 0.23 |
| 041-dh2 | 0.9715 | 0.9750 | 33 / 40 | 0.48 |
| **pooled (4,000)** | **0.9723** | **0.9768** | **62 / 80** | **0.15** (exact sign test) |

No supported difference. A consistent lean of about 0.45 points, with the extra losses at Cynthia (108 against 89 over both sets);
Wish 3,811 / 86 uses in the second set, as in the first. Read as: the player spends turns on Wish against Cynthia because the
look-ahead counts the heal but not the tempo lost past two turns. Recorded for the v4 retune (the value of heals past the horizon,
the owner's deferral of 2026-12-04).
