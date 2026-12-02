#!/bin/bash
# 038 measurement batch: TAG names the code state (main, us1, us2, us3, final). Alone, sequential.
# usage: measure.sh TAG [full]   (full adds v2, the 16-worker pool and the Shift profile harness)
cd /home/grant/Desktop/platinum_sim
T=$1; D=runs/038-evidence/bench
TZ=America/New_York date "+$T start %-I:%M:%S %p %Z" >> $D/measure.status
for r in 1 2 3 4 5; do
  node sim/bench.mjs --policy expectimax2-v4 --json > $D/$T-v4-$r.json 2> $D/$T-v4-$r.err; echo "$T v4 run $r exit $?" >> $D/measure.status
done
if [ "$2" = full ]; then
  node sim/bench.mjs --policy expectimax2-v2 --json > $D/$T-v2.json 2> $D/$T-v2.err; echo "$T v2 exit $?" >> $D/measure.status
  uv run platsim bench --policy expectimax2-v4 --workers 16 --no-single --json > $D/$T-pool.json 2> $D/$T-pool.err; echo "$T pool exit $?" >> $D/measure.status
  node runs/038-evidence/prof5/run_gauntlets.mjs --policy expectimax2-v4 --n 20 --teams bench,ref --block a --out $D/$T-shift.json > $D/$T-shift.log 2>&1; echo "$T shift exit $?" >> $D/measure.status
fi
TZ=America/New_York date "+$T end %-I:%M:%S %p %Z" >> $D/measure.status
