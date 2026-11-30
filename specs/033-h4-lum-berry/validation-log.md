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
