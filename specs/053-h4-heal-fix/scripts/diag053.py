"""053 diagnosis (read-only): where H = 4 loses heal's R0 gauntlets that v5 clears.

  uv run python specs/053-h4-heal-fix/scripts/diag053.py prep      # heal's requests and seeds -> runs/053-evidence/diag/
  uv run python specs/053-h4-heal-fix/scripts/diag053.py replay    # both players, 16 workers, decision logs (diag053.mjs)
  uv run python specs/053-h4-heal-fix/scripts/diag053.py report    # identity vs cached sides, first divergences, counts
"""
from __future__ import annotations

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "research/v5-retune"))
sys.path.insert(0, str(REPO / "src"))
OUT = REPO / "runs/053-evidence"
DIAG = OUT / "diag"
MJS = Path(__file__).with_name("diag053.mjs")
N = 2000
WORKERS = 16
TEAM = "heal"
SIDES = {
    "v5": REPO / "runs/051-evidence/sides/heal__expectimax2-v4_kPly2_2_hitClear_1_horizon_1__2000.json",
    "h4": REPO / "runs/052-evidence/sides/heal__expectimax2-v4_kPly2_2_hitClear_1_horizon_4__2000.json",
}


def first_divergence(a: list, b: list) -> int | None:
    """Index of the first position where two decision lists differ (a shorter list differs at its end); None if equal."""
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return None if len(a) == len(b) else min(len(a), len(b))


def prep() -> None:
    import r0_baseline as R
    from platsim.sim.seeds import derive_seed

    DIAG.mkdir(parents=True, exist_ok=True)
    seeds = [derive_seed(f"v5-r0|{TEAM}", i, 0) for i in range(N)]
    (DIAG / f"{TEAM}_reqs.json").write_text(json.dumps({"team": R.team_requests(TEAM), "seeds": seeds, "opp": R.OPPONENT}))
    print(f"{TEAM}: {len(seeds)} seeds, first {seeds[0]}")


