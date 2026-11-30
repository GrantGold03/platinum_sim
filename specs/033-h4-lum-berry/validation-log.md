# Validation log: feature 033 H4, Lum Berry

Branch `033-h4-lum-berry` from `main` cf36585, main checkout. Times US Eastern, read from the clock.

## T001 Setup (1:04 PM EST, 2026-11-30)

`git diff --stat main -- src sim tests pyproject.toml`: 0 lines. Before-values:

```
sim_code_hash platsim_code_hash: sha256:d305a55582d8a59722f853216eb8e82489d7cf924f3a14c218656671425f7e4a sha256:1ba2df1f7529ab03fce2e13d5db56b6a6d105dc6f084aa501126d36692d6bc74
divergence_ledger_version: sha256:821f33356f6a61bb
```

Scripts under `scripts/` (from 031): `acceptance.py` (`runs/033-evidence`, seed `033-ident`, Lum holders reported),
`attribution.py` (every extra unchanged, 031's `flinch_item` extras included; an appended-items list may only gain
`lum_berry` at its end; anything else a defect), `equal_levels.py` (master `033-equal|B2`), `hand_check.py` (Lum offered and
appended per B2 member), `paired_policies.py` (030's, with `--master-suffix`), and new `exposure.py` (full logs; counts
`|-status|p1a:` lines per member and status).

## T002 Pre-feature side (1:04:52 to 1:18:24 PM EST, alone, exit 0; code identical to `main` cf36585)

B2 quick (`--seed 014-b2`): Garchomp, Infernape, Staraptor, Rotom, Floatzel, Weavile at levels 52/50/51/50/50/53, clear
0.9280 [0.9019, 0.9475], n 500, 2 attempts, 627 s. Identity evaluations (ref, b2main) under `runs/033-evidence/ident-main/`.
Snapshot: 36 member variants in `evidence/candidates-main.json`. Candidate generation 1.7 s; full team build 7.5 s.
Copies in `evidence/pre/`. The winner equals 031's branch winner exactly (same code paths since then).

## T003 Exposed member and the switch-off reference (1:18:51 to 1:21 PM EST, alone, `main`'s code)

`exposure.py` (self-test on a hand-made log first: the public copy after `|split|` skipped, opponent lines ignored), 200
gauntlets of the B2 winner under Shift, master `033-expose`, full logs: 996 battles, 191 cleared, 20 s. `|-status|` lines per
member: **Garchomp 80** (slp 41, frz 18, brn 12, par 8, tox 1), Staraptor 29 (frz 27), Weavile 22 (slp 22), Infernape 12,
Rotom 9, Floatzel 8. Garchomp holds Lum in the player check (`evidence/b2-lum.json`: the B2 winner with Garchomp's Sitrus
Berry replaced by Lum). Most freezes and paralyses come from damaging moves' side effects, which the player does not model.

Switch-off reference: one full-log gauntlet of `b2-lum.json` with plain `expectimax2-v4` on `main`'s code, master
`033-switchoff` (`scripts/one_gauntlet.py`): cleared, 5 battles, 868 lines; Lum is eaten in it. Saved as
`runs/033-evidence/switchoff-main.json` for T009.

## T004, T005 Engine against game (1:21 PM EST)

`sim/test/lum_berry.test.mjs` part 1, run alone (`--test-name-pattern=^engine`): **7/7 pass**. Each case matches the game's
rule (research R1):
- Will-O-Wisp (Flint's Flareon) and Toxic (Cynthia's Roserade) on a Lum holder: `-status`, then the berry eaten and
  `-curestatus` in the same turn; no end-of-turn burn or poison damage. Control without Lum: the status sticks and costs HP.
