#!/bin/bash
# 038 T014: interleaved main vs final (swaps the two changed sim files), then pool, Shift and control on both sides. Alone.
cd /home/grant/Desktop/platinum_sim
S=/tmp/claude-1000/-home-grant-Desktop-platinum-sim/550e51a5-e363-4f21-886d-b7ff2d151788/scratchpad; D=runs/038-evidence/bench
put() { cp $S/code/$1/expectimax2.mjs sim/policy/expectimax2.mjs; cp $S/code/$1/bench.mjs sim/bench.mjs; }
TZ=America/New_York date "+final start %-I:%M:%S %p %Z" >> $D/measure.status
for r in 1 2 3 4 5; do for v in main final; do put $v; node sim/bench.mjs --policy expectimax2-v4 --json > $D/fin-$v-v4-$r.json 2>/dev/null; echo "fin $v v4 $r exit $?" >> $D/measure.status; done; done
for v in main final; do put $v
  node sim/bench.mjs --policy expectimax2-v2 --json > $D/fin-$v-v2.json 2>/dev/null; echo "fin $v v2 exit $?" >> $D/measure.status
  uv run platsim bench --policy expectimax2-v4 --workers 16 --no-single --json > $D/fin-$v-pool.json 2>/dev/null; echo "fin $v pool exit $?" >> $D/measure.status
  node runs/038-evidence/prof5/run_gauntlets.mjs --policy expectimax2-v4 --n 20 --teams bench,ref --block a --out $D/fin-$v-shift.json > $D/fin-$v-shift.log 2>&1; echo "fin $v shift exit $?" >> $D/measure.status
done
put final
PLATSIM_X2_CHECK=1 node sim/bench.mjs --policy expectimax2-v4 --json > $D/fin-check.json 2>/dev/null; echo "fin check exit $?" >> $D/measure.status
cmp $S/code/final/expectimax2.mjs sim/policy/expectimax2.mjs && cmp $S/code/final/bench.mjs sim/bench.mjs && echo "restored final" >> $D/measure.status
TZ=America/New_York date "+final end %-I:%M:%S %p %Z" >> $D/measure.status
