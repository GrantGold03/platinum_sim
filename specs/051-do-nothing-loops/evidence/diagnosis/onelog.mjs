import { readFileSync } from 'node:fs';
const ROOT = '/home/grant/Desktop/platinum_sim/sim/';
const { DIVERGENCES_PATH, GENERATED_DIR, loadGameData } = await import(ROOT + 'gamedata.mjs');
const G = await import(ROOT + 'gauntlet.mjs');
const gd = loadGameData({ dir: GENERATED_DIR, divergencesPath: DIVERGENCES_PATH });
const [team, gi, trainer, t0, t1] = [process.argv[2], +process.argv[3], process.argv[4], +process.argv[5], +process.argv[6]];
const R = JSON.parse(readFileSync(`${process.argv[1].replace(/[^/]+$/, '')}${team}_reqs.json`, 'utf8'));
const r = G.runGauntlet(gd, { op: 'gauntlet', id: 'd', team: R.team, seed: R.seeds[gi], player_policy: 'expectimax2-v5', opponent_policy: R.opp, stop_on_loss: true, log: 'full', battle_style: 'shift' });
const idx = r.battles.findIndex((x) => JSON.stringify(x.trainer).includes(trainer));
console.error(idx, typeof r.log[idx], r.battles.map((x) => JSON.stringify(x.trainer).slice(0, 40))); const L0 = r.log[idx]; const L = Array.isArray(L0) ? L0 : String(L0).split("\n"); let on = false;
for (const l of L) {
  const m = /^\|turn\|(\d+)/.exec(l); if (m) on = +m[1] >= t0 && +m[1] <= t1;
  if (on && /^\|(turn|move|-fail|-damage|-heal|switch|-status|-start|-end|cant|-activate|-immune|-miss|faint)\|/.test(l)) console.log(l);
}