- Rest with Lum: asleep, then cured in the same action; full HP; the holder moves next turn.
- Yawn (Bertha's Hippowdon): sleep lands at the end of the following turn and is cured before the next `|turn|`; the
  holder then moves.
- A damaging move's side-effect status (Zap Cannon's paralysis, Lum on Cynthia's Spiritomb) and confusion (Confuse Ray):
  both cured.
- Status plus confusion together: both cured by one berry (one `-enditem` line), as in the decomp's combined branch.
First draft of the Zap Cannon case used Milotic, which Zap Cannon hits super-effectively and knocks out, so the paralysis
never showed; retargeted to Spiritomb (neutral) with a Lv 40 Magnezone.

No difference found: no ledger entry; `divergence_ledger_version` stays sha256:821f33356f6a61bb.

## T006 to T009 The player models Lum (1:24 PM EST)

- T006: `lumCure(X, m)` in `sim/policy/expectimax2.mjs`, called where the model sets a status: a landed status move
  (`statusMove`), Rest (after the HP is restored), Yawn's sleep (`endOfTurn`); header comment updated. T007:
  `CANDIDATE_KEYS.lum` in `sim/gauntlet.mjs`.
- T008: `sim/test/lum_berry.test.mjs` part 2, **13/13 pass** for the whole file. Will-O-Wisp / Toxic on a holder: no status in
  any branch; the berry is used with probability at most the move's hit chance and kept otherwise; with `lum: false` the
  status sticks with exactly that mass and the berry is never used (the positive control). Rest: full HP, awake, no berry
  (first draft used a faster Will-O-Wisp as the foe's move, which used the berry before Rest: a test error, fixed to Quick
  Attack). Yawn's sleep: cured, berry gone. Fire vs Will-O-Wisp, Steel vs Toxic, already paralysed: berry kept; no berry: the
  burn sticks with mass 0.75. Knob: `lum=0`/`lum=1` parse; `lum=2`, `lum=`, `lum=yes` are `invalid_policy`.
- T009: `replay.test.mjs` + `expectimax2.test.mjs`: 10/10 pass (replay byte-identical; V4_OPTS pin unchanged).
  Switch-off at battle level: `b2-lum.json`, master `033-switchoff`, `expectimax2-v4?lum=0` on the branch: log identical
  to `main`'s (T003) apart from `|t:|`. **Weak on this seed**: the model-on player (`expectimax2-v4`) also gives an identical
  log there (Lum is eaten in that gauntlet, but no decision changed), so this single gauntlet cannot tell the arms apart;
  the state-level tests above are the evidence for the switch. Greedy: unchanged (it scores damage only; models neither
  status nor items, `sim/policy/greedy.mjs:30`).
- `sim_code_hash` now sha256:1e88b8f59e89b391550015c4f3e42a53bc1f81037dd3d679ae40eb5bdb42f630 (was d305a555…).

## T010 Player check (1:24:52 to 1:43:27 PM EST, alone; Shift; fresh seeds)

`paired_policies.py`, `expectimax2-v4` (A, model on) vs `expectimax2-v4?lum=0` (B), 2,000 pairs, `evidence/b2-lum.json`
(Lum on Garchomp):

| Run | Team | A | B | only A / only B | exact McNemar p |
|---|---|---|---|---|---|
| pairing control (`--self`, `033-fresh1`) | b2-lum | 0.9290 | 0.9290 | 0 / 0 | 1 |
| check (`033-fresh1`) | b2-lum | 0.9290 | 0.9370 | 28 / 44 | 0.076 |
| conditions control (`033-fresh1`) | ref (no Lum) | 0.9780 | 0.9780 | 0 / 0 | 1 |
| replication (`033-fresh2`) | b2-lum | 0.9385 | 0.9395 | 36 / 38 | 0.908 |
| pooled | b2-lum | | | 64 / 82 | 0.159 |

No supported loss (FR-008): the gate passes and the model stays on. The first set leaned against the model (0.8 points, p
0.076), so a second fresh set was run before going on (not in the task list; added because 030's flinch model showed a
similar lean that proved real); it did not repeat (36 / 38). No gain either: the model is about neutral on this team.
Conditions control: identical arms on a team without Lum, as required.

## T011 to T013 The optimizer offers Lum (1:44 to 2:01 PM EST)

- T011: `candidates.py`: `LUM_EFFECT`, `league_status_moves()` (read from the League parties: Toxic tox, Will-O-Wisp brn,
  Yawn slp), `lum_offered()` (type immunities; ability immunities only when every ability is immune), Lum appended last in
  `extra_item_candidates`, whatever the set. Over all 493 species, **0** are excluded (each can be hit by at least one of the
  three); the exclusion path is covered by a constructed case in the unit test.
- T012: `tests/unit/test_lum_berry.py` (5 tests: the reader's positive control; appended last, also to a set with no attack;
  not offered to a constructed Fire/Steel Insomnia member, offered once one ability is not immune; type immunities; the
  36-member snapshot gains only a trailing `lum_berry`, 0 defects, no single-status berry). Pins updated to ignore the trailing
  Lum: `test_kings_rock.py` (`_without_033`), `test_h4_items.py` (the fixed list ends with `lum_berry`; a no-attack set now
  gets `["lum_berry"]`, as research R5 intends), `test_resist_berries.py` (031's and 033's appended items stripped).
  `test_shell_bell.py` needed no change (its filter drops every `_berry`). Run with `test_optimizer_candidates.py`: 50 passed,
  then the fixed file 12 passed.
- T013: hand check: all six B2 species offered Lum, last in every set (6/6, 6/6, 5/5, 3/3, 6/6, 6/6); dead moves in B2
  extras 16 (= 031); member candidates 1.8 s; full team build 6.8 s (at most 10 s). Fast suite (1:50:09 to 2:01:28 PM EST):
  exit 0, **655 passed, 32 deselected, 4 xfailed** (650 + the 5 new tests).

## T014, T015 Acceptance on the branch (2:01:52 to 2:20:23 PM EST, alone, exit 0)

- B2 quick (`--seed 014-b2`): the **identical winner** to `main`'s (Garchomp, Infernape, Staraptor, Rotom, Floatzel, Weavile at
  52/50/51/50/50/53, clear 0.9280); **Lum holders: none** (offered, not chosen). Screen: `main` 301 teams, branch 333 (32 more;
  item deviations 206); overlap 301 of 301. So the screen grew by 32 teams, as many as 031's King's Rock added, fewer than
  029's 64; wall time 628 s vs 627 s on `main`.
