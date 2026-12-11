// Scratch diagnostic (047/R3a): log the root scores when the player picks a move the game will fail.
import { readFileSync } from 'node:fs';
const ROOT = '/home/grant/Desktop/platinum_sim/sim/';
let WON = 0;
const { DIVERGENCES_PATH, GENERATED_DIR, loadGameData } = await import(ROOT + 'gamedata.mjs');
const G = await import(ROOT + 'gauntlet.mjs');
const E = await import(ROOT + 'policy/expectimax2.mjs');
const gd = loadGameData({ dir: GENERATED_DIR, divergencesPath: DIVERGENCES_PATH });
const [reqFile, H, nSeeds] = [process.argv[2], process.argv[3], +process.argv[4] || 20];
const R = JSON.parse(readFileSync(reqFile, 'utf8'));
const name = `expectimax2-v4?kPly2=2&hitClear=1&horizon=${H}&horizonAttack=1`;
const inner = G.playerPolicyFor(name);
const opts = { ...E.V4_OPTS, kPly2: 2, hitClear: true, horizon: +H, horizonAttack: true, seedName: 'expectimax2-v4' };
let fails = 0, decisions = 0; const PICKS = {};
G.PLAYER_POLICIES.set(name, { ...inner, choose(ctx) {
  const c = inner.choose(ctx);
  const req = ctx.request;
  if (!req?.active?.[0] || req.forceSwitch) return c;
  decisions++;
  const me = ctx.battle.sides[ctx.side?.n ?? 0]?.active?.[0] ?? ctx.side.active[0];
  const mv = /^move (\d)/.exec(c);
  if (!mv) return c;
  const id = req.active[0].moves[+mv[1] - 1].id;
  PICKS[id] = (PICKS[id] ?? 0) + 1;
  const slotWish = ctx.battle.sides[0].slotConditions?.[0]?.wish;
  const fail = (id === 'wish' && slotWish) || (['softboiled', 'recover'].includes(id) && me.hp >= me.maxhp);
  if (fail) {
    fails++;
    const { acts, scores } = E.scoreActions(ctx, opts, name);
    const foe = ctx.battle.sides[1].active[0];
    console.log(`T${ctx.battle.turn} ${me.species.name} ${me.hp}/${me.maxhp} picks ${id}; foe ${foe?.species.name} ${foe?.hp}/${foe?.maxhp} ${foe?.status}`
      + ` wish=${slotWish?.duration}\n   ` + acts.map((a, i) => `${a.choice}=${scores[i].toFixed(4)}`).join('  '));
  }
  return c;
} });
for (const seed of R.seeds.slice(0, nSeeds)) {
  const r = G.runGauntlet(gd, { op: 'gauntlet', id: 'd', team: R.team, seed, player_policy: name, opponent_policy: R.opp, stop_on_loss: true, log: 'none', battle_style: 'shift' });
  if (r.cleared ?? r.result?.cleared) WON++;
}
console.log(JSON.stringify(Object.entries(PICKS).sort((a,b)=>b[1]-a[1])));
console.log(`H=${H}: ${fails} failing picks in ${decisions} move decisions; cleared ${WON}`);
