import json, glob, sys, collections, statistics as st
P = sys.argv[1]
for team in sys.argv[2:]:
    rows = [r for f in sorted(glob.glob(f"{P}/{team}_[0-9].json")) for r in json.load(open(f))]
    used = [r for r in rows if r["used"]]
    print(f"\n===== {team}: {len(rows)} status-move decisions, {len(used)} executed")
    C = collections.Counter((r["mvName"], r["result"]) for r in used)
    for mv in sorted({m for m, _ in C}, key=lambda m: -sum(v for (k, _), v in C.items() if k == m)):
        print(f"  {mv:14s}", {res: C[(mv, res)] for res in ["ok", "fail", "immune", "miss"] if C[(mv, res)]})
    bad = [r for r in used if r["result"] in ("fail", "immune")]
    print(f"  -- {len(bad)} failed/immune; per failed move: margin = chosen score - best other option")
    by = collections.defaultdict(list)
    for r in bad:
        ch = next((x["s"] for x in r["sc"] if x["a"] == r["id"]), None)
        oth = [x["s"] for x in r["sc"] if x["a"] != r["id"] and x["s"] is not None]
        best_other = max(oth) if oth else None
        r["margin"] = None if ch is None or best_other is None else round(ch - best_other, 4)
        r["chosen_s"] = ch
        by[r["mvName"]].append(r)
    for mv, rs in sorted(by.items(), key=lambda kv: -len(kv[1])):
        ms = [r["margin"] for r in rs if r["margin"] is not None]
        ff = sum(r.get("foeFirst", False) for r in rs)
        full = sum(r["me"].split(":")[1].split("/")[0] == "100" for r in rs)
        print(f"  {mv}: n={len(rs)} foeMovedFirst={ff} userAt100%={full} chosenScoreLtBestOther={sum(m<0 for m in ms)} "
              f"ties(|m|<1e-4)={sum(abs(m)<1e-4 for m in ms)} margin median={st.median(ms) if ms else None} "
              f"foeSideHasRocks={sum('stealthrock' in r['sideFoe'] for r in rs)} foeSideHasTspikes={sum('toxicspikes' in r['sideFoe'] for r in rs)}")
        trainers = collections.Counter(r["trainer"] for r in rs); print(f"      trainers {dict(trainers.most_common(5))}")
        for r in rs[:4]:
            print(f"      ex g{r['g']} {r['trainer']} T{r['turn']} {r['me']} vs {r['foe']} spe {r['meSpe']}/{r['foeSpe']} foeSide={r['sideFoe']} "
                  f"scores: " + " ".join(f"{x['a']}={x['s']}" for x in r["sc"]))
