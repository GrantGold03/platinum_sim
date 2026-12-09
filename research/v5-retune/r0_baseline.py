"""v5 retune R0: baseline the players on the measurement panel, with decision counts (docs/v4-retune-research.md, section 5).

usage: uv run python research/v5-retune/r0_baseline.py calibrate [--runs 500]       # the threshold team (b2thr)
       uv run python research/v5-retune/r0_baseline.py self [--runs 200]            # pairing control: v4 twice, 0 discordant
       uv run python research/v5-retune/r0_baseline.py run [--teams ...] [--policies ...] [--runs 2000]
       uv run python research/v5-retune/r0_baseline.py report

Every (team, policy) side plays the same seeds derive_seed("v5-r0|<team>", i, 0), i < runs, against decomp-ai with stop_on_loss,
Shift, full logs; the logs are reduced to counts in chunks and dropped. Each side is cached under runs/v5-r0/sides/ while the pool's
sim_code_hash matches. `report` pairs every policy with the reference (heavy, v4's model with v2's search budget) and v4 with v2
(McNemar exact), and writes runs/v5-r0/report.json and report.md.

Policies (names as the worker takes them):
  v4      expectimax2-v4                                   the default player
  v2      expectimax2-v2                                   the old reference (v2's budget, without 040 to 042's model)
  heavy   expectimax2-v4?kRoot=8&kPly2=2&floor=0           v4's model with v2's search budget (the R0 reference)
  heavy4  expectimax2-v4?kRoot=8&kPly2=4&floor=0           more second-ply samples (018's kPly2=4 note)

Counts per side: clears and the trainer each lost gauntlet stopped at; turns; the player's moves by name, attacks vs status moves,
failed moves (a `-fail` right after the move), voluntary switches (start of a turn), Shift switches (after a foe faints) and forced
replacements (after our faint).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "specs" / "019-e4-sampling-spike" / "scripts"))
from common import assert_idle, eastern_now  # noqa: E402  (feature 019 helpers)

OUT = REPO / "runs" / "v5-r0"
TEAMS_DIR = OUT / "teams"
SIDES = OUT / "sides"
OPPONENT = "decomp-ai"
POLICIES = {
    "v4": "expectimax2-v4",
    "v2": "expectimax2-v2",
    "heavy": "expectimax2-v4?kRoot=8&kPly2=2&floor=0",
    "heavy4": "expectimax2-v4?kRoot=8&kPly2=4&floor=0",
}
REFERENCE = "heavy"
TEAM_ORDER = ("b2thr", "b2", "check", "stall", "heal", "rain", "ref", "bench")
CHUNK = 250


def log(m: str) -> None:
    print(f"r0: {m}", file=sys.stderr, flush=True)


def team_requests(name: str) -> list[dict]:
    from platsim.evaluate import load_and_validate, worker_team

    if name == "bench":
        return json.loads((REPO / "tests/fixtures/policy_benchmark_team.json").read_text())["team"]
    path = REPO / "tests/fixtures/reference_team.json" if name == "ref" else TEAMS_DIR / f"{name}.json"
    team, led = load_and_validate(path)
    return worker_team(team, led)


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


_CATEGORY: dict[str, str] = {}


def category(move_name: str) -> str:
    if not _CATEGORY:
        from platsim.decomp.moves import load_moves

        for r in load_moves().values():
            _CATEGORY[_norm(r.name)] = "status" if r.category == "CLASS_STATUS" else "attack"
    return _CATEGORY.get(_norm(move_name), "attack")


def reduce_logs(rs: list[dict], c: dict) -> None:
    """Add one chunk's counts to `c` (the logs are dropped by the caller)."""
    for r in rs:
        for lines in r.get("log") or []:
            started_turn = False
            after_our_faint = after_foe_faint = False
            for i, line in enumerate(lines):
                parts = line.split("|")
                tag = parts[1] if len(parts) > 1 else ""
                if tag == "turn":
                    c["turns"] += 1
                    started_turn, after_our_faint, after_foe_faint = True, False, False
                elif tag == "faint":
                    if parts[2].startswith("p1"):
                        after_our_faint = True
                    else:
                        after_foe_faint = True
                elif tag in ("switch", "drag") and parts[2].startswith("p1"):
                    if after_our_faint:
                        c["switch_forced"] += 1
                    elif after_foe_faint:
                        c["switch_shift"] += 1
                    elif started_turn:
                        c["switch_voluntary"] += 1
                    after_our_faint = after_foe_faint = False
                elif tag == "move" and parts[2].startswith("p1"):
                    started_turn = False
                    mv = parts[3]
                    c["moves"][mv] += 1
                    c["attacks" if category(mv) == "attack" else "status_moves"] += 1
                    nxt = lines[i + 1].split("|") if i + 1 < len(lines) else []
                    if len(nxt) > 1 and nxt[1] == "-fail":
                        c["failed"][mv] += 1
                elif tag == "move":
                    started_turn = False


