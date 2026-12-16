"""051: the Full Restore weight (wFR) grid and panel, with the no-progress count (spec US1, US3; research R4, R5).

usage: uv run python specs/051-do-nothing-loops/scripts/fr051.py count-check   # v5 on heal's first 200 seeds; top matchups
       uv run python specs/051-do-nothing-loops/scripts/fr051.py grid          # stall, heal, b2thr: v5, ref, 4 weights
       uv run python specs/051-do-nothing-loops/scripts/fr051.py panel --w W   # the other five teams; both verdicts

Reuses research/v5-retune/r0_baseline.py (seeds "v5-r0|<team>", run_side, team_requests) with its side cache pointed at
runs/051-evidence/sides/, and 050's levels.py (steps.json, change, setting_verdict, load_side). v5's and the reference's reruns
must equal 047's cached sides gauntlet for gauntlet (the identity check; the code hash changed with the new key).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "research" / "v5-retune"))
import r0_baseline as R0  # noqa: E402


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


NP = _load("noprog", HERE / "noprog.py")
L = _load("levels050", REPO / "specs/050-v5-register/scripts/levels.py")

OUT = REPO / "runs" / "051-evidence"
SIDES = OUT / "sides"
C047 = REPO / "runs" / "047-evidence" / "sides"
REF = L.REF  # expectimax2-v4?kPly2=2
V5 = L.V5_CAND  # expectimax2-v4?kPly2=2&hitClear=1&horizon=1 (= expectimax2-v5, 050)
GRID_W = ("0.25", "0.5", "0.75", "1.0")  # FR-008, research R2
GRID_TEAMS = ("stall", "heal", "b2thr")
N = L.N
TIE = 0.05  # FR-009: ties within 0.05 of a level go to the weight nearest 0.1


def cand(w: str) -> str:
    return f"{V5}&wFR={w}"


# ---------------------------------------------------------------- the count, added to R0's per-chunk reduction

_orig_reduce = R0.reduce_logs


def reduce_logs(rs: list[dict], c: dict) -> None:
    """R0's counts, plus `-immune` with the failures (FR-002) and the no-progress stretches (FR-001)."""
    _orig_reduce(rs, c)
    acc = c.setdefault("noprog", {"min_len": NP.MIN_LEN, "stretches": 0, "turns": 0, "matchups": {}})
    for r in rs:
        logs = r.get("log") or []
        for lines in logs:
            for i, line in enumerate(lines):
                parts = line.split("|")
                if len(parts) > 3 and parts[1] == "move" and parts[2].startswith("p1"):
                    nxt = lines[i + 1].split("|") if i + 1 < len(lines) else []
                    if len(nxt) > 1 and nxt[1] == "-immune":
                        c["failed"][parts[3]] += 1
        trainers = [b["trainer"] for b in r["battles"]]
        for b, lines in enumerate(logs):
            for s in NP.stretches(lines):
                acc["stretches"] += 1
                acc["turns"] += s["length"]
                k = "|".join((trainers[b] if b < len(trainers) else "?", s["player_active"] or "-", s["trainer_active"] or "-"))
                m = acc["matchups"].setdefault(k, [0, 0])
                m[0] += 1
                m[1] += s["length"]


R0.reduce_logs = reduce_logs  # run_side looks the name up in its module at call time


def top_matchups(side: dict, k: int = 10) -> list[list]:
    m = side["counts"].get("noprog", {}).get("matchups", {})
    return [[*key.split("|"), v[0], v[1]] for key, v in sorted(m.items(), key=lambda kv: (-kv[1][1], kv[0]))[:k]]


def noprog_row(side: dict) -> dict:
    npg = side["counts"].get("noprog", {})
    n = side["n"]
    return {"stretches_per_g": round(npg.get("stretches", 0) / n, 3), "turns_per_g": round(npg.get("turns", 0) / n, 3),
            "failed": sum(side["counts"].get("failed", {}).values())}


# ---------------------------------------------------------------- runs


def run(pool, team: str, policy: str, n: int = N) -> dict:
    e = R0.run_side(pool, team, R0.team_requests(team), policy, n)
    e["key"] = policy
    return e


def identity(team: str, policy: str, side: dict) -> None:
    old = L.load_side(C047, team, policy)
    if old is None:
        raise RuntimeError(f"no 047 cache for {policy} on {team}")
    if old["first_seeds"] != side["first_seeds"] or old["cleared"] != side["cleared"]:
        bad = sum(a != b for a, b in zip(old["cleared"], side["cleared"]))
        raise RuntimeError(f"identity FAILED: {policy} on {team} differs from 047's cache ({bad} gauntlets)")
    print(f"identity ok: {policy} on {team} equals 047's cache ({sum(side['cleared'])}/{side['n']})", flush=True)


