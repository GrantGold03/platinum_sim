# Validation log: feature 034 H4, Choice items

Branch `034-h4-choice-items` from `main` df14184, main checkout. Times US Eastern, read from the clock.

## T001 Setup (10:35 AM EST, 2026-12-01)

`git diff --stat main -- src sim tests pyproject.toml`: 0 lines. Before-values:

```
sim_code_hash platsim_code_hash: sha256:1e88b8f59e89b391550015c4f3e42a53bc1f81037dd3d679ae40eb5bdb42f630 sha256:f9581685f7089270a70d2545044379410d0e90545556b5ad93671e227c61bf38
divergence_ledger_version: sha256:821f33356f6a61bb
```

Scripts under `scripts/` (from 033): `acceptance.py` (`runs/034-evidence`, seed `034-ident`, `NEW_ITEMS` = the three Choice
items), `attribution.py` (pre-feature extras unchanged; new extras only of kind `choice_item` held with `choice_specs`; an
appended-items list may only gain `choice_specs` at its end), `equal_levels.py` (master `034-equal|B2`), `hand_check.py`
(trailing Specs and the `choice_item` extra or its drop reason per B2 member), `paired_policies.py`, `one_gauntlet.py`. All load;
the hand check runs on `main`'s code.

## T002 Pre-feature side (10:35:16 to 10:49:08 AM EST, alone, exit 0; code identical to `main` df14184)

B2 quick (`--seed 014-b2`): Garchomp, Infernape, Staraptor, Rotom, Floatzel, Weavile at 52/50/51/50/50/53, clear 0.9280
[0.9019, 0.9475], n 500, 2 attempts, 659 s; no Choice holder; identical to 033's winner. Identity evaluations under
`runs/034-evidence/ident-main/`; snapshot of 36 member variants in `evidence/candidates-main.json`; candidate generation 1.9 s,
team build 6.8 s. Copies in `evidence/pre/`.

## T003 The Specs team and the switch-off reference (10:50 AM EST, `main`'s code)

`evidence/b2-specs.json`: the B2 winner with Rotom's Wise Glasses replaced by Choice Specs (passes validation). One full-log
gauntlet of it with plain `expectimax2-v4`, master `034-switchoff`: cleared, 5 battles, 784 lines, Rotom moves 4 times; saved as
`evidence/switchoff-main.json`.