- Identity evaluations (ref, b2main): identical apart from the volatile provenance fields.
- Attribution over the 36 snapshot members: every difference is `appended` (Lum last), **0 defects**; extras 272 -> 272; dead
  moves in extras 56 -> 56, none without a reason. Members with one appended set (Chatot B3, Milotic B4, Magnezone B5) have
  a single set with an item list (checked by recomputing them).
- Equal levels at [52, 50, 51, 50, 50, 53], 2,000 pairs: branch 0.9375, `main` 0.9375, 0 / 0 discordant, p 1; expected
  average final level 51.69 on both (diff +0.00).
- Candidate generation 1.6 s; full team build 7.0 s.

**T015 merge rule (FR-010): pass** (no supported loss at equal levels, level difference 0.00, no defect, identity identical).

## T016 Docs (2:21 PM EST)

README: the player description (Lum foreseen), the item list (Lum last, 033), the "since done" line, the 033 block (rule,
engine checks, what the player foresees and does not, the offer rule, the player check with both fresh sets, acceptance).
FUTURE-FEATURES: H4 Lum done; remaining H4 groups Metronome then the Choice items. RUN-STATE START HERE: the 033 block.
Test counts in the README are updated after the T017 gates.

## T017 Gates (2:22:07 PM to 4:10:45 PM EST, alone; `evidence/gates.txt`)

Vendored engine diff against `main`: empty. `sim` diff: `gauntlet.mjs` (1 line), `expectimax2.mjs` (17), the new
`test/lum_berry.test.mjs`. `src` diff: `candidates.py` only. Hashes: `sim_code_hash` sha256:1e88b8f5…f630, `platsim_code_hash`
sha256:f9581685…bf38 (both changed, as expected). Ledger version unchanged at sha256:821f33356f6a61bb (no entry).
Node `npm test`: exit 0, **431 pass, 0 fail** (418 + 13). Full pytest (`--durations=25`): exit 0, **687 passed, 4 xfailed** in
6,358 s (1 h 46 min; 682 + 5). README test counts updated.
