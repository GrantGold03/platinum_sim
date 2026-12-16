import { readFileSync } from 'node:fs';
const ROOT = '/home/grant/Desktop/platinum_sim/sim/';
const { DIVERGENCES_PATH, GENERATED_DIR, loadGameData } = await import(ROOT + 'gamedata.mjs');
const G = await import(ROOT + 'gauntlet.mjs');
const E = await import(ROOT + 'policy/expectimax2.mjs');
const gd = loadGameData({ dir: GENERATED_DIR, divergencesPath: DIVERGENCES_PATH });
const [team, gi, trainer, turn] = [process.argv[2], +process.argv[3], process.argv[4], +process.argv[5]];
const R = JSON.parse(readFileSync(`/tmp/claude-1000/s/467657096261/scratchpad/d051/${team}_reqs.json`, 'utf8'));
const NAME = 'expectimax2-v5'; const inner = G.playerPolicyFor(NAME); let done = false;
G.PLAYER_POLICIES.set(NAME, { ...inner, choose(ctx, ...rest) {
  const c = inner.choose(ctx, ...rest); const b = ctx.battle;
  if (!done && ctx.trainer.name.toLowerCase().includes(trainer) && b.turn === turn) {
    done = true;
    console.log(`${team} g${gi} ${trainer} T${turn}: ${b.sides[0].active[0].species.name} vs ${b.sides[1].active[0].species.name}`);
    for (const w of [0.1, 0.25, 0.5, 0.75, 1.0]) {
      const { acts, scores } = E.scoreActions(ctx, { ...E.V5_OPTS, wFR: w }, NAME);
      const best = scores.indexOf(Math.max(...scores));
      console.log(`  wFR=${w}: pick ${acts[best].id ?? acts[best].choice} | ` + acts.map((a, i) => `${a.id ?? a.choice}=${scores[i] === -Infinity ? '-' : scores[i].toFixed(3)}`).join(' '));
    }
  }
  return c;
} });
G.runGauntlet(gd, { op: 'gauntlet', id: 'd', team: R.team, seed: R.seeds[gi], player_policy: NAME, opponent_policy: R.opp, stop_on_loss: true, log: 'none', battle_style: 'shift' });
