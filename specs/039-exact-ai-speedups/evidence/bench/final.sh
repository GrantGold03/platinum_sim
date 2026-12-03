#!/bin/bash
cd /home/grant/Desktop/platinum_sim
S=/tmp/claude-1000/-home-grant-Desktop-platinum-sim/550e51a5-e363-4f21-886d-b7ff2d151788/scratchpad/c39; D=runs/039-evidence/bench
put() { rm -rf sim/ai && cp -r $S/$1 sim/ai; }
TZ=America/New_York date "+final start %-I:%M:%S %p %Z" >> $D/ab.status
for r in 1 2 3 4 5; do for v in main h; do put $v; node sim/bench.mjs --policy expectimax2-v4 --json > $D/fin-$v-v4-$r.json 2>/dev/null; echo "fin $v $r exit $?" >> $D/ab.status; done; done
for v in main h; do put $v
  node sim/bench.mjs --policy expectimax2-v2 --json > $D/fin-$v-v2.json 2>/dev/null; echo "fin $v v2 exit $?" >> $D/ab.status
  uv run platsim bench --policy expectimax2-v4 --workers 16 --no-single --json > $D/fin-$v-pool.json 2>/dev/null; echo "fin $v pool exit $?" >> $D/ab.status
  node runs/038-evidence/prof5/run_gauntlets.mjs --policy expectimax2-v4 --n 20 --teams bench,ref --block a --out $D/fin-$v-shift.json > $D/fin-$v-shift.log 2>&1; echo "fin $v shift exit $?" >> $D/ab.status
done
put h
PLATSIM_AI_CHECK=1 node sim/bench.mjs --policy expectimax2-v4 --json > $D/fin-check.json 2>/dev/null; echo "fin check exit $?" >> $D/ab.status
diff -r $S/h sim/ai > /dev/null && echo "final restored h" >> $D/ab.status
TZ=America/New_York date "+final end %-I:%M:%S %p %Z" >> $D/ab.status