def bases(pool, team: str) -> tuple[dict, dict]:
    v5, ref = run(pool, team, V5), run(pool, team, REF)
    identity(team, V5, v5)
    identity(team, REF, ref)
    return v5, ref


def rows_for(team: str, c: dict, v5: dict, ref: dict, st: dict) -> dict:
    a, b = L.change(team, c, v5, st), L.change(team, c, ref, st)
    return {"team": team, "vs_v5": a, "vs_ref": b, "noprog": noprog_row(c), "noprog_v5": noprog_row(v5),
            "speed": c["gauntlets_per_s"], "speed_v5": v5["gauntlets_per_s"], "top": top_matchups(c, 5),
            "top_v5": top_matchups(v5, 5)}


def fmt_lv(r: dict) -> str:
    return f"{r['cand']:.4f} vs {r['base']:.4f}: {r['levels']:+.3f} [{r['levels_ci95'][0]:+.3f}, {r['levels_ci95'][1]:+.3f}]" + \
        (" ~" if r["approx"] else "")


def write_md(path: Path, title: str, lines: list[str]) -> None:
    path.write_text("\n".join([f"# {title}", "", f"Written {R0.eastern_now()}; {N} paired gauntlets per team, Shift, decomp-ai, "
                               "R0 seeds. Levels from runs/050-evidence/steps.json (~ = approximate: a gain, or stall's "
                               "step measured one level up).", "", *lines, ""]))


def table(rows: list[dict]) -> list[str]:
    out = ["| team | weight | vs v5 (levels, 95%) | vs reference (levels, 95%) | no-progress stretches / turns per gauntlet "
           "(v5) | failed moves (v5) | gauntlets/s (v5) |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| {r['team']} | {r['w']} | {fmt_lv(r['vs_v5'])} | {fmt_lv(r['vs_ref'])} | "
                   f"{r['noprog']['stretches_per_g']} / {r['noprog']['turns_per_g']} ({r['noprog_v5']['stretches_per_g']} / "
                   f"{r['noprog_v5']['turns_per_g']}) | {r['noprog']['failed']} ({r['noprog_v5']['failed']}) | "
                   f"{r['speed']} ({r['speed_v5']}) |")
    return out


def choose(rows: list[dict]) -> tuple[str | None, list[str]]:
    """FR-009: qualify = every grid team's interval lower end >= -0.5 against both bases; then the highest stall levels vs v5;
    ties within 0.05 of a level go to the weight nearest 0.1."""
    why, ok = [], []
    for w in GRID_W:
        rs = [r for r in rows if r["w"] == w]
        low = min(min(r["vs_v5"]["levels_ci95"][0], r["vs_ref"]["levels_ci95"][0]) for r in rs)
        stall = next(r for r in rs if r["team"] == "stall")["vs_v5"]["levels"]
        q = low >= L.LIMIT
        why.append(f"wFR {w}: lowest interval end {low:+.3f} ({'qualifies' if q else 'fails'}); stall vs v5 {stall:+.3f}")
        if q:
            ok.append((w, stall))
    if not ok:
        return None, why + ["No weight qualifies: the weight stays 0.1 (FR-009)."]
    best = max(s for _, s in ok)
    pick = min((w for w, s in ok if s >= best - TIE), key=lambda w: abs(float(w) - 0.1))
    return pick, why + [f"Chosen: wFR {pick} (best stall {best:+.3f}; ties within {TIE} go to the weight nearest 0.1)."]


