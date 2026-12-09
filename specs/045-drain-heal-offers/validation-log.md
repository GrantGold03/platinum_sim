# Validation log: 045 (drain, heal and sleep-set offers)

## T001 to T002: pre-feature evidence (2026-12-09 11:25 AM EST)

- Branch `045-drain-heal-offers` from `main` d1a7f5d; the branch's code equals `main` (only spec docs and FUTURE-FEATURES changed).
- Hashes on `main` today: platsim sha256:59a500595bb422d7..., sim sha256:7466511727d37822...; ledger sha256:5fb6fea51f6ce310.
- **The `main` sides are 044a's branch runs** (`runs/044-evidence/b2-branch`, `check-branch`), copied to `runs/045-evidence/b2-main`
  and `check-main`: their result.json carries the same platsim and sim code hashes as `main` today (checked 11:24 AM), and `git diff
  --name-only 288061e HEAD` lists no file outside specs and the docs; same request (B2 quick seed `014-b2`; check team seed
  `043-check`; offers on). This saves two quick runs (about 25 minutes).
  - B2: Garchomp, Infernape, Staraptor, Rotom, Floatzel, Weavile at 52/51/50/50/50/53, expected average final level 51.69, nothing
    adopted in the role check.
  - Check team: Roserade, Blissey, Gliscor, Milotic, Gardevoir, Lucario at 58/57/58/59/58/55, 58.06; Milotic's 043 role set adopted
    (slot 4).
- `scripts/acceptance.py` adapted from 044a's (`runs/045-evidence`, `--no-heal-offers`, the heal-phase kinds `heal` and `sleep`).
- Copies: `evidence/pre/acceptance-main.json`, `evidence/pre/acceptance-check-main.json`.

## T003 to T013: implementation (2026-12-09, 11:26 AM to 12:06 PM EST)

- T004: `tests/fixtures/heal_offers_off_summaries.json` captured at 11:26 AM on the unchanged code (Garchomp; Milotic, Blissey,
  Gardevoir, Roserade; Lv 55).
- Offers at Lv 55 on the check team: Roserade Leech Seed (0.970) and Ingrain (0.325); Milotic Aqua Ring (0.325); Gardevoir Wish
  (0.5); Blissey sleep set Sing + Dream Eater (0.591); Gliscor, Lucario none. **Gardevoir has no sleep set at Lv 55**: it learns
  Hypnosis only at Lv 60 (the research count was at Lv 100); at Lv 100 its sleep offer is Hypnosis. B2: no member has an offer.
- Planned order on the check team's baseline: Roserade Leech Seed (score 0.952), Gardevoir Wish (0.462), Blissey sleep set
  (0.389), Milotic Aqua Ring (0.325).
- Found in implementation: `is_attack` is False for Dream Eater (an excluded effect), so the heal phase counts it as an attack
  explicitly (`_is_heal_attack`). 044a's switch-off test (`field_offers=False` reproduces 043's summaries) now also passes
  `heal_offers=False`: each switch turns off only its own phase (FR-007), so 043's candidates need both off.
- Tests (alone): `test_heal_offers.py` 17 passed; with `test_field_offers.py`, `test_role_offers.py`,
  `test_marginal_coverage.py` 122 passed (after the 044a test change); `test_field_offers.py::test_switch_off...` and
  `tests/integration/test_optimize_small.py` 2 passed in 29 min 19 s, exit 0 (12:05 PM).
