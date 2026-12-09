"""045 acceptance (spec FR-007, FR-012, FR-013, SC-003 to SC-005; research R9), adapted from 044a's script.

usage: uv run python specs/045-drain-heal-offers/scripts/acceptance.py --side SIDE [--workers 16]
       uv run python specs/045-drain-heal-offers/scripts/acceptance.py --compare

Sides (each a quick optimization, run alone; assert_idle refuses while workers or pytest run):
  main        B2 quick on the unchanged code (run before any code change)      -> runs/045-evidence/b2-main
  branch      B2 quick on the branch (heal offers on)                        -> runs/045-evidence/b2-branch
  branch-off  B2 quick on the branch with --no-heal-offers                   -> runs/045-evidence/b2-branch-off
  check-main  quick run on 043's check team's six species, unchanged code (045: 044a's branch run, same code hashes) -> runs/045-evidence/check-main
  check       the same on the branch                                          -> runs/045-evidence/check-branch
  check-off   the same on the branch with --no-heal-offers                   -> runs/045-evidence/check-branch-off
--compare: SC-003 (branch-off equals main, check-off equals check-main, once the volatile fields are removed), FR-012 (branch:
identical winner, levels and sets with no heal or sleep set adopted, or an adopted one and an expected average final level not
higher), and the check-team comparison (recorded, no rule). Writes runs/045-evidence/acceptance-*.json; exit 1 when a rule fails.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "specs" / "019-e4-sampling-spike" / "scripts"))
from common import assert_idle, eastern_now  # noqa: E402  (feature 019 helpers)

EVIDENCE = REPO / "runs" / "045-evidence"
B2_SPECIES = ["garchomp", "infernape", "staraptor", "rotom", "floatzel", "weavile"]
B2_SEED = "014-b2"
CHECK_SPECIES = ["roserade", "blissey", "gliscor", "milotic", "gardevoir", "lucario"]  # 042's and 043's check team
CHECK_SEED = "043-check"
SIDES = {
    "main": ("b2-main", B2_SPECIES, B2_SEED, []),
    "branch": ("b2-branch", B2_SPECIES, B2_SEED, []),
    "branch-off": ("b2-branch-off", B2_SPECIES, B2_SEED, ["--no-heal-offers"]),
    "check-main": ("check-main", CHECK_SPECIES, CHECK_SEED, []),
    "check": ("check-branch", CHECK_SPECIES, CHECK_SEED, []),
    "check-off": ("check-branch-off", CHECK_SPECIES, CHECK_SEED, ["--no-heal-offers"]),
}
FIELD_KINDS = ("heal", "sleep")  # 045: the heal-phase kinds
# Fields that change with every code version (removed before the SC-003 comparison; 042's list).
VOLATILE = ("sim_code_hash", "platsim_code_hash", "repo_commit", "repo_dirty", "divergence_ledger_version",
            "divergence_ledger_file_version", "divergences")
VOLATILE_PROV = ("divergence_ledger_version",)
VOLATILE_PROV_TOP = ("divergence_ledger_file_version",)


def log(m: str) -> None:
    print(f"acceptance: {m}", file=sys.stderr, flush=True)


def optimize(out: Path, species: list[str], seed: str, extra: list[str], workers: int) -> float:
    cmd = [sys.executable, "-m", "platsim.cli", "optimize", *species, "--budget", "quick", "--seed", seed,
           "--workers", str(workers), "--force-new", "--out", str(out), *extra]
    log(f"optimize -> {out.name} {' '.join(extra)}")
    t0 = time.perf_counter()
    p = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit(f"optimize {out.name} failed: {p.stderr[-2000:]}")
    return time.perf_counter() - t0


def strip_volatile(d: dict) -> tuple[dict, dict]:
    d = json.loads(json.dumps(d))
    removed = {}
    for k in VOLATILE:
        if k in d:
            removed[k] = d.pop(k)
    prov = d.get("provenance") or {}
    for k in VOLATILE_PROV_TOP:
        if k in prov:
            removed[f"provenance.{k}"] = prov.pop(k)
    w = prov.get("worker") or {}
    for k in VOLATILE_PROV:
        if k in w:
            removed[f"provenance.worker.{k}"] = w.pop(k)
    opt = prov.get("optimizer") or {}
    req = opt.get("request") or {}
    req.pop("heal_offers", None)  # present only when off (R7): the flag itself is not a difference
    return d, removed


def diff_paths(a, b, path="", out=None, limit=40):
    out = [] if out is None else out
    if len(out) >= limit:
        return out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if a.get(k, "<absent>") != b.get(k, "<absent>"):
                diff_paths(a.get(k, "<absent>"), b.get(k, "<absent>"), f"{path}.{k}", out, limit)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            if x != y:
                diff_paths(x, y, f"{path}[{i}]", out, limit)
    else:
        out.append(path or "<root>")
    return out


def entries(d: Path) -> list[dict]:
    st = json.loads((d / "state.json").read_text())
    return (st["stages"].get("level_search") or {}).get("setup_check") or []


def winner_row(d: Path) -> dict:
    res = json.loads((d / "result.json").read_text())
    st = json.loads((d / "state.json").read_text())
    builds = res["team"]["builds"]
    ent = entries(d)
    return {"dir": d.name, "species": [b["species"] for b in builds],
            "moves": [[m["move"] for m in b["moves"]] for b in builds],
            "items": [b.get("held_item") for b in builds], "levels": [b["start_level"] for b in builds],
            "roles": [b.get("role") for b in builds],
            "clear_rate": res["clear_rate"], "clear_ci95": res["clear_ci95"], "n_runs": res["n_runs"],
            "qualified": res["qualified"], "expected_avg_final_level": res["expected_avg_final_level"],
            "setup_check": [{k: e.get(k) for k in ("slot", "kind", "role", "shape", "weather", "setters", "value", "loss", "score", "big_root", "moves_before", "moves", "item",
                                                    "team_changes", "batches", "n_paired", "clear_rate_setup",
                                                    "clear_rate_current", "p_value", "verdict", "adopted", "result")} for e in ent],
            # entry_s holds one time per played entry (those with n_paired), in entry order
            "heal_entry_seconds": [sec for e, sec in zip([e for e in ent if "n_paired" in e],
                                                          (st.get("timing") or {}).get("setup_check_entries_s") or [])
                                    if e.get("kind") in FIELD_KINDS],
            "adopted": [e for e in ent if e.get("adopted")],
            "timing": st.get("timing"), "entry_seconds": (st.get("timing") or {}).get("setup_check_entries_s"),
            "sim_code_hash": res["sim_code_hash"], "platsim_code_hash": res["platsim_code_hash"]}


def _same(a_d: Path, b_d: Path) -> dict:
    a, _ = strip_volatile(json.loads((a_d / "result.json").read_text()))
    b, _ = strip_volatile(json.loads((b_d / "result.json").read_text()))
    return {"identical_without_volatile": json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True),
            "differences": diff_paths(a, b)}


def compare() -> int:
    out = {"start": eastern_now()}
    ok = True
    for name, (x, y) in {"sc003_b2": ("b2-main", "b2-branch-off"), "sc003_check": ("check-main", "check-branch-off")}.items():
        if (EVIDENCE / x).exists() and (EVIDENCE / y).exists():
            out[name] = _same(EVIDENCE / x, EVIDENCE / y)
            same = out[name]["identical_without_volatile"]
            print(f"SC-003 {y} vs {x}: {'identical' if same else 'DIFFERS ' + str(out[name]['differences'])}", flush=True)
            ok &= same
    main_d, br_d = EVIDENCE / "b2-main", EVIDENCE / "b2-branch"
    if br_d.exists():
        m, b = winner_row(main_d), winner_row(br_d)
        keys = ("species", "moves", "items", "levels")
        identical = all(m[k] == b[k] for k in keys)
        adopted = [e for e in b["adopted"] if e.get("kind") in FIELD_KINDS]
        level_ok = b["expected_avg_final_level"] <= m["expected_avg_final_level"]
        fr012 = (identical and not adopted) or (bool(adopted) and level_ok)
        out["fr012"] = {"identical": identical, "heal_sets_adopted": adopted, "level_main": m["expected_avg_final_level"],
                        "level_branch": b["expected_avg_final_level"], "pass": fr012, "main": m, "branch": b,
                        "extra_wall_s": None}
        print(f"FR-012: winner identical {identical}; heal/sleep sets adopted {len(adopted)}; expected avg final level branch "
              f"{b['expected_avg_final_level']:.2f} vs main {m['expected_avg_final_level']:.2f}; pass {fr012}; "
              f"heal entry seconds {b['heal_entry_seconds']}", flush=True)
        ok &= fr012
    cm, cb = EVIDENCE / "check-main", EVIDENCE / "check-branch"
    if cm.exists() and cb.exists():
        out["check"] = {"main": winner_row(cm), "branch": winner_row(cb)}
        print(f"check team: main levels {out['check']['main']['levels']} avg {out['check']['main']['expected_avg_final_level']:.2f}; "
              f"branch levels {out['check']['branch']['levels']} avg {out['check']['branch']['expected_avg_final_level']:.2f}; "
              f"branch adopted {[(e['slot'], e.get('kind'), e.get('weather') or e.get('shape')) for e in out['check']['branch']['adopted']]}; "
              f"heal entry seconds {out['check']['branch']['heal_entry_seconds']}", flush=True)
    out["pass"] = ok
    out["end"] = eastern_now()
    (EVIDENCE / "acceptance-compare.json").write_text(json.dumps(out, indent=1))
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--side", choices=tuple(SIDES))
    ap.add_argument("--compare", action="store_true")
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args(argv)
    if a.compare:
        return compare()
    if not a.side:
        ap.error("--side or --compare")
    assert_idle()
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    name, species, seed, extra = SIDES[a.side]
    out = {"side": a.side, "start": eastern_now()}
    print(f"start {out['start']} side {a.side}", flush=True)
    d = EVIDENCE / name
    out["wall_s"] = round(optimize(d, species, seed, extra, a.workers), 1)
    out["winner"] = winner_row(d)
    w = out["winner"]
    print(f"{name}: {w['species']} levels {w['levels']} clear {w['clear_rate']:.4f} n {w['n_runs']} avg final "
          f"{w['expected_avg_final_level']:.2f} wall {out['wall_s']} s; timing {w['timing']}", flush=True)
    for e in w["setup_check"]:
        print(f"  check slot {e['slot']} {e.get('kind') or 'setup'} {e.get('shape') or e.get('weather') or ''} {e['moves']} "
              f"item {e.get('item')} value {e.get('value')} -> "
              f"{e.get('verdict') or e.get('result')} n {e.get('n_paired')} adopted {e.get('adopted')}", flush=True)
    out["end"] = eastern_now()
    (EVIDENCE / f"acceptance-{a.side}.json").write_text(json.dumps(out, indent=1))
    print(f"end {out['end']}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
