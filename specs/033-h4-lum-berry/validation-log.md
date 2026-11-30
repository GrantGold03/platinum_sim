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
