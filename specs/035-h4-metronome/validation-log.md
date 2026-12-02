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

## T004, T005 Engine against game; the correction (4:37 PM EST)

`sim/test/metronome.test.mjs` part 1 on Showdown as vendored (first run: a test-setup error, Garchomp knocked out by Milotic's Ice
Beam before the count built; fixed: both sides healed before each use, the foe replies with Mirror Coat). Same as the game: the count
0, 1, 2 on repeats; a different move or a status move in between resets; a switch resets. **Different**: after a miss on the repeated
move the engine gave 2 then 0 (the game: 1, then 2); after 13 repeats the engine gave 12 (the game: 10).

The miss case can occur in League play, so (owner's decision) it is **corrected**: `sim/item_patches.mjs` replaces the `metronome`
condition's count rule with the game's at load (registered in `prepareDex` next to the AI patches; the vendored engine untouched);
the cap comes with the same rule. Ledger entry `mech-metronome-count` (`src/platsim/divergence/mechanics.py`, resolution
corrected), the ledger regenerated with `platsim divergences`: 78 entries, version **sha256:4e4ef950762e7d6d** (was 821f3335…);
`tests/integration/test_divergences.py` 5 passed. After the patch: the miss case gives 1 then 2 and the cap 10, both now asserted
(they failed before the patch: the control). `replay.test.mjs` 3/3 with the patch (teams without Metronome unaffected). The
switch-off reference re-recorded on the patched engine (`evidence/switchoff-patched.json`): identical to `main`'s (no missed repeat
in that gauntlet). The damage-step check (part 1's last case) needs T006's code and runs there.

## T006 to T009 The player models the count (4:40 PM EST)

- T006: `metMove`/`metCount` per Pokemon (root: the live `metronome` volatile of a holder, cleared when the option is off);
  `execMove`: +1 up to 10 on the remembered move, else 0 and remembered; a miss branch and an immunity take the rise back;
  `doSwitch` clears; the damage input uses the model's count; the damage-cache key and the signature gain the count only for a
  holder with a remembered move. T007: `CANDIDATE_KEYS.metronome`.
- T008: part 2, **10/10 pass** for the whole file (repeats give 0, 1, 2 and a count-2 table above count 0; another move resets; a
  miss keeps the count, a hit raises it; a switch resets; a live count reaches the root; a non-holder never counts; the option off
  leaves no state and nothing in the signature; the option parses). Part 1's damage-step case now runs: the engine's damage on the 2nd
  and 4th repeats is one of the game's rolls at counts 1 and 3, and outside the count-0 rolls at least once (the control); the
  multiplier's step and rounding match. A test error on the way: the check read the foe's HP before the helper healed it (fixed).
- T009: `replay` + `expectimax2` + `choice_items` 28/28 (replay byte-identical). Switch-off: `metronome=0` identical to the
  patched-engine reference (T005); the model-on log differs on this seed (843 lines vs 794), so the check discriminates. Greedy:
  no code change (its damage reads the live count as before).

## T010 Player check (4:40:33 to 4:53:47 PM EST, alone; Shift; `035-fresh1`; the patched engine) — **pass, a supported gain**

| Run | Team | A (count model) | B (`metronome=0`) | only A / only B | exact McNemar p | gauntlets/s A / B |
|---|---|---|---|---|---|---|
| pairing control (`--self`) | b2-metronome | 0.9570 | 0.9570 | 0 / 0 | 1 | 14.06 / 14.62 |
| check | b2-metronome | 0.9570 | 0.9425 | **51 / 22** | **0.0009** | 14.06 / 13.48 |
| conditions control | ref (no Metronome) | 0.9780 | 0.9780 | 0 / 0 | 1 | 14.04 / 14.25 |

The model clears the Metronome team more often, supported at alpha 0.05 (verdict A): the first supported gain from a player model in
the H4 series. No second set needed (it does not lean against). No slowdown. The count model stays on by default.

## T011 to T013 The optimizer offers Metronome (4:54 to 5:11 PM EST)

- T011: `BOOST_REPEATED_EFFECT`; `extra_item_candidates` appends Metronome last (after the Choice items) for every set with an attack.
- T012: `tests/unit/test_metronome.py` (2 tests: last for a set with an attack, after Specs on Rotom's set, absent without an attack; the
  36-member snapshot gains only a trailing `metronome`, 0 defects). Pins updated to ignore it: `test_choice_items.py` (`_no_035`),
  `test_lum_berry.py`, `test_kings_rock.py`, `test_shell_bell.py`, `test_resist_berries.py`, `test_h4_items.py`. 57 passed.
- T013: hand check: Metronome last in every set with an attack (Garchomp 6/6, Infernape 6/6, Staraptor 5/5, Rotom 3/3, Floatzel 6/6,
  Weavile 6/6); dead moves in B2 extras 18 (unchanged); team build 7.2 s. Fast suite (4:58:54 to 5:11:14 PM EST): exit 0, **661 passed,
  32 deselected, 4 xfailed** (659 + 2).

## T014, T015 Acceptance on the branch (5:11:28 to 5:31:11 PM EST, alone, exit 0)

- B2 quick: the **identical winner** to `main`'s (52/50/51/50/50/53, clear 0.9280); **Metronome holders: none** (offered, not chosen).
  Screen: `main` 345 teams, branch 377 (32 more; item deviations 248); overlap 345 of 345; wall 693 s vs 638 s on `main`.
- Identity evaluations: identical apart from the volatile provenance fields (teams without Metronome: the engine patch does not
  touch them).
- Attribution over the 36 snapshot members: every difference `appended` (Metronome last); **0 defects**; extras 287 -> 287; dead moves
  67 -> 67.
- Equal levels at [52, 50, 51, 50, 50, 53], 2,000 pairs: both 0.9450, 0 / 0, p 1; level difference +0.00. Team build 7.4 s.

**T015 merge rule: pass.** No member took Metronome.

## T016 Docs (5:31 PM EST)

README: the player description (the Metronome count), the item list (Metronome, 035), "the H4 series is done", the 035 block.
FUTURE-FEATURES: H4 Metronome done, the series complete, one observation (a Metronome Garchomp team cleared 0.957 in the player check
while B2 quick kept Sitrus; not like for like). RUN-STATE START HERE: the 035 block. Test counts after T017.

## T017 Gates (5:32:00 PM to 7:19:57 PM EST, alone; `evidence/gates.txt`)

Vendored engine diff against `main`: empty. `sim` diff: `gamedata.mjs` (the patch registered), `gauntlet.mjs`, the new
`item_patches.mjs`, `expectimax2.mjs`, the new test. `src` diff: `divergence/mechanics.py` (the ledger entry), `candidates.py`. `data`
diff: `divergences.json` (the entry, the version). Hashes: `sim_code_hash` sha256:119de5d2…6b97, `platsim_code_hash` sha256:066fa892…5e28;
ledger version sha256:4e4ef950762e7d6d. Node `npm test`: exit 0, **459 pass, 0 fail** (449 + 10). Full pytest: exit 0, **693 passed, 4
xfailed** in 6,313 s (1 h 45 min; 691 + 2). README test counts updated.
