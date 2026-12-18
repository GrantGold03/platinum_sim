"""053: the race-capped horizon (hzCap) on top of H = 4, judged against v5 and the reference (spec FR-003 to FR-008).

usage: uv run python specs/053-h4-heal-fix/scripts/fix053.py identity [--workers 16]
       uv run python specs/053-h4-heal-fix/scripts/fix053.py grid [--workers 16]
       uv run python specs/053-h4-heal-fix/scripts/fix053.py panel [--k K] [--workers 16]

identity: hzCap changed sim/, so the code hash changed. v5 and the reference are rerun on all eight teams and must equal 051's
sides, and H = 4 must equal 052's, gauntlet for gauntlet (SC-002, research R5). grid: hzCap=0, 1, 2 on stall and heal, picked by
the clarified rule (pick()). panel: the picked k on all eight teams, with H = 4 alongside; 052's verdict (the ref team on a
supported loss only).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


Q = _load("rev052", REPO / "specs/052-revisit-h4-matchw/scripts/rev052.py")  # verdict, overall, team_fails; loads fr051
F, R0, L = Q.F, Q.R0, Q.L

OUT = REPO / "runs" / "053-evidence"
SIDES = OUT / "sides"
C051 = REPO / "runs" / "051-evidence" / "sides"
C052 = REPO / "runs" / "052-evidence" / "sides"
V5, REF, LIMIT = L.V5_CAND, L.REF, L.LIMIT
H4 = Q.CANDS["h4"]
KS = (0, 1, 2)
GRID_TEAMS = ("stall", "heal")
H4_PANEL = {"stall": 2.750, "heal": -0.552}  # 052's H = 4 against v5, levels (SC-004)


def cand(k: int) -> str:
    return f"{H4}&hzCap={k}"


# ---------------------------------------------------------------- the grid pick (pure; FR-005, clarify 2026-12-18)


def pick(grid: dict[int, dict[str, float]]) -> int:
    """grid: k -> {"stall": levels vs v5, "heal": levels vs v5}. Among the k whose heal change is above -0.5 of a level, the
    largest stall gain; if none clears -0.5, the best heal change. Ties go to the smaller k (the shorter horizon)."""
    ok = [k for k in sorted(grid) if grid[k]["heal"] > LIMIT]
    if ok:
        return max(ok, key=lambda k: (grid[k]["stall"], -k))
    return max(sorted(grid), key=lambda k: (grid[k]["heal"], -k))


# ---------------------------------------------------------------- runs


def must_equal(new: dict, old: dict | None, what: str, controls: list[str]) -> None:
    if old is None:
        raise RuntimeError(f"no cached side for {what}")
    d = Q.same_play(new, old)
    if d != 0:
        raise RuntimeError(f"identity FAILED: {what} differs from its cached side ({d})")
    controls.append(f"identity ok: {what} ({sum(new['cleared'])}/{new['n']}) equals the cached side")
    print(controls[-1], flush=True)


def sides_for(pool, team: str, controls: list[str], check: bool) -> tuple[dict, dict, dict]:
    """v5, the reference and H = 4 under the current code; checked against 051's / 052's sides when `check`."""
    v5, ref, h4 = F.run(pool, team, V5), F.run(pool, team, REF), F.run(pool, team, H4)
    if check:
        must_equal(v5, L.load_side(C051, team, V5), f"v5 on {team}", controls)
        must_equal(ref, L.load_side(C051, team, REF), f"reference on {team}", controls)
        must_equal(h4, L.load_side(C052, team, H4), f"H = 4 on {team}", controls)
    return v5, ref, h4


def identity(workers: int | None) -> int:
    from platsim.sim.pool import WorkerPool

    R0.SIDES = SIDES
    OUT.mkdir(parents=True, exist_ok=True)
    controls, start = [], R0.eastern_now()
    with WorkerPool(workers) as pool:
        R0.log(f"053 identity: start {start}; pool {pool.size}, sim_code_hash {pool.sim_code_hash}")
        for team in R0.TEAM_ORDER:
            sides_for(pool, team, controls, check=True)
        R0.log(f"053 identity: end {R0.eastern_now()}")
        h = pool.sim_code_hash
    (OUT / "identity.json").write_text(json.dumps({"sim_code_hash": h, "controls": controls, "start": start,
                                                   "end": R0.eastern_now()}, indent=1))
    print(f"identity: {len(controls)} sides equal", flush=True)
    return 0


def grid(workers: int | None) -> int:
    from platsim.sim.pool import WorkerPool

    R0.SIDES = SIDES
    st = L.steps()
    res, rows, start = {}, [], R0.eastern_now()
    with WorkerPool(workers) as pool:
        R0.log(f"053 grid: start {start}; pool {pool.size}, sim_code_hash {pool.sim_code_hash}")
        base = {t: sides_for(pool, t, [], check=False) for t in GRID_TEAMS}  # cache hits after `identity`
        for k in KS:
            res[k] = {}
            for t in GRID_TEAMS:
                v5, ref, h4 = base[t]
                c = F.run(pool, t, cand(k))
                r = {"w": f"k={k}", **F.rows_for(t, c, v5, ref, st)}
                rows.append(r)
                res[k][t] = r["vs_v5"]["levels"]
                print(f"k={k} {t}: vs v5 {F.fmt_lv(r['vs_v5'])}; speed {r['speed']} (v5 {r['speed_v5']})", flush=True)
        R0.log(f"053 grid: end {R0.eastern_now()}")
    k = pick(res)
    (OUT / "grid.json").write_text(json.dumps({"grid": {str(a): b for a, b in res.items()}, "pick": k, "rows": rows,
                                               "start": start, "end": R0.eastern_now()}, indent=1))
    F.write_md(OUT / "grid.md", "053 grid: hzCap on top of H = 4, stall and heal",
               [*F.table(rows), "", f"- H = 4 alone (052): stall {H4_PANEL['stall']:+.3f}, heal {H4_PANEL['heal']:+.3f}",
                f"- **Pick (clarify 2026-12-18):** k = {k}"])
    print(f"pick k = {k}", flush=True)
    return 0


def panel(k: int | None, workers: int | None) -> int:
    from platsim.sim.pool import WorkerPool

    if k is None:
        k = json.loads((OUT / "grid.json").read_text())["pick"]
    pol = cand(k)
    R0.SIDES = SIDES
    st = L.steps()
    rows, controls, start = [], [], R0.eastern_now()
    with WorkerPool(workers) as pool:
        R0.log(f"053 panel k={k} ({pol}): start {start}; pool {pool.size}, sim_code_hash {pool.sim_code_hash}")
        idf = OUT / "identity.json"
        if not idf.exists() or json.loads(idf.read_text())["sim_code_hash"] != pool.sim_code_hash:
            raise RuntimeError("run `identity` under the current code first")
        controls.append(f"identity: all base sides equal the cached ones under {pool.sim_code_hash}")
        for team in R0.TEAM_ORDER:
            v5, ref, h4 = sides_for(pool, team, controls, check=False)
            c = F.run(pool, team, pol)
            r = {"w": f"k={k}", **F.rows_for(team, c, v5, ref, st), "lucian": [Q.lucian(c), Q.lucian(v5), Q.lucian(ref)],
                 "h4": F.rows_for(team, h4, v5, ref, st)}
            rows.append(r)
            print(f"{team}: vs v5 {F.fmt_lv(r['vs_v5'])} (H = 4 {r['h4']['vs_v5']['levels']:+.3f}); vs ref "
                  f"{F.fmt_lv(r['vs_ref'])}; noprog {r['noprog']} (v5 {r['noprog_v5']}); speed {r['speed']} "
                  f"(v5 {r['speed_v5']})", flush=True)
        R0.log(f"053 panel: end {R0.eastern_now()}")
    verdicts = {b: Q.verdict([r[f"vs_{b}"] for r in rows]) for b in ("v5", "ref")}
    passes = Q.overall(verdicts)
    by = {r["team"]: r for r in rows}
    check_line = (f"- check against v5: {F.fmt_lv(by['check']['vs_v5'])} (H = 4 {by['check']['h4']['vs_v5']['levels']:+.3f}); "
                  "read next to the stall gap (052 trap)")
    sc4 = [f"- heal against v5: {by['heal']['vs_v5']['levels']:+.3f} (H = 4 alone {H4_PANEL['heal']:+.3f}); stall: "
           f"{by['stall']['vs_v5']['levels']:+.3f} (H = 4 alone {H4_PANEL['stall']:+.3f})", check_line]
    h4tab = ["| team | H = 4 + hzCap vs v5 | H = 4 alone vs v5 | H = 4 + hzCap vs reference | H = 4 alone vs reference |",
             "|---|---|---|---|---|"] + [f"| {r['team']} | {r['vs_v5']['levels']:+.3f} | {r['h4']['vs_v5']['levels']:+.3f} | "
                                        f"{r['vs_ref']['levels']:+.3f} | {r['h4']['vs_ref']['levels']:+.3f} |" for r in rows]
    (OUT / "panel.json").write_text(json.dumps({"k": k, "policy": pol, "rows": rows, "verdicts": verdicts, "passes": passes,
                                                "controls": controls, "start": start, "end": R0.eastern_now()}, indent=1))
    vl = Q.verdict_lines(verdicts)
    F.write_md(OUT / "panel.md", f"053 panel: hzCap={k} (`{pol}`) on the eight R0 teams",
               [*Q.table(rows), "", "## Against H = 4 alone", "", *h4tab, "", *sc4, "",
                "## Verdict (FR-008; the ref team on a supported loss only)", "", *vl,
                f"- **Overall:** {'PASS' if passes else 'FAIL'}", "", "## Controls", "", *[f"- {x}" for x in controls]])
    print("\n".join([*sc4, *vl]), f"\noverall {'PASS' if passes else 'FAIL'}", flush=True)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mode", choices=("identity", "grid", "panel"))
    ap.add_argument("--k", type=int, choices=KS)
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args(argv)
    R0.assert_idle()
    if a.mode == "identity":
        return identity(a.workers)
    if a.mode == "grid":
        return grid(a.workers)
    return panel(a.k, a.workers)


if __name__ == "__main__":
    sys.exit(main())