def replay(players=("v5", "h4"), n: int = N) -> None:
    reqs = DIAG / f"{TEAM}_reqs.json"
    step = -(-n // WORKERS)
    for p in players:
        procs = []
        for w in range(WORKERS):
            g0, g1 = w * step, min(n, (w + 1) * step)
            if g0 >= g1:
                continue
            out = DIAG / f"{p}_{w:02d}.jsonl"
            procs.append(subprocess.Popen(["node", str(MJS), "replay", p, str(reqs), str(g0), str(g1), str(out)]))
        codes = [q.wait() for q in procs]
        if any(codes):
            raise SystemExit(f"replay {p}: worker exit codes {codes}")
        print(f"replay {p}: {n} gauntlets done", flush=True)


def load(p: str) -> dict[int, dict]:
    rows = {}
    for f in sorted(DIAG.glob(f"{p}_*.jsonl")):
        for line in f.read_text().splitlines():
            r = json.loads(line)
            rows[r["g"]] = r
    return rows


def kind(d: dict) -> str:
    import r0_baseline as R

    c = d["choice"]
    if c.startswith("switch"):
        return "forced-switch" if d.get("forced") else "switch"
    if d.get("move"):
        return "attack" if R.category(d["move"]) == "attack" else f"status:{d['move']}"
    return c.split()[0]


def key(d: dict) -> tuple:
    return (d["trainer"], d["turn"], d["choice"])


def report() -> None:
    rows = {p: load(p) for p in SIDES}
    res = {"identity": {}}
    for p, path in SIDES.items():
        side = json.loads(path.read_text())
        got = [rows[p][g]["cleared"] for g in range(N)] if len(rows[p]) == N else None
        if got is None:
            raise SystemExit(f"{p}: {len(rows[p])} of {N} gauntlets replayed")
        bad = [g for g in range(N) if got[g] != side["cleared"][g]]
        seeds_bad = [g for g in range(N) if rows[p][g]["first_seed"] != side["first_seeds"][g]]
        res["identity"][p] = {"equal": N - len(bad), "first_mismatch": bad[0] if bad else None, "seed_mismatch": len(seeds_bad)}
        if bad or seeds_bad:
            print(json.dumps(res["identity"], indent=1))
            raise SystemExit(f"identity FAILED for {p}")
    v5, h4 = rows["v5"], rows["h4"]
    cls = {g: ("v5only" if v5[g]["cleared"] and not h4[g]["cleared"] else
               "h4only" if h4[g]["cleared"] and not v5[g]["cleared"] else
               "both" if v5[g]["cleared"] else "neither") for g in range(N)}
    res["classes"] = dict(Counter(cls.values()))
    res["lost_at"] = {c: {p: dict(Counter(rows[p][g]["lost_at"] for g in range(N) if cls[g] == c and rows[p][g]["lost_at"]))
                          for p in SIDES} for c in ("v5only", "h4only")}

    def divs(c: str) -> list[dict]:
        out = []
        for g in (g for g in range(N) if cls[g] == c):
            a, b = v5[g]["decisions"], h4[g]["decisions"]
            i = first_divergence([key(d) for d in a], [key(d) for d in b])
            if i is None:
                continue
            da, db = (a[i] if i < len(a) else None), (b[i] if i < len(b) else None)
            ref = da or db
            out.append({"g": g, "trainer": ref["trainer"], "turn": ref["turn"], "me": ref["me"], "foe": ref["foe"],
                        "v5": da and {"choice": da["choice"], "kind": kind(da)},
                        "h4": db and {"choice": db["choice"], "kind": kind(db)}})
        return out

    for c in ("v5only", "h4only"):
        D = divs(c)
        res[f"div_{c}"] = {
            "n": len(D),
            "by_trainer": dict(Counter(d["trainer"] for d in D).most_common()),
            "by_actives": dict(Counter(f"{d['trainer']}|{d['me']['sp'] if d['me'] else '-'}|{d['foe']['sp'] if d['foe'] else '-'}"
                                       for d in D).most_common(25)),
            "by_kinds": dict(Counter(f"{d['v5']['kind'] if d['v5'] else 'end'} -> {d['h4']['kind'] if d['h4'] else 'end'}"
                                     for d in D).most_common(25)),
            "examples": D[:40],
        }

    def lost_battle_kinds(p: str, c: str) -> dict:
        k, failed, missed = Counter(), Counter(), Counter()
        for g in (g for g in range(N) if cls[g] == c):
            r = rows[p][g]
            for d in r["decisions"]:
                if r["lost_at"] and d["trainer"] == r["lost_at"]:
                    k[kind(d)] += 1
                    if d.get("failed"):
                        failed[d["move"]] += 1
                    if d.get("missed"):
                        missed[d["move"]] += 1
        return {"kinds": dict(k.most_common(20)), "failed": dict(failed.most_common()), "missed": dict(missed.most_common(10))}

    res["lost_battle_v5only_h4"] = lost_battle_kinds("h4", "v5only")
    res["lost_battle_h4only_v5"] = lost_battle_kinds("v5", "h4only")

    def all_kinds(p: str, trainer: str) -> dict:
        k = Counter()
        for r in rows[p].values():
            for d in r["decisions"]:
                if d["trainer"] == trainer:
                    k[kind(d)] += 1
        return dict(k.most_common(15))

    res["cynthia_kinds"] = {p: all_kinds(p, "cynthia") for p in SIDES}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "diag.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if not k.startswith("div_")}, indent=1))
    for c in ("v5only", "h4only"):
        d = res[f"div_{c}"]
        print(c, d["n"], json.dumps(d["by_trainer"]), "\n kinds", json.dumps(d["by_kinds"], indent=0), "\n actives",
              json.dumps(d["by_actives"], indent=0))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "prep":
        prep()
    elif mode == "replay":
        replay(n=int(sys.argv[2]) if len(sys.argv) > 2 else N)
    elif mode == "report":
        report()
    else:
        raise SystemExit(__doc__)
