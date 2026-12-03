#!/bin/bash
# 039 A/B: ab.sh A B N TAG. A and B are directories under $S/c39 holding full copies of sim/ai (state snapshots).
# Runs N interleaved pairs of the v4 bench (A then B), restores the working copy to B and verifies it.
cd /home/grant/Desktop/platinum_sim
S=/tmp/claude-1000/-home-grant-Desktop-platinum-sim/550e51a5-e363-4f21-886d-b7ff2d151788/scratchpad/c39; D=runs/039-evidence/bench; A=$1; B=$2; N=$3; T=$4
put() { rm -rf sim/ai && cp -r $S/$1 sim/ai; }
TZ=America/New_York date "+$T start %-I:%M:%S %p %Z" >> $D/ab.status
for r in $(seq 1 $N); do for v in $A $B; do put $v; node sim/bench.mjs --policy expectimax2-v4 --json > $D/$T-$v-$r.json 2>/dev/null; echo "$T $v $r exit $?" >> $D/ab.status; done; done
put $B; diff -r $S/$B sim/ai > /dev/null && echo "$T restored $B" >> $D/ab.status
TZ=America/New_York date "+$T end %-I:%M:%S %p %Z" >> $D/ab.status
python3 - "$D" "$T" "$A" "$B" "$N" <<'P'
import json,statistics,sys
D,T,A,B,N=sys.argv[1:]; N=int(N)
g=lambda v,r: json.load(open(f'{D}/{T}-{v}-{r}.json'))
a=[g(A,r) for r in range(1,N+1)]; b=[g(B,r) for r in range(1,N+1)]
rs=[y['gauntlets_per_s']/x['gauntlets_per_s'] for x,y in zip(a,b)]
print(T, A, [x['gauntlets_per_s'] for x in a], B, [x['gauntlets_per_s'] for x in b])
print(T, 'pair ratios', [round(r,4) for r in rs], 'median', round(statistics.median(rs),4), 'digests', {x['digest_full'][:8] for x in a+b})
P
