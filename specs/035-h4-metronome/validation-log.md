# Validation log: feature 035 H4, Metronome

Branch `035-h4-metronome` from `main` 81a5fe5, main checkout. Times US Eastern, read from the clock.

## Spec Kit stages (2026-12-01)

specify; clarify (1 question: correct a League-relevant engine difference, accept the rest); the spec corrected on today's player
(it already passes the live count, unchanged through the look-ahead, 0 after a switch); plan; tasks; analyze (3 findings applied: the
option off clears the live count at the root; re-record the switch-off reference if the engine is patched; the immunity case).

## T001 Setup (4:17 PM EST)

`git diff --stat main -- src sim tests data pyproject.toml`: 0 lines. Before-values:

```
sim_code_hash platsim_code_hash: sha256:67dacb44404511fa1b0d975b757fb88f4a5c7586040365e09600512d3f5e42f5 sha256:b4fafaf0f074c29c2d6c8682423978ac514c571cff7f9a08065bbe964ebb1f4b
divergence_ledger_version: sha256:821f33356f6a61bb
```

Scripts under `scripts/` (from 034): `acceptance.py` (`runs/035-evidence`, seed `035-ident`, `NEW_ITEMS = {metronome}`),
`attribution.py` (every extra unchanged, no new extras; an appended-items list may only gain `metronome` at its end),
`equal_levels.py` (master `035-equal|B2`), `hand_check.py`, `paired_policies.py`, `one_gauntlet.py`, and new `repeats.py`
(from 033's `exposure.py`: per member, uses that repeat its previous move in a battle; self-test on a hand-made log passed).

## T002 Pre-feature side (4:17:54 to 4:31:28 PM EST, alone, exit 0; code identical to `main` 81a5fe5)

B2 quick: Garchomp, Infernape, Staraptor, Rotom, Floatzel, Weavile at 52/50/51/50/50/53, clear 0.9280, 638 s; no Metronome holder;
identical to 034's winner. Identity evaluations and the 36-member snapshot as in 034. Copies in `evidence/pre/`.

## T003 The Metronome holder and the switch-off reference (`main`'s code)

`repeats.py`, 200 gauntlets of the B2 winner under Shift, master `035-repeats`, full logs (996 battles, 192 cleared): repeats of the
member's previous move: **Garchomp 1,302 of 3,755 uses**, Infernape 557 / 1,555, Weavile 521 / 1,485, Floatzel 113 / 613, Rotom 99 /
334, Staraptor 75 / 450. Garchomp holds Metronome in place of its Sitrus Berry (`evidence/b2-metronome.json`, validates). Switch-off
reference: one full-log gauntlet of it with plain `expectimax2-v4`, master `035-switchoff`, saved as `evidence/switchoff-main.json`.
