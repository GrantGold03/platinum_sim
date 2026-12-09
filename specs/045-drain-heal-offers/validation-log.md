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
