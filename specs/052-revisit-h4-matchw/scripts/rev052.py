"""052: H = 4 and matchW <= 0.5 on the eight R0 teams, judged against v5 and the reference (spec FR-001 to FR-006).

usage: uv run python specs/052-revisit-h4-matchw/scripts/rev052.py panel --cand {h4,mw0.1,mw0.25,mw0.5} [--workers 16]
       uv run python specs/052-revisit-h4-matchw/scripts/rev052.py summary

Built on 051's fr051.py (its no-progress reduction, run, rows_for, table) and 050's levels.py (change, gap, steps). v5's and
the reference's sides are 051's, reused when the code hash matches (research R2); otherwise rerun here and required to equal
051's. H = 4 on stall, heal and rain must equal 047's grid sides (R3). The verdict judges the ref team on a supported loss only
(clarify Q1, R4).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


F = _load("fr051", REPO / "specs/051-do-nothing-loops/scripts/fr051.py")  # patches R0.reduce_logs (noprog, -immune)
R0, L = F.R0, F.L

OUT = REPO / "runs" / "052-evidence"
SIDES = OUT / "sides"
C051 = REPO / "runs" / "051-evidence" / "sides"
C047 = REPO / "runs" / "047-evidence" / "sides"
V5, REF, N, LIMIT = L.V5_CAND, L.REF, L.N, L.LIMIT
HC = "expectimax2-v4?kPly2=2&hitClear=1"
CANDS = {"h4": f"{HC}&horizon=4", "mw0.1": f"{V5}&matchW=0.1", "mw0.25": f"{V5}&matchW=0.25", "mw0.5": f"{V5}&matchW=0.5"}
SPEED_ORDER = ("h4", "mw0.1", "mw0.25", "mw0.5")  # R5's tie-break: faster first (H = 4, then the lower weight)
H4_CONTROL_TEAMS = ("stall", "heal", "rain")
TIE = 0.05
REF_TEAM = "ref"


# ---------------------------------------------------------------- the verdict (pure; FR-006, clarify Q1, research R4/R5)


def team_fails(r: dict) -> bool:
    """The point estimate below -0.5 of a level; the ref team only on a supported loss (interval upper end below -0.5)."""
    if r["team"] == REF_TEAM:
        return r["levels_ci95"][1] < LIMIT
    return r["levels"] < LIMIT


def verdict(rows: list[dict]) -> dict:
    gb, gc = L.gap(rows, "base"), L.gap(rows, "cand")
    worst = min(rows, key=lambda r: r["levels"])
    fails = [r["team"] for r in rows if team_fails(r)]
    narrows = None if gb is None else gc < gb
    return {"fails": fails, "worst_team": worst["team"], "worst_levels": worst["levels"], "gap_base": gb, "gap_cand": gc,
            "gap_narrows": narrows, "passes": not fails and narrows is True,
            "complete": len(rows) == len(R0.TEAM_ORDER)}


def overall(verdicts: dict) -> bool:
    return all(v["passes"] for v in verdicts.values())


def stall_v5(panel: dict) -> float:
    return next(r for r in panel["rows"] if r["team"] == "stall")["vs_v5"]["levels"]


def best(panels: dict[str, dict]) -> str | None:
    """The passing candidate with the largest stall change against v5; ties within 0.05 go to the faster one (R5)."""
    ok = [c for c in SPEED_ORDER if c in panels and panels[c]["passes"]]
    if not ok:
        return None
    top = max(stall_v5(panels[c]) for c in ok)
    return next(c for c in ok if stall_v5(panels[c]) >= top - TIE)


# ---------------------------------------------------------------- runs


def same_play(a: dict, b: dict) -> int:
    """The number of gauntlets that differ (clears), or -1 if the seeds do not pair."""
    if a["first_seeds"] != b["first_seeds"]:
        return -1
    return sum(x != y for x, y in zip(a["cleared"], b["cleared"]))


def bases(pool, team: str, controls: list[str]) -> tuple[dict, dict]:
    out = []
    for pol in (V5, REF):
        old = L.load_side(C051, team, pol)
        if old is None:
            raise RuntimeError(f"no 051 side for {pol} on {team}")
        if old.get("sim_code_hash") == pool.sim_code_hash:
            out.append(old)
            continue
        new = F.run(pool, team, pol)
        d = same_play(new, old)
        if d != 0:
            raise RuntimeError(f"control FAILED: {pol} on {team} rerun differs from 051's side ({d})")
        controls.append(f"{pol} on {team}: rerun (hash changed) equals 051's side")
        out.append(new)
    return out[0], out[1]


def h4_control(team: str, side: dict, controls: list[str]) -> None:
    old = L.load_side(C047, team, CANDS["h4"])
    if old is None:
        raise RuntimeError(f"no 047 H = 4 side on {team}")
    d = same_play(side, old)
    if d != 0:
        raise RuntimeError(f"control FAILED: h4 on {team} differs from 047's side ({d})")
    msg = f"control ok: h4 on {team} equals 047 ({sum(side['cleared'])}/{side['n']})"
    controls.append(msg)
    print(msg, flush=True)


def lucian(side: dict) -> int:
    return int(side.get("lost_at", {}).get("lucian", 0))


def table(rows: list[dict]) -> list[str]:
    out = F.table(rows)
    out[0] += " lost at Lucian (cand / v5 / ref) |"
    out[1] += "---|"
    for i, r in enumerate(rows, start=2):
        out[i] += f" {r['lucian'][0]} / {r['lucian'][1]} / {r['lucian'][2]} |"
    return out


def verdict_lines(verdicts: dict) -> list[str]:
    return [f"- **Against {'v5' if b == 'v5' else 'the reference'}:** worst {v['worst_team']} {v['worst_levels']:+.3f} of a "
            f"level; failing teams: {', '.join(v['fails']) or 'none'}; stall gap {v['gap_base']} -> {v['gap_cand']} "
            f"(narrows: {v['gap_narrows']}); passes: {v['passes']}" for b, v in verdicts.items()]


def panel(cand: str, workers: int | None) -> int:
    from platsim.sim.pool import WorkerPool

    pol = CANDS[cand]
    R0.SIDES = SIDES
    OUT.mkdir(parents=True, exist_ok=True)
    st = L.steps()
    rows, controls, start = [], [], R0.eastern_now()
    with WorkerPool(workers) as pool:
        R0.log(f"052 panel {cand} ({pol}): start {start}; pool {pool.size}, sim_code_hash {pool.sim_code_hash}")
        reused = all((L.load_side(C051, t, p) or {}).get("sim_code_hash") == pool.sim_code_hash
                     for t in R0.TEAM_ORDER for p in (V5, REF))
        controls.append(f"bases {'reused' if reused else 'partly rerun'} (hash {pool.sim_code_hash})")
        print(controls[-1], flush=True)
        for team in R0.TEAM_ORDER:
            v5, ref = bases(pool, team, controls)
            c = F.run(pool, team, pol)
            if cand == "h4" and team in H4_CONTROL_TEAMS:
                h4_control(team, c, controls)
            r = {"w": cand, **F.rows_for(team, c, v5, ref, st), "lucian": [lucian(c), lucian(v5), lucian(ref)]}
            rows.append(r)
            print(f"{team}: vs v5 {F.fmt_lv(r['vs_v5'])}; vs ref {F.fmt_lv(r['vs_ref'])}; noprog {r['noprog']} "
                  f"(v5 {r['noprog_v5']}); speed {r['speed']} (v5 {r['speed_v5']})", flush=True)
        R0.log(f"052 panel {cand}: end {R0.eastern_now()}")
    verdicts = {b: verdict([r[f"vs_{b}"] for r in rows]) for b in ("v5", "ref")}
    passes = overall(verdicts)
    (OUT / f"panel-{cand}.json").write_text(json.dumps({"cand": cand, "policy": pol, "rows": rows, "verdicts": verdicts,
                                                         "passes": passes, "controls": controls, "start": start,
                                                         "end": R0.eastern_now()}, indent=1))
    vl = verdict_lines(verdicts)
    F.write_md(OUT / f"panel-{cand}.md", f"052 panel: {cand} (`{pol}`) on the eight R0 teams",
               [*table(rows), "", "## Verdict (FR-006; the ref team on a supported loss only, clarify Q1)", "", *vl,
                f"- **Overall:** {'PASS' if passes else 'FAIL'}", "", "## Controls", "", *[f"- {x}" for x in controls]])
    print("\n".join(vl), f"\noverall {'PASS' if passes else 'FAIL'}", flush=True)
    return 0


def summary() -> int:
    panels, missing = {}, []
    for c in SPEED_ORDER:
        f = OUT / f"panel-{c}.json"
        if f.exists():
            panels[c] = json.loads(f.read_text())
        else:
            missing.append(c)
    if missing:
        print(f"missing panels: {', '.join(missing)}", file=sys.stderr)
        return 1
    pick = best(panels)
    lines = ["| candidate | verdict | stall vs v5 (levels) | worst vs v5 | worst vs reference | failing teams (v5 / ref) | "
             "gauntlets/s, mean over teams (v5) |", "|---|---|---|---|---|---|---|"]
    out = []
    for c in SPEED_ORDER:
        p = panels[c]
        v, r = p["verdicts"]["v5"], p["verdicts"]["ref"]
        sp = sum(x["speed"] for x in p["rows"]) / len(p["rows"])
        sp5 = sum(x["speed_v5"] for x in p["rows"]) / len(p["rows"])
        lines.append(f"| {c} | {'PASS' if p['passes'] else 'FAIL'} | {stall_v5(p):+.3f} | {v['worst_team']} "
                     f"{v['worst_levels']:+.3f} | {r['worst_team']} {r['worst_levels']:+.3f} | {', '.join(v['fails']) or '-'} / "
                     f"{', '.join(r['fails']) or '-'} | {sp:.2f} ({sp5:.2f}) |")
        out.append({"cand": c, "policy": p["policy"], "passes": p["passes"], "stall_v5": stall_v5(p), "verdicts": p["verdicts"],
                    "speed_mean": round(sp, 3), "speed_v5_mean": round(sp5, 3)})
    passing = [c for c in SPEED_ORDER if panels[c]["passes"]]
    (OUT / "summary.json").write_text(json.dumps({"rows": out, "passing": passing, "best": pick, "end": R0.eastern_now()},
                                                 indent=1))
    F.write_md(OUT / "summary.md", "052 summary: H = 4 and matchW on the eight R0 teams",
               [*lines, "", f"- **Passing:** {', '.join(passing) or 'none'}",
                f"- **Best (FR-006, R5):** {pick or 'none passes'}"])
    print("\n".join(lines), f"\npassing {passing}; best {pick}", flush=True)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mode", choices=("panel", "summary"))
    ap.add_argument("--cand", choices=tuple(CANDS))
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args(argv)
    if a.mode == "summary":
        return summary()
    if a.cand is None:
        ap.error("panel needs --cand")
    R0.assert_idle()
    return panel(a.cand, a.workers)


if __name__ == "__main__":
    sys.exit(main())
