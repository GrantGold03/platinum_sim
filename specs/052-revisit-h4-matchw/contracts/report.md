# Contract: the runner and its reports

## Command line

```text
uv run python specs/052-revisit-h4-matchw/scripts/rev052.py panel --cand {h4,mw0.1,mw0.25,mw0.5} [--workers 16]
uv run python specs/052-revisit-h4-matchw/scripts/rev052.py summary
```

- `panel` refuses to start if another measurement or suite is running (`assert_idle`).
- An unknown `--cand` is an argparse error.
- Exit codes:
  - `panel` exits 0 when the candidate's report is written, whatever the verdict.
  - It exits non-zero when a control fails: a base rerun differs from 051's side, or H = 4 differs from 047's side.
  - `summary` exits non-zero if any candidate's panel JSON is missing, and names it.

## `runs/052-evidence/panel-<cand>.json`

`{"cand", "policy", "rows": [Row], "verdicts": {"v5": Verdict, "ref": Verdict}, "passes", "controls": [str], "start", "end"}`.
Each Row and Verdict is as in data-model.md.

## `panel-<cand>.md`

- 051's table, plus a "lost at Lucian (cand / v5 / ref)" column.
- The verdict lines for each comparison: the failing teams, the worst team, the gap before and after.
- **Overall: PASS** or **FAIL**.
- The controls run.

## `summary.md/json`

- One row per candidate.
- The passing list.
- The best candidate under R5, or "none passes".
