"""049 acceptance: the matchup term with the predicted replacement on the v5 R0 panel (research R6).

usage: uv run python specs/049-ko-replacement/scripts/acceptance.py identity      # SC-002: v4 on b2 and stall, 200 each, vs main's R0 sides
       uv run python specs/049-ko-replacement/scripts/acceptance.py grid          # base and base+matchW=W, W in 0.1, 0.25, 0.5, 1, on b2thr, stall, heal, rain
       uv run python specs/049-ko-replacement/scripts/acceptance.py choose        # FR-009
       uv run python specs/049-ko-replacement/scripts/acceptance.py panel --w W   # reference, base, +matchW, +horizon=1, +both on the 8 teams
       uv run python specs/049-ko-replacement/scripts/acceptance.py report [--w W]

Reuses research/v5-retune/r0_baseline.py (panel, seeds "v5-r0|<team>", run_side, pair) with its cache folder moved to
runs/049-evidence/sides/ (the R0, 046, 047 and 048 caches are never overwritten).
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

OUT = REPO / "runs" / "049-evidence"
R0.SIDES = OUT / "sides"
REF = "expectimax2-v4?kPly2=2"
BASE = "expectimax2-v4?kPly2=2&hitClear=1"
H1 = f"{BASE}&horizon=1"
GRID = ("0.1", "0.25", "0.5", "1")
GRID_TEAMS = ("b2thr", "stall", "heal", "rain")
PICK_TEAM = "b2thr"
N = 2000


def cand(w: str) -> str:
    return f"{BASE}&matchW={w}"


def both(w: str) -> str:
    return f"{BASE}&matchW={w}&horizon=1"


def load(team: str, policy: str, n: int = N) -> dict:
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", policy)
    e = json.loads((R0.SIDES / f"{team}__{safe}__{n}.json").read_text())
    e["key"] = policy
    return e


def lost(e: dict, trainer: str) -> int:
    return e["lost_at"].get(trainer, 0)


def grid_rows() -> list[dict]:
    rows = []
    for w in GRID:
        for team in GRID_TEAMS:
            b, c = load(team, BASE), load(team, cand(w))
            p = R0.pair(c, b)
            rows.append({"w": w, "team": team, "base": p["b_rate"], "cand": p["a_rate"], "only_cand": p["a_only"], "only_base": p["b_only"],
                         "p": p["p"], "loss": p["p"] < 0.05 and p["a_rate"] < p["b_rate"], "gain": p["p"] < 0.05 and p["a_rate"] > p["b_rate"],
                         "gps": c["gauntlets_per_s"], "base_gps": b["gauntlets_per_s"],
                         "lost_at": c["lost_at"], "base_lost_at": b["lost_at"],
                         "volsw": c["counts"]["switch_voluntary"], "base_volsw": b["counts"]["switch_voluntary"]})
    return rows


def choose(rows: list[dict]) -> tuple[str | None, str]:
    ok = [w for w in GRID if not any(r["loss"] for r in rows if r["w"] == w)]
    if not ok:
        return None, "every weight has a supported loss on a grid team: the knob stays off (FR-009)"
    score = {w: next(r["cand"] for r in rows if r["w"] == w and r["team"] == PICK_TEAM) for w in ok}
    best = max(score.values())
    near = sorted((w for w in ok if best - score[w] <= 0.005), key=float)
    w = near[0]
    return w, (f"no-loss weights {ok}; b2thr rates {', '.join(f'w={k}: {v:.4f}' for k, v in score.items())}; "
               f"within 0.5 points of the best ({best:.4f}): {near}; the smallest, w = {w} (FR-009)")


def panel_block(md: list, name: str, label: str, base_pol: str) -> tuple[list, list, dict]:
    md += ["", f"## Panel: {label} against {'the base' if base_pol == BASE else base_pol} and against the reference", "",
           "| team | reference | base | candidate | vs base (only / only, p) | vs reference (only / only, p) | lost at Lucian base → cand | vol. switches base → cand | gauntlets/s base / cand |",
           "|---|---|---|---|---|---|---|---|---|"]
    prow, fails, tot = [], [], {"base": [0, 0.0], "cand": [0, 0.0]}
    for team in R0.TEAM_ORDER:
        r, b, c = load(team, REF), load(team, base_pol), load(team, name)
        pb, pr = R0.pair(c, b), R0.pair(c, r)
        for k, e in (("base", b), ("cand", c)):
            tot[k][0] += e["n"]
            tot[k][1] += e["wall_s"]
        prow.append({"team": team, "ref": pr["b_rate"], "base": pb["b_rate"], "cand": pb["a_rate"], "vs_base": pb, "vs_ref": pr,
                     "vs_base_loss": pb["p"] < 0.05 and pb["a_rate"] < pb["b_rate"],
                     "vs_ref_loss": pr["p"] < 0.05 and pr["a_rate"] < pr["b_rate"],
                     "lucian_base": lost(b, "lucian"), "lucian_cand": lost(c, "lucian"),
                     "volsw_base": b["counts"]["switch_voluntary"], "volsw_cand": c["counts"]["switch_voluntary"]})
        if prow[-1]["vs_ref_loss"]:
            fails.append(team)
        md.append(f"| {team} | {pr['b_rate']:.4f} | {pb['b_rate']:.4f} | {pb['a_rate']:.4f} | {pb['a_only']} / {pb['b_only']}, p {pb['p']:.3g} | "
                  f"{pr['a_only']} / {pr['b_only']}, p {pr['p']:.3g} | {lost(b, 'lucian')} → {lost(c, 'lucian')} | "
                  f"{b['counts']['switch_voluntary']} → {c['counts']['switch_voluntary']} | {b['gauntlets_per_s']:.2f} / {c['gauntlets_per_s']:.2f} |")
    rate = {x["team"]: x for x in prow}
    gap = {k: rate["check"][k] - rate["stall"][k] for k in ("ref", "base", "cand")}
    speed = {k: n / w for k, (n, w) in tot.items()}
    verdict = ("meets the decided rule's first part (no supported loss on any panel team against the reference)" if not fails
               else f"fails the decided rule: supported loss against the reference on {', '.join(fails)}")
    md += ["", f"Stall gap (check - stall): reference {gap['ref']:.4f}, base {gap['base']:.4f}, candidate {gap['cand']:.4f}.",
           f"Speed over the panel: base {speed['base']:.2f}, candidate {speed['cand']:.2f} gauntlets/s "
           f"({100 * (speed['cand'] / speed['base'] - 1):+.1f}%).",
           f"**{label}: {verdict}.**"]
    return prow, fails, {"stall_gap": gap, "speed": speed}


def report(w: str | None) -> int:
    md = [f"# 049 report (written {R0.eastern_now()})", "", "## Grid (base = reference + hitClear)", "",
          "| w | team | base | + matchW | only cand / only base | p | lost at Lucian / Cynthia (base → cand) | vol. switches base → cand | gauntlets/s base / cand |",
          "|---|---|---|---|---|---|---|---|---|"]
    rows = grid_rows()
    for r in rows:
        bl, cl = r["base_lost_at"], r["lost_at"]
        md.append(f"| {r['w']} | {r['team']} | {r['base']:.4f} | {r['cand']:.4f} | {r['only_cand']} / {r['only_base']} | {r['p']:.3g} | "
                  f"{bl.get('lucian', 0)}→{cl.get('lucian', 0)} / {bl.get('cynthia', 0)}→{cl.get('cynthia', 0)} | "
                  f"{r['base_volsw']}→{r['volsw']} | {r['base_gps']:.2f} / {r['gps']:.2f} |")
    wc, why = choose(rows)
    md += ["", f"**Chosen w = {wc}**: {why}."]
    out = {"grid": rows, "chosen": wc, "why": why}
    if w:
        p1, f1, x1 = panel_block(md, cand(w), f"v5 candidate A (reference + hitClear + matchW={w})", BASE)
        p2, f2, x2 = panel_block(md, both(w), f"v5 candidate B (reference + hitClear + matchW={w} + horizon=1)", BASE)
        p3, f3, x3 = panel_block(md, both(w), f"matchW={w} + horizon=1 against horizon=1 alone (SC-004)", H1)
        out.update({"panel_A": p1, "fails_A": f1, "extra_A": x1, "panel_B": p2, "fails_B": f2, "extra_B": x2,
                    "panel_B_vs_H1": p3, "extra_B_vs_H1": x3})
    OUT.mkdir(parents=True, exist_ok=True)
    out["end"] = R0.eastern_now()
    (OUT / "report.json").write_text(json.dumps(out, indent=1, default=str))
    (OUT / "report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("identity", "grid", "choose", "panel", "report"))
    ap.add_argument("--w", default=None)
    a = ap.parse_args(argv)
    if a.mode == "report":
        return report(a.w)
    if a.mode == "choose":
        w, why = choose(grid_rows())
        print(f"chosen w = {w}: {why}")
        return 0
    R0.assert_idle()
    from platsim.sim.pool import WorkerPool

    with WorkerPool(16) as pool:
        R0.log(f"049 {a.mode}: start {R0.eastern_now()}; pool {pool.size}, sim_code_hash {pool.sim_code_hash}")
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
                for pol in (BASE, *(cand(w) for w in GRID)):
                    R0.run_side(pool, team, reqs, pol, N)
        if a.mode == "panel":
            if a.w is None:
                raise SystemExit("panel needs --w")
            for team in R0.TEAM_ORDER:
                reqs = R0.team_requests(team)
                for pol in (REF, BASE, cand(a.w), H1, both(a.w)):
                    R0.run_side(pool, team, reqs, pol, N)
        R0.log(f"049 {a.mode}: end {R0.eastern_now()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