def run_side(pool, team: str, reqs_team: list[dict], key: str, n: int) -> dict:
    from platsim.sim.seeds import derive_seed

    policy = POLICIES[key] if key in POLICIES else key
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", policy)
    cache = SIDES / f"{team}__{safe}__{n}.json"
    if cache.exists():
        e = json.loads(cache.read_text())
        if e.get("sim_code_hash") == pool.sim_code_hash and e.get("n") == n:
            log(f"cache hit {cache.name}")
            return e
    master = f"v5-r0|{team}"
    cleared: list[bool] = []
    first_seeds: list = []
    lost = Counter()
    c = {"turns": 0, "attacks": 0, "status_moves": 0, "switch_voluntary": 0, "switch_shift": 0, "switch_forced": 0,
         "moves": Counter(), "failed": Counter()}
    t0 = time.perf_counter()
    for start in range(0, n, CHUNK):
        reqs = [{"op": "gauntlet", "id": f"{key}-{i}", "team": reqs_team, "seed": derive_seed(master, i, 0),
                 "player_policy": policy, "opponent_policy": OPPONENT, "stop_on_loss": True, "log": "full",
                 "battle_style": "shift"} for i in range(start, min(n, start + CHUNK))]
        rs = pool.map(reqs)
        bad = [r for r in rs if not r.get("ok")]
        if bad:
            raise RuntimeError(f"{len(bad)} failed requests for {policy} on {team}; first: {bad[0].get('error')}")
        for r in rs:
            if r["player_policy"] != policy:
                raise RuntimeError(f"worker ran {r['player_policy']}, requested {policy}")
            cleared.append(bool(r["cleared"]))
            first_seeds.append(r["battles"][0]["seed"])
            if not r["cleared"]:
                lost[next((b["trainer"] for b in r["battles"] if not b["won"]), "?")] += 1
        reduce_logs(rs, c)
        del rs
    wall = time.perf_counter() - t0
    e = {"team": team, "key": key, "policy": policy, "master": master, "n": n, "cleared": cleared,
         "first_seeds": first_seeds, "lost_at": dict(lost), "wall_s": round(wall, 1), "gauntlets_per_s": round(n / wall, 3),
         "sim_code_hash": pool.sim_code_hash, "counts": {**{k: v for k, v in c.items() if not isinstance(v, Counter)},
                                                         "moves": dict(c["moves"].most_common()),
                                                         "failed": dict(c["failed"].most_common())},
         "end": eastern_now()}
    SIDES.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(e))
    log(f"{key} on {team}: {sum(cleared)}/{n} cleared, {wall:.0f} s ({n / wall:.2f}/s)")
    return e


def calibrate(runs: int, workers: int | None) -> int:
    """The threshold team: the B2 winner with every level lowered by k, k = 1.., v4 on `runs` gauntlets each, until the clear
    rate falls below 0.75; the k whose rate is nearest 0.75 is written as b2thr.json."""
    from platsim.evaluate import load_and_validate
    from platsim.sim.pool import WorkerPool

    base = json.loads((TEAMS_DIR / "b2.json").read_text())
    rows = []
    with WorkerPool(workers) as pool:
        for k in range(1, 9):
            t = json.loads(json.dumps(base))
            for b in t["builds"]:
                b["start_level"] -= k
            path = TEAMS_DIR / f"b2minus{k}.json"
            path.write_text(json.dumps(t, indent=1))
            try:
                load_and_validate(path)
            except Exception as ex:  # a move or evolution not legal that low: stop
                log(f"k {k}: not legal ({ex}); stop")
                break
            e = run_side(pool, f"b2minus{k}", team_requests(f"b2minus{k}"), "v4", runs)
            rate = sum(e["cleared"]) / runs
            rows.append({"k": k, "levels": [b["start_level"] for b in t["builds"]], "rate": rate})
            print(f"k {k}: levels {rows[-1]['levels']} v4 clear {rate:.4f} ({runs} runs)", flush=True)
            if rate < 0.70:
                break
    best = min(rows, key=lambda r: abs(r["rate"] - 0.75))
    (TEAMS_DIR / "b2thr.json").write_text((TEAMS_DIR / f"b2minus{best['k']}.json").read_text())
    (OUT / "calibration.json").write_text(json.dumps({"rows": rows, "chosen": best, "end": eastern_now()}, indent=1))
    print(f"threshold team: k {best['k']} levels {best['levels']} rate {best['rate']:.4f} -> b2thr.json", flush=True)
    return 0


