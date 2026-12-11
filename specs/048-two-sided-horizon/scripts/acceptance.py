"""048 acceptance: the two-sided horizon on the v5 R0 panel (research R5).

usage: uv run python specs/048-two-sided-horizon/scripts/acceptance.py identity      # SC-002: v4 on b2 and stall, 200 each, vs main's R0 sides
       uv run python specs/048-two-sided-horizon/scripts/acceptance.py grid          # base and base+horizon=H&horizonAttack=1, H in 1,2,4,8, on stall, heal, rain, b2thr
       uv run python specs/048-two-sided-horizon/scripts/acceptance.py choose        # FR-006
       uv run python specs/048-two-sided-horizon/scripts/acceptance.py panel --h N   # reference, base, base+horizon=N on the 8 teams
       uv run python specs/048-two-sided-horizon/scripts/acceptance.py report [--h N]

Reuses research/v5-retune/r0_baseline.py (panel, seeds "v5-r0|<team>", run_side, pair) with its cache folder moved to
runs/048-evidence/sides/ (R0's, 046's and 047's caches are never overwritten).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "research" / "v5-retune"))
import r0_baseline as R0  # noqa: E402

OUT = REPO / "runs" / "048-evidence"
R0.SIDES = OUT / "sides"
REF = "expectimax2-v4?kPly2=2"
BASE = "expectimax2-v4?kPly2=2&hitClear=1"
GRID = (1, 2, 4, 8)
GRID_TEAMS = ("stall", "heal", "rain", "b2thr")
PICK_TEAMS = ("stall", "heal")
N = 2000


def cand(h: int) -> str:
    return f"{BASE}&horizon={h}&horizonAttack=1"


def load(team: str, policy: str, n: int = N) -> dict:
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", policy)
    e = json.loads((R0.SIDES / f"{team}__{safe}__{n}.json").read_text())
    e["key"] = policy
    return e


def failed(e: dict, name: str | None = None) -> int:
    f = e["counts"]["failed"]
    return f.get(name, 0) if name else sum(f.values())


def mix(e: dict) -> dict:
    c = e["counts"]
    mv = c["moves"]
    tot = c["attacks"] + c["status_moves"]
    return {"status_share": c["status_moves"] / tot if tot else 0.0, "toxic": mv.get("Toxic", 0), "leech_seed": mv.get("Leech Seed", 0),
            "recover": mv.get("Recover", 0) + mv.get("Soft-Boiled", 0)}


def grid_rows() -> list[dict]:
    rows = []
    for h in GRID:
        for team in GRID_TEAMS:
            b, c = load(team, BASE), load(team, cand(h))
            p = R0.pair(c, b)
            rows.append({"h": h, "team": team, "base": p["b_rate"], "cand": p["a_rate"], "only_cand": p["a_only"], "only_base": p["b_only"],
                         "p": p["p"], "loss": p["p"] < 0.05 and p["a_rate"] < p["b_rate"], "gain": p["p"] < 0.05 and p["a_rate"] > p["b_rate"],
                         "gps": c["gauntlets_per_s"], "base_gps": b["gauntlets_per_s"],
                         "softboiled": failed(c, "Soft-Boiled"), "wish": failed(c, "Wish"), "failed": failed(c),
                         "base_softboiled": failed(b, "Soft-Boiled"), "base_wish": failed(b, "Wish"), "base_failed": failed(b),
                         "mix": mix(c), "base_mix": mix(b)})
    return rows


def choose(rows: list[dict]) -> tuple[int, str]:
    ok = [h for h in GRID if not any(r["loss"] for r in rows if r["h"] == h)]
    if not ok:
        return 0, "every grid value has a supported loss on a grid team: H = 0 kept, method C to be raised (FR-006)"
    score = {h: sum(r["cand"] for r in rows if r["h"] == h and r["team"] in PICK_TEAMS) for h in ok}
    best = max(score.values())
    near = sorted(h for h in ok if best - score[h] <= 0.005)
    h = near[0]
    return h, (f"no-loss values {ok}; stall+heal sums {', '.join(f'H={k}: {v:.4f}' for k, v in score.items())}; "
               f"within 0.5 points of the best ({best:.4f}): {near}; the smallest, H = {h} (FR-006)")


def report(h: int | None) -> int:
    md = [f"# 048 report (written {R0.eastern_now()})", "", "## Grid (base = reference + hitClear)", "",
          "| H | team | base | + horizon | only cand / only base | p | failed Soft-Boiled / Wish / all (base → cand) | gauntlets/s base / cand |",
          "|---|---|---|---|---|---|---|---|"]
    rows = grid_rows()
    for r in rows:
        md.append(f"| {r['h']} | {r['team']} | {r['base']:.4f} | {r['cand']:.4f} | {r['only_cand']} / {r['only_base']} | {r['p']:.3g} | "
                  f"{r['base_softboiled']}→{r['softboiled']} / {r['base_wish']}→{r['wish']} / {r['base_failed']}→{r['failed']} | "
                  f"{r['base_gps']:.2f} / {r['gps']:.2f} |")
    md += ["", "Move mix (base → candidate): status share; Toxic / Leech Seed / Recover+Soft-Boiled picks", ""]
    for r in rows:
        b, c = r["base_mix"], r["mix"]
        md.append(f"- H = {r['h']} {r['team']}: {b['status_share']:.3f} → {c['status_share']:.3f}; {b['toxic']}→{c['toxic']} / "
                  f"{b['leech_seed']}→{c['leech_seed']} / {b['recover']}→{c['recover']}")
    hc, why = choose(rows)
    md += ["", f"**Chosen H = {hc}**: {why}."]
    out = {"grid": rows, "chosen": hc, "why": why}
    if h:
        md += ["", f"## Panel: base + horizon={h} (two-sided) against the base and against the reference", "",
               "| team | reference | base | + horizon | vs base (only / only, p) | vs reference (only / only, p) | vol. switches base → cand | gauntlets/s base / cand |",
               "|---|---|---|---|---|---|---|---|"]
        prow, fails, tot = [], [], {"base": [0, 0.0], "cand": [0, 0.0]}
        for team in R0.TEAM_ORDER:
            r, b, c = load(team, REF), load(team, BASE), load(team, cand(h))
            pb, pr = R0.pair(c, b), R0.pair(c, r)
            for k, e in (("base", b), ("cand", c)):
                tot[k][0] += e["n"]
                tot[k][1] += e["wall_s"]
            prow.append({"team": team, "ref": pr["b_rate"], "base": pb["b_rate"], "cand": pb["a_rate"], "vs_base": pb, "vs_ref": pr,
                         "vs_base_loss": pb["p"] < 0.05 and pb["a_rate"] < pb["b_rate"],
                         "vs_ref_loss": pr["p"] < 0.05 and pr["a_rate"] < pr["b_rate"],
                         "volsw_base": b["counts"]["switch_voluntary"], "volsw_cand": c["counts"]["switch_voluntary"]})
            if prow[-1]["vs_ref_loss"]:
                fails.append(team)
            md.append(f"| {team} | {pr['b_rate']:.4f} | {pb['b_rate']:.4f} | {pb['a_rate']:.4f} | {pb['a_only']} / {pb['b_only']}, p {pb['p']:.3g} | "
                      f"{pr['a_only']} / {pr['b_only']}, p {pr['p']:.3g} | {b['counts']['switch_voluntary']} → {c['counts']['switch_voluntary']} | "
                      f"{b['gauntlets_per_s']:.2f} / {c['gauntlets_per_s']:.2f} |")
        rate = {x["team"]: x for x in prow}
        gap = {k: rate["check"][k] - rate["stall"][k] for k in ("ref", "base", "cand")}
        speed = {k: n / w for k, (n, w) in tot.items()}
        verdict = ("meets the decided rule's first part (no supported loss on any panel team against the reference)" if not fails
                   else f"fails the decided rule: supported loss against the reference on {', '.join(fails)}")
        md += ["", f"Stall gap (check - stall): reference {gap['ref']:.4f}, base {gap['base']:.4f}, + horizon {gap['cand']:.4f}.",
               f"Speed over the panel: base {speed['base']:.2f}, + horizon {speed['cand']:.2f} gauntlets/s "
               f"({100 * (speed['cand'] / speed['base'] - 1):+.1f}%).",
               f"**v5 so far (reference + hitClear + horizon={h} two-sided) {verdict}.**"]
        out.update({"panel": prow, "stall_gap": gap, "speed": speed, "verdict_fail_teams": fails})
    OUT.mkdir(parents=True, exist_ok=True)
    out["end"] = R0.eastern_now()
    (OUT / "report.json").write_text(json.dumps(out, indent=1, default=str))
    (OUT / "report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("identity", "grid", "choose", "panel", "report"))
    ap.add_argument("--h", type=int, default=None)
    a = ap.parse_args(argv)
    if a.mode == "report":
        return report(a.h)
    if a.mode == "choose":
        h, why = choose(grid_rows())
        print(f"chosen H = {h}: {why}")
        return 0
    R0.assert_idle()
    from platsim.sim.pool import WorkerPool

    with WorkerPool(16) as pool:
        R0.log(f"048 {a.mode}: start {R0.eastern_now()}; pool {pool.size}, sim_code_hash {pool.sim_code_hash}")
        if a.mode == "identity":
            ok = True
            for team in ("b2", "stall"):
                e = R0.run_side(pool, team, R0.team_requests(team), "v4", 200)
                main_ = json.loads((REPO / "runs/v5-r0/sides" / f"{team}__expectimax2-v4__2000.json").read_text())
                seq = e["first_seeds"] == main_["first_seeds"][:200]
                disc = sum(x != y for x, y in zip(e["cleared"], main_["cleared"][:200]))
                print(f"identity {team}: first_seeds equal {seq}; discordant {disc} of 200 (branch {sum(e['cleared'])}, main "
                      f"{sum(main_['cleared'][:200])}); branch hash {e['sim_code_hash']}", flush=True)
                ok &= seq and disc == 0
            return 0 if ok else 1
        if a.mode == "grid":
            for team in GRID_TEAMS:
                reqs = R0.team_requests(team)
                for pol in (BASE, *(cand(h) for h in GRID)):
                    R0.run_side(pool, team, reqs, pol, N)
        if a.mode == "panel":
            if a.h is None:
                raise SystemExit("panel needs --h")
            for team in R0.TEAM_ORDER:
                reqs = R0.team_requests(team)
                for pol in (REF, BASE, cand(a.h)):
                    R0.run_side(pool, team, reqs, pol, N)
        R0.log(f"048 {a.mode}: end {R0.eastern_now()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
