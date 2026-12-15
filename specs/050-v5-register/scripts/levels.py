"""050: the v5 acceptance rule in levels (research R1 to R3) and the registration identity checks (R5).

usage: uv run python specs/050-v5-register/scripts/levels.py calibrate   # the reference one level lower on each panel team, 2,000 each
       uv run python specs/050-v5-register/scripts/levels.py judge       # v5's verdict and 046 to 049 in levels (no runs)
       uv run python specs/050-v5-register/scripts/levels.py identity    # expectimax2-v5 vs the candidate; v4 vs main's R0 sides

Reuses research/v5-retune/r0_baseline.py (panel, seeds "v5-r0|<team>", run_side, pair). The lowered sides play the team's own
R0 seeds, so they are cached in runs/050-evidence/m1-sides/ (their file names repeat the base team names); the base rates are
047's cached reference sides. The R0 and 04x caches are only read.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "research" / "v5-retune"))
import r0_baseline as R0  # noqa: E402

OUT = REPO / "runs" / "050-evidence"
TEAMS = OUT / "teams"
M1 = OUT / "m1-sides"
IDENT = OUT / "ident-sides"
RUNS = REPO / "runs"
REF = "expectimax2-v4?kPly2=2"
HC = f"{REF}&hitClear=1"
V5_CAND = f"{HC}&horizon=1"
V5_NAME = "expectimax2-v5"
N = 2000
LIMIT = -0.5  # the owner's rule: no team loses more than 0.5 of a level
HISTORY = (  # (label, evidence folder, base policy, candidate filter)
    ("046 panel", "046-evidence", REF, None),
    ("047 panel", "047-evidence", REF, (V5_CAND,)),  # hitClear alone is the 046 panel (the same sides)
    ("047 grid", "047-evidence", HC, None),
    ("048 grid", "048-evidence", HC, None),
    ("049 grid", "049-evidence", HC, None),
)


def safe(policy: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", policy)


def load_side(folder: Path, team: str, policy: str, n: int = N) -> dict | None:
    f = folder / f"{team}__{safe(policy)}__{n}.json"
    if not f.exists():
        return None
    e = json.loads(f.read_text())
    e["key"] = policy
    return e


def paired(a: list[bool], b: list[bool]) -> tuple[float, float, float]:
    """Mean of a_i - b_i with a normal 95% interval on the paired differences (research R2)."""
    n = len(a)
    d = [int(x) - int(y) for x, y in zip(a, b)]
    m = sum(d) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1)) if n > 1 else 0.0
    h = 1.96 * sd / math.sqrt(n)
    return m, m - h, m + h


# ---------------------------------------------------------------- calibrate


def lowered(team: str) -> tuple[list[dict], int, str]:
    """The worker team with every member one level lower (or higher if illegal lower; FR-002): (requests, direction, note)."""
    from platsim.evaluate import load_and_validate, worker_team

    TEAMS.mkdir(parents=True, exist_ok=True)
    if team == "bench":  # a worker-format fixture, lowered directly and not validated (as in R0)
        t = json.loads((REPO / "tests/fixtures/policy_benchmark_team.json").read_text())["team"]
        t = [{**m, "start_level": m["start_level"] - 1} for m in t]
        (TEAMS / "bench_m1.json").write_text(json.dumps({"team": t}, indent=1))
        return t, -1, "worker fixture, lowered directly (not validated, as in R0)"
    src = REPO / "tests/fixtures/reference_team.json" if team == "ref" else R0.TEAMS_DIR / f"{team}.json"
    base = json.loads(src.read_text())
    errors = []
    for k, tag in ((-1, "m1"), (1, "p1")):
        t = json.loads(json.dumps(base))
        for b in t["builds"]:
            b["start_level"] += k
        path = TEAMS / f"{team}_{tag}.json"
        path.write_text(json.dumps(t, indent=1))
        try:
            tm, led = load_and_validate(path)
        except Exception as ex:  # noqa: BLE001  (any legality failure: try the other direction)
            errors.append(f"{tag}: {ex}")
            R0.log(f"{team} {tag}: not legal ({ex})")
            continue
        note = "legal one level lower" if k < 0 else f"illegal one level lower ({errors[0]}); calibrated one level higher (FR-002)"
        return worker_team(tm, led), k, note
    raise RuntimeError(f"{team}: legal neither one level lower nor higher: {errors}")


def step_row(team: str, base: dict, other: dict, direction: int, note: str) -> dict:
    if base["first_seeds"] != other["first_seeds"]:
        raise RuntimeError(f"pairing broken on {team}")
    # points per level: base - lower, or higher - base, so it is positive when a level helps
    a, b = (base["cleared"], other["cleared"]) if direction < 0 else (other["cleared"], base["cleared"])
    m, lo, hi = paired(a, b)
    return {"team": team, "direction": "down" if direction < 0 else "up", "note": note, "n": base["n"],
            "base_rate": round(sum(base["cleared"]) / base["n"], 4), "other_rate": round(sum(other["cleared"]) / other["n"], 4),
            "step": round(m, 4), "step_ci95": [round(lo, 4), round(hi, 4)],
            "base_hash": base["sim_code_hash"], "other_hash": other["sim_code_hash"], "other_wall_s": other["wall_s"]}


def calibrate(workers: int | None) -> int:
    from platsim.sim.pool import WorkerPool

    R0.SIDES = M1
    rows = []
    with WorkerPool(workers) as pool:
        R0.log(f"050 calibrate: start {R0.eastern_now()}; pool {pool.size}, sim_code_hash {pool.sim_code_hash}")
        for team in R0.TEAM_ORDER:
            base = load_side(RUNS / "047-evidence" / "sides", team, REF)
            if base is None:
                raise RuntimeError(f"no cached reference side for {team} in 047-evidence")
            reqs, k, note = lowered(team)
            other = R0.run_side(pool, team, reqs, REF, N)  # the team's own seeds; the cache folder is m1-sides
            other["key"] = REF
            rows.append(step_row(team, base, other, k, note))
            r = rows[-1]
            print(f"{team}: {r['direction']} base {r['base_rate']:.4f} other {r['other_rate']:.4f} step {r['step']:.4f} "
                  f"[{r['step_ci95'][0]:.4f}, {r['step_ci95'][1]:.4f}] ({note}; {other['wall_s']} s)", flush=True)
        R0.log(f"050 calibrate: end {R0.eastern_now()}")
    (OUT / "steps.json").write_text(json.dumps({"rows": rows, "policy": REF, "n": N, "end": R0.eastern_now()}, indent=1))
    return 0


# ---------------------------------------------------------------- judge


def steps() -> dict[str, dict]:
    return {r["team"]: r for r in json.loads((OUT / "steps.json").read_text())["rows"]}


def change(team: str, cand: dict, base: dict, st: dict[str, dict]) -> dict:
    if cand["first_seeds"] != base["first_seeds"]:
        raise RuntimeError(f"pairing broken on {team}")
    m, lo, hi = paired(cand["cleared"], base["cleared"])
    s = st[team]["step"]
    return {"team": team, "base": round(sum(base["cleared"]) / base["n"], 4), "cand": round(sum(cand["cleared"]) / cand["n"], 4),
            "change": round(m, 4), "change_ci95": [round(lo, 4), round(hi, 4)], "step": s,
            "levels": round(m / s, 3), "levels_ci95": [round(lo / s, 3), round(hi / s, 3)],
            "fails": m / s < LIMIT, "approx": m > 0 or st[team]["direction"] == "up"}


def gap(rows: list[dict], key: str) -> float | None:
    by = {r["team"]: r for r in rows}
    if "check" in by and "stall" in by:
        return round(by["check"][key] - by["stall"][key], 4)
    return None


def setting_verdict(rows: list[dict]) -> dict:
    gb, gc = gap(rows, "base"), gap(rows, "cand")
    worst = min(rows, key=lambda r: r["levels"])
    part1 = not any(r["fails"] for r in rows)
    part2 = None if gb is None else gc < gb
    return {"teams": [r["team"] for r in rows], "worst_team": worst["team"], "worst_levels": worst["levels"], "no_team_fails": part1,
            "gap_base": gb, "gap_cand": gc, "gap_narrows": part2,
            "passes": part1 and (part2 is not False), "complete": len(rows) == len(R0.TEAM_ORDER) and part2 is not None}


def history_block(st: dict[str, dict], label: str, folder: str, base_pol: str, filt) -> list[dict]:
    sides_dir = RUNS / folder / "sides"
    pols = sorted({json.loads(f.read_text())["policy"] for f in sides_dir.glob(f"*__{N}.json")})
    cands = [p for p in pols if p not in (base_pol, REF) and (filt is None or p in filt)]
    out = []
    for p in cands:
        rows = []
        for team in R0.TEAM_ORDER:
            c, b = load_side(sides_dir, team, p), load_side(sides_dir, team, base_pol)
            if c is not None and b is not None:
                rows.append(change(team, c, b, st))
        if rows:
            out.append({"label": label, "folder": folder, "base": base_pol, "cand": p, "rows": rows, "verdict": setting_verdict(rows)})
    return out


def fmt_rows(md: list[str], rows: list[dict]) -> None:
    md += ["| team | base | candidate | change [95%] | points per level | change in levels [95%] | > 0.5 level lost |",
           "|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['team']} | {r['base']:.4f} | {r['cand']:.4f} | {100 * r['change']:+.2f} pts [{100 * r['change_ci95'][0]:+.2f}, "
                  f"{100 * r['change_ci95'][1]:+.2f}] | {100 * r['step']:.2f} | {r['levels']:+.3f}{' (approx.)' if r['approx'] else ''} "
                  f"[{r['levels_ci95'][0]:+.3f}, {r['levels_ci95'][1]:+.3f}] | {'FAIL' if r['fails'] else 'no'} |")


def judge() -> int:
    st = steps()
    md = ["# 050: the v5 rule in levels", "", f"Written {R0.eastern_now()}. Steps: the reference `{REF}` at the team's levels "
          "(047's cached side) minus one level lower on every member (runs/050-evidence/m1-sides), 2,000 paired gauntlets, R0 seeds. "
          "A change in levels = the change in clear rate / the team's step. Gains and up-direction steps are approximate (spec edge "
          "cases). The rule: no team loses more than 0.5 of a level, and the stall gap (check - stall) narrows.", "",
          "## Points per level", "", "| team | direction | base | other | points per level [95%] | note |", "|---|---|---|---|---|---|"]
    for t in R0.TEAM_ORDER:
        r = st[t]
        md.append(f"| {t} | {r['direction']} | {r['base_rate']:.4f} | {r['other_rate']:.4f} | {100 * r['step']:.2f} "
                  f"[{100 * r['step_ci95'][0]:.2f}, {100 * r['step_ci95'][1]:.2f}] | {r['note']} |")
    s047 = RUNS / "047-evidence" / "sides"
    v5_rows = [change(t, load_side(s047, t, V5_CAND), load_side(s047, t, REF), st) for t in R0.TEAM_ORDER]
    v5 = setting_verdict(v5_rows)
    md += ["", f"## v5 = `{V5_CAND}` against the reference (047's panel; FR-004)", ""]
    fmt_rows(md, v5_rows)
    md += ["", f"- Worst team: {v5['worst_team']}, {v5['worst_levels']:+.3f} levels; any team losing more than 0.5 of a level: "
               f"{'yes' if not v5['no_team_fails'] else 'no'}.",
           f"- Stall gap: reference {v5['gap_base']:.4f}, v5 {v5['gap_cand']:.4f} ({'narrows' if v5['gap_narrows'] else 'does not narrow'}).",
           f"- **Verdict: {'PASS' if v5['passes'] else 'FAIL'}.**", "", "## 046 to 049 in levels (US4, FR-008)", "",
           "Grids measured only some teams; a setting 'passes' there only on the teams measured, and the stall gap needs both check and "
           "stall. 048's and 049's bases are `hitClear=1`, converted with the reference's steps.", ""]
    hist = []
    for label, folder, base_pol, filt in HISTORY:
        for h in history_block(st, label, folder, base_pol, filt):
            hist.append(h)
            v = h["verdict"]
            md += [f"### {label}: `{h['cand']}` against `{h['base']}`", ""]
            fmt_rows(md, h["rows"])
            gtxt = ("stall gap not measured (needs check and stall)" if v["gap_narrows"] is None else
                    f"stall gap {v['gap_base']:.4f} to {v['gap_cand']:.4f} ({'narrows' if v['gap_narrows'] else 'does not narrow'})")
            md += ["", f"- Worst: {v['worst_team']} {v['worst_levels']:+.3f} levels; {gtxt}; under the restated rule: "
                       f"**{'passes' if v['passes'] else 'fails'}**{'' if v['complete'] else ' (on the teams measured)'}.", ""]
    rep = {"steps": st, "v5": {"cand": V5_CAND, "base": REF, "rows": v5_rows, "verdict": v5}, "history": hist, "end": R0.eastern_now()}
    (OUT / "levels-report.json").write_text(json.dumps(rep, indent=1))
    (OUT / "levels-report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0 if v5["passes"] else 2


# ---------------------------------------------------------------- identity


def identity(workers: int | None) -> int:
    from platsim.sim.pool import WorkerPool

    R0.SIDES = IDENT
    ok = True
    with WorkerPool(workers) as pool:
        R0.log(f"050 identity: start {R0.eastern_now()}; pool {pool.size}, sim_code_hash {pool.sim_code_hash}")
        for team in ("b2", "stall"):
            reqs = R0.team_requests(team)
            a = R0.run_side(pool, team, reqs, V5_NAME, 200)
            b = R0.run_side(pool, team, reqs, V5_CAND, 200)
            same = {k: a[k] == b[k] for k in ("first_seeds", "cleared", "lost_at", "counts")}
            disc = sum(x != y for x, y in zip(a["cleared"], b["cleared"]))
            print(f"SC-003 {team}: {V5_NAME} {sum(a['cleared'])}/200, candidate {sum(b['cleared'])}/200, discordant {disc}; "
                  f"equal {same}", flush=True)
            ok &= all(same.values())
            v4 = R0.run_side(pool, team, reqs, "v4", 200)
            main_ = json.loads((REPO / "runs/v5-r0/sides" / f"{team}__expectimax2-v4__2000.json").read_text())
            seq = v4["first_seeds"] == main_["first_seeds"][:200]
            disc = sum(x != y for x, y in zip(v4["cleared"], main_["cleared"][:200]))
            print(f"SC-004 {team}: v4 first_seeds equal {seq}; discordant {disc} of 200 (branch {sum(v4['cleared'])}, main "
                  f"{sum(main_['cleared'][:200])}); branch hash {v4['sim_code_hash']}", flush=True)
            ok &= seq and disc == 0
        R0.log(f"050 identity: end {R0.eastern_now()}")
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mode", choices=("calibrate", "judge", "identity"))
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args(argv)
    if a.mode == "judge":
        return judge()
    R0.assert_idle()
    return calibrate(a.workers) if a.mode == "calibrate" else identity(a.workers)


if __name__ == "__main__":
    sys.exit(main())