def pair(a: dict, b: dict) -> dict:
    from platsim.stats import mcnemar_exact, wilson_ci

    if a["first_seeds"] != b["first_seeds"]:
        raise RuntimeError(f"pairing broken on {a['team']}")
    cmp = mcnemar_exact(a["cleared"], b["cleared"])
    return {"team": a["team"], "a": a["key"], "b": b["key"], "n": cmp.n, "a_rate": round(cmp.a_rate, 4),
            "b_rate": round(cmp.b_rate, 4), "a_ci95": [round(x, 4) for x in wilson_ci(sum(a["cleared"]), cmp.n)],
            "b_ci95": [round(x, 4) for x in wilson_ci(sum(b["cleared"]), cmp.n)], "a_only": cmp.a_only, "b_only": cmp.b_only,
            "p": cmp.p_value, "verdict": cmp.verdict}


def report(runs: int) -> int:
    sides = {}
    for f in sorted(SIDES.glob(f"*__{runs}.json")):
        e = json.loads(f.read_text())
        sides[(e["team"], e["key"])] = e
    rows, md = [], ["# v5 R0 baseline", "", f"Written {eastern_now()}; {runs} paired gauntlets per side, Shift, decomp-ai.", "",
                    "| team | policy | clear [95% CI] | vs | only A / only B | p | lost at (top 3) | turns/gauntlet | status moves % | failed moves | voluntary switches/gauntlet | gauntlets/s |",
                    "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for team in TEAM_ORDER:
        ref = sides.get((team, REFERENCE))
        for key in POLICIES:
            e = sides.get((team, key))
            if e is None:
                continue
            c = e["counts"]
            vs = ref if key != REFERENCE else sides.get((team, "v4"))
            pr = pair(e, vs) if vs else None
            if pr:
                rows.append(pr)
            n = e["n"]
            total = c["attacks"] + c["status_moves"]
            md.append(f"| {team} | {key} | {sum(e['cleared']) / n:.4f} [{pr['a_ci95'][0]:.3f}, {pr['a_ci95'][1]:.3f}] | "
                      f"{vs['key'] if vs else ''} | {pr['a_only'] if pr else ''} / {pr['b_only'] if pr else ''} | "
                      f"{pr['p']:.3g} | " if pr else f"| {team} | {key} | {sum(e['cleared']) / n:.4f} | | | | ")
            md[-1] += (f"{', '.join(f'{k} {v}' for k, v in sorted(e['lost_at'].items(), key=lambda x: -x[1])[:3])} | "
                       f"{c['turns'] / n:.1f} | {100 * c['status_moves'] / max(1, total):.1f} | "
                       f"{sum(c['failed'].values())} ({', '.join(f'{k} {v}' for k, v in list(c['failed'].items())[:3])}) | "
                       f"{c['switch_voluntary'] / n:.2f} | {e['gauntlets_per_s']:.2f} |")
        v4, v2 = sides.get((team, "v4")), sides.get((team, "v2"))
        if v4 and v2:
            rows.append(pair(v4, v2))
    md += ["", "## v4 against v2 (018's comparison on today's model)", "", "| team | v4 | v2 | only v4 / only v2 | p |", "|---|---|---|---|---|"]
    md += [f"| {r['team']} | {r['a_rate']:.4f} | {r['b_rate']:.4f} | {r['a_only']} / {r['b_only']} | {r['p']:.3g} |"
           for r in rows if (r["a"], r["b"]) == ("v4", "v2")]
    (OUT / "report.json").write_text(json.dumps({"pairs": rows, "end": eastern_now()}, indent=1))
    (OUT / "report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mode", choices=("calibrate", "self", "run", "report"))
    ap.add_argument("--runs", type=int, default=None)
    ap.add_argument("--teams", default=",".join(TEAM_ORDER))
    ap.add_argument("--policies", default=",".join(POLICIES))
    ap.add_argument("--workers", type=int, default=None)
    a = ap.parse_args(argv)
    if a.mode == "report":
        return report(a.runs or 2000)
    assert_idle()
    if a.mode == "calibrate":
        return calibrate(a.runs or 500, a.workers)
    from platsim.sim.pool import WorkerPool

    with WorkerPool(a.workers) as pool:
        log(f"start {eastern_now()}; pool {pool.size} workers, sim_code_hash {pool.sim_code_hash}")
        if a.mode == "self":
            n = a.runs or 200
            x = run_side(pool, "b2", team_requests("b2"), "v4", n)
            y = run_side(pool, "b2", team_requests("b2"), "expectimax2-v4?kRoot=4", n)  # = v4's own value: same play
            pr = pair(x, y)
            print(f"pairing control (v4 vs v4 by its candidate name): only A {pr['a_only']} / only B {pr['b_only']}", flush=True)
            return 0 if pr["a_only"] == pr["b_only"] == 0 else 1
        for team in a.teams.split(","):
            reqs = team_requests(team)
            for key in a.policies.split(","):
                run_side(pool, team, reqs, key, a.runs or 2000)
        log(f"end {eastern_now()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
