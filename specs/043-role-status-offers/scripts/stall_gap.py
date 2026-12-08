"""043 T021 (research R10, spec User Story 3, FR-012): the stall gap. Two teams on the same seeds with the same player
(expectimax2-v4, Shift): A = the stall team (042's check team, Blissey Softboiled / Toxic / Protect / Stealth Rock), B = 042's check
team as it is (Blissey Ice Beam / Fire Blast / Thunderbolt / Stealth Rock). McNemar exact, Wilson intervals, the trainer each lost
gauntlet stopped at, the player's uses of Softboiled, Toxic, Protect, Stealth Rock and Blissey's attacks. A pairing control (--self:
B twice, 0 discordant pairs) runs first.

usage: uv run python specs/043-role-status-offers/scripts/stall_gap.py [--pairs 2000] [--seed 043-stall] [--workers 16] [--self]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "specs" / "019-e4-sampling-spike" / "scripts"))
from common import assert_idle, eastern_now  # noqa: E402

OUT = REPO / "runs/043-evidence/stall"
TEAMS = {"stall": REPO / "runs/043-evidence/teams/stall.json", "check": REPO / "runs/042-evidence/teams/check.json"}
POLICY = "expectimax2-v4"
TRACKED = ("Soft-Boiled", "Toxic", "Protect", "Stealth Rock", "Ice Beam", "Fire Blast", "Thunderbolt")


def uses(rs) -> dict:
    """The player's (p1) uses of the tracked moves by Blissey, and their failures (-fail on the next line)."""
    n = {}
    for r in rs:
        for lines in r.get("log") or []:
            for i, line in enumerate(lines):
                if not line.lower().startswith("|move|p1a: blissey|"):  # the log names it in capitals (BLISSEY)
                    continue
                mv = line.split("|")[3]
                if mv in TRACKED:
                    n[mv] = n.get(mv, 0) + 1
                    if i + 1 < len(lines) and lines[i + 1].split("|")[1:2] == ["-fail"]:
                        n[f"{mv} failed"] = n.get(f"{mv} failed", 0) + 1
    return dict(sorted(n.items()))


def side(pool, name: str, master: str, n: int) -> dict:
    from platsim.evaluate import load_and_validate, worker_team
    from platsim.sim.seeds import derive_seed

    team, led = load_and_validate(TEAMS[name])
    reqs = [{"op": "gauntlet", "team": worker_team(team, led), "seed": derive_seed(master, i, 0), "player_policy": POLICY,
             "opponent_policy": "decomp-ai", "stop_on_loss": True, "log": "full", "battle_style": "shift"} for i in range(n)]
    t0 = time.perf_counter()
    rs = pool.map(reqs)
    wall = time.perf_counter() - t0
    bad = [r for r in rs if not r.get("ok")]
    if bad:
        raise SystemExit(f"{len(bad)} failed requests on {name}: {bad[0].get('error')}")
    lost = [None if r["cleared"] else next((b["trainer"] for b in r["battles"] if not b["won"]), None) for r in rs]
    tally = {}
    for t in lost:
        if t:
            tally[t] = tally.get(t, 0) + 1
    return {"team": name, "cleared": [bool(r["cleared"]) for r in rs], "lost_at": dict(sorted(tally.items())),
            "seed0": [r["battles"][0]["seed"] for r in rs], "uses": uses(rs), "wall_s": round(wall, 1),
            "gauntlets_per_s": round(n / wall, 2), "sim_code_hash": pool.sim_code_hash}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pairs", type=int, default=2000)
    ap.add_argument("--seed", default="043-stall")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--self", action="store_true", dest="self_check")
    a = ap.parse_args(argv)
    assert_idle()
    from platsim.sim.pool import WorkerPool
    from platsim.stats import mcnemar_exact, wilson_ci

    OUT.mkdir(parents=True, exist_ok=True)
    start = eastern_now()
    with WorkerPool(a.workers) as pool:
        if a.self_check:
            x = side(pool, "check", a.seed + "|self", a.pairs)
            y = side(pool, "check", a.seed + "|self", a.pairs)
            c = mcnemar_exact(x["cleared"], y["cleared"])
            ok = c.a_only == 0 and c.b_only == 0
            print(f"pairing control ({a.pairs} pairs): only A {c.a_only} / only B {c.b_only}: {'OK' if ok else 'DISCORDANT'}", flush=True)
            (OUT / "self.json").write_text(json.dumps({"n": a.pairs, "a_only": c.a_only, "b_only": c.b_only, "ok": ok}))
            return 0 if ok else 1
        A = side(pool, "stall", a.seed, a.pairs)
        B = side(pool, "check", a.seed, a.pairs)
    if A["seed0"] != B["seed0"]:
        raise SystemExit("pairing broken: first-battle seeds differ")
    c = mcnemar_exact(A["cleared"], B["cleared"])
    row = {"start": start, "end": eastern_now(), "n": c.n, "seed": a.seed, "policy": POLICY,
           "stall_rate": round(c.a_rate, 4), "stall_ci95": [round(v, 4) for v in wilson_ci(sum(A["cleared"]), c.n)],
           "check_rate": round(c.b_rate, 4), "check_ci95": [round(v, 4) for v in wilson_ci(sum(B["cleared"]), c.n)],
           "stall_only": c.a_only, "check_only": c.b_only, "p_value": c.p_value, "verdict": c.verdict,
           "stall_lost_at": A["lost_at"], "check_lost_at": B["lost_at"], "stall_uses": A["uses"], "check_uses": B["uses"],
           "gauntlets_per_s": {"stall": A["gauntlets_per_s"], "check": B["gauntlets_per_s"]}, "sim_code_hash": A["sim_code_hash"]}
    (OUT / "stall_gap.json").write_text(json.dumps(row, indent=1))
    print(json.dumps(row, indent=1), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