def grid(workers: int | None) -> int:
    from platsim.sim.pool import WorkerPool

    R0.SIDES = SIDES
    OUT.mkdir(parents=True, exist_ok=True)
    st = L.steps()
    rows = []
    with WorkerPool(workers) as pool:
        R0.log(f"051 grid: start {R0.eastern_now()}; pool {pool.size}, sim_code_hash {pool.sim_code_hash}")
        for team in GRID_TEAMS:
            v5, ref = bases(pool, team)
            for w in GRID_W:
                c = run(pool, team, cand(w))
                rows.append({"w": w, **rows_for(team, c, v5, ref, st)})
                r = rows[-1]
                print(f"{team} wFR {w}: vs v5 {fmt_lv(r['vs_v5'])}; vs ref {fmt_lv(r['vs_ref'])}; noprog {r['noprog']} "
                      f"(v5 {r['noprog_v5']})", flush=True)
        R0.log(f"051 grid: end {R0.eastern_now()}")
    pick, why = choose(rows)
    (OUT / "grid.json").write_text(json.dumps({"rows": rows, "choice": pick, "why": why, "end": R0.eastern_now()}, indent=1))
    tops = [f"- {r['team']} wFR {r['w']}: " + "; ".join(f"{t[0]} {t[1]} vs {t[2]} {t[4]} turns" for t in r["top"]) for r in rows]
    tops += [f"- {t} v5: " + "; ".join(f"{x[0]} {x[1]} vs {x[2]} {x[4]} turns" for x in next(r for r in rows if r["team"] == t)["top_v5"])
             for t in GRID_TEAMS]
    write_md(OUT / "grid.md", "051 grid: the Full Restore weight on stall, heal and b2thr",
             [*table(rows), "", "## Choice (FR-009)", "", *[f"- {x}" for x in why], "", "## Top no-progress matchups", "", *tops])
    print("\n".join(why))
    return 0


def panel(w: str, workers: int | None) -> int:
    from platsim.sim.pool import WorkerPool

    R0.SIDES = SIDES
    st = L.steps()
    rows = []
    with WorkerPool(workers) as pool:
        R0.log(f"051 panel wFR {w}: start {R0.eastern_now()}; pool {pool.size}, sim_code_hash {pool.sim_code_hash}")
        for team in R0.TEAM_ORDER:
            v5, ref = bases(pool, team)
            c = run(pool, team, cand(w))
            rows.append({"w": w, **rows_for(team, c, v5, ref, st)})
            r = rows[-1]
            print(f"{team}: vs v5 {fmt_lv(r['vs_v5'])}; vs ref {fmt_lv(r['vs_ref'])}; noprog {r['noprog']} (v5 {r['noprog_v5']})",
                  flush=True)
        R0.log(f"051 panel: end {R0.eastern_now()}")
    verdicts = {b: L.setting_verdict([r[f"vs_{b}"] for r in rows]) for b in ("v5", "ref")}
    low = {b: min(r[f"vs_{b}"]["levels_ci95"][0] for r in rows) for b in ("v5", "ref")}
    passes = all(v["passes"] for v in verdicts.values())
    (OUT / "panel.json").write_text(json.dumps({"w": w, "rows": rows, "verdicts": verdicts, "lowest_interval_end": low,
                                                "passes": passes, "end": R0.eastern_now()}, indent=1))
    vl = [f"- **Against {'v5' if b == 'v5' else 'the reference'}:** worst {v['worst_team']} {v['worst_levels']:+.3f} of a level; "
          f"no team past -0.5: {v['no_team_fails']}; lowest interval end {low[b]:+.3f}; stall gap {v['gap_base']} -> {v['gap_cand']} "
          f"(narrows: {v['gap_narrows']}); passes: {v['passes']}" for b, v in verdicts.items()]
    write_md(OUT / "panel.md", f"051 panel: wFR {w} on the eight R0 teams",
             [*table(rows), "", "## Verdict (the owner's rule, both ways; clarify Q2)", "", *vl,
              f"- **Overall:** {'PASS' if passes else 'FAIL'}"])
    print("\n".join(vl), f"\noverall {'PASS' if passes else 'FAIL'}")
    return 0


def count_check(workers: int | None) -> int:
    """US1 scenario 4's positive control, small: v5 on heal's first 200 seeds; Gardevoir vs Alakazam (Lucian) expected on top."""
    from platsim.sim.pool import WorkerPool

    R0.SIDES = OUT / "count-check"
    with WorkerPool(workers) as pool:
        e = run(pool, "heal", V5, 200)
    print(json.dumps(noprog_row(e)), flush=True)
    for t in top_matchups(e, 10):
        print("  ", t)
    hit = any(t[0] == "lucian" and t[1] == "GARDEVOIR" and t[2] == "ALAKAZAM" for t in top_matchups(e, 10))
    print("Gardevoir vs Alakazam (Lucian) among the top matchups:", hit)
    return 0 if hit else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mode", choices=("count-check", "grid", "panel"))
    ap.add_argument("--w", default=None)
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args(argv)
    R0.assert_idle()
    if a.mode == "count-check":
        return count_check(a.workers)
    if a.mode == "grid":
        return grid(a.workers)
    if a.w is None:
        ap.error("panel needs --w")
    return panel(a.w, a.workers)


if __name__ == "__main__":
    sys.exit(main())
