"""033 T003 (research R6): which member of a team the League statuses most often in battle.

usage: uv run python specs/033-h4-lum-berry/scripts/exposure.py --team <team.json> [--runs 200] [--master 033-expose]
           [--workers 16] [--policy expectimax2-v4] [--battle-style shift] [--out <file.json>]

Plays `runs` gauntlets of the team (seeds derive_seed(master, i, 0)) against decomp-ai with stop_on_loss and full logs
(sim/gauntlet.mjs: log 'full'; paired_policies.py asks for 'none'), and counts `|-status|p1a: <name>|<status>` lines per
member and status. Showdown logs some lines twice (split lines), so each (battle, line index) is counted once by keeping
only lines outside the `|split|` duplicate block: a `|split|p1` line is followed by the secret and the public copy; the
public copy (the second) is skipped. Prints a table and writes the counts as JSON.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]


def status_lines(log: list[str]) -> list[tuple[str, str]]:
    """(member name, status) for each `|-status|p1a: ...` line, once per event (the public copy after |split| is skipped)."""
    out, skip = [], 0
    for line in log:
        if line.startswith("|split|"):
            skip = 2  # the next two lines are the secret and the public copy of one event
            continue
        if skip:
            skip -= 1
            if skip == 0:
                continue  # the public copy
        if line.startswith("|-status|p1a: "):
            parts = line.split("|")
            out.append((parts[2].removeprefix("p1a: "), parts[3]))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--team", type=Path, required=True)
    ap.add_argument("--runs", type=int, default=200)
    ap.add_argument("--master", default="033-expose")
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--policy", default="expectimax2-v4")
    ap.add_argument("--battle-style", default="shift", choices=("set", "shift"))
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args(argv)
    from platsim.evaluate import load_and_validate, worker_team
    from platsim.sim.pool import WorkerPool
    from platsim.sim.seeds import derive_seed

    team, led = load_and_validate(args.team)
    team_reqs = worker_team(team, led)
    reqs = [{"op": "gauntlet", "id": f"expose-{i}", "team": team_reqs, "seed": derive_seed(args.master, i, 0),
             "player_policy": args.policy, "opponent_policy": "decomp-ai", "stop_on_loss": True, "log": "full",
             "battle_style": args.battle_style} for i in range(args.runs)]
    with WorkerPool(args.workers) as pool:
        t0 = time.perf_counter()
        rs = pool.map(reqs)
        wall = time.perf_counter() - t0
        code_hash = pool.sim_code_hash
    bad = [r for r in rs if not r.get("ok")]
    if bad:
        print(f"{len(bad)} failed requests; first: {bad[0].get('error')}", file=sys.stderr)
        return 1
    per_member, per_pair, battles = Counter(), Counter(), 0
    for r in rs:
        for log in r["log"] or []:
            battles += 1
            for name, st in status_lines(log):
                per_member[name] += 1
                per_pair[(name, st)] += 1
    cleared = sum(bool(r["cleared"]) for r in rs)
    order = [b.species for b in team.builds] if hasattr(team, "builds") else []
    print(f"exposure: {args.runs} gauntlets ({battles} battles), {cleared} cleared, {wall:.1f} s, master {args.master}, "
          f"{args.battle_style}, sim_code_hash {code_hash}")
    for name, n in per_member.most_common():
        print(f"  {name}: {n}  " + ", ".join(f"{st} {c}" for (nm, st), c in sorted(per_pair.items()) if nm == name))
    if not per_member:
        print("  no |-status| line on the player's side")
    res = {"runs": args.runs, "battles": battles, "cleared": cleared, "master": args.master, "battle_style": args.battle_style,
           "policy": args.policy, "sim_code_hash": code_hash, "party_order": order,
           "per_member": dict(per_member), "per_member_status": {f"{n}|{s}": c for (n, s), c in per_pair.items()}}
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
