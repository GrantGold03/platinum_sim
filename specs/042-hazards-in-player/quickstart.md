# Quickstart: validating 042

1. `node --test sim/test/hazards.test.mjs` — engine rules (R1) and the player's constructed cases (spec Story 1).
2. `node --test sim/test/replay.test.mjs sim/test/expectimax2.test.mjs` — knob off, the replay matches.
3. Switch-off and identity: `specs/042-hazards-in-player/scripts/paired_policies.py --a 'expectimax2-v4?hazards=1' --b
   'expectimax2-v4?hazards=0' --teams bench,ref,file:runs/042-evidence/teams/b2-today.json,file:runs/042-evidence/teams/check.json
   --runs 200 --master-suffix 042-switchoff --count-moves`; compare the log hashes with `main`'s cached run (T003).
4. Control modes: `PLATSIM_X2_CHECK=1 PLATSIM_AI_CHECK=1 node sim/bench.mjs --policy 'expectimax2-v4?hazards=1' --json`.
5. The player check: the same script on the check team, 2,000 runs, master `042-hz1`, after `--self`.
6. Acceptance: `specs/042-hazards-in-player/scripts/acceptance.py --side branch --workers 16 --runs 2000`.
7. The report note: evaluate the check team and read Roserade's Toxic Spikes source line ("keep it as Roselia until Lv 28").
