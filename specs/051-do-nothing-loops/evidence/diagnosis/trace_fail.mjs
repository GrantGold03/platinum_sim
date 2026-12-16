// Scratch diagnostic (051): replay v5 on R0 seeds; at every decision that picks a status move, record the search's scores
// for all options; afterwards mark whether the move failed in the game log (`-fail` / `-immune` right after it).
import { readFileSync, writeFileSync } from 'node:fs';
const ROOT = '/home/grant/Desktop/platinum_sim/sim/';
const { DIVERGENCES_PATH, GENERATED_DIR, loadGameData } = await import(ROOT + 'gamedata.mjs');
const G = await import(ROOT + 'gauntlet.mjs');
const E = await import(ROOT + 'policy/expectimax2.mjs');
const gd = loadGameData({ dir: GENERATED_DIR, divergencesPath: DIVERGENCES_PATH });
const [team, n0, n1, cacheFile, outFile] = [process.argv[2], +process.argv[3], +process.argv[4], process.argv[5], process.argv[6]];
const R = JSON.parse(readFileSync(`${process.argv[1].replace(/[^/]+$/, '')}${team}_reqs.json`, 'utf8'));
const cache = JSON.parse(readFileSync(cacheFile, 'utf8'));
const NAME = 'expectimax2-v5';
const inner = G.playerPolicyFor(NAME);
const pend = [];
const pct = (p) => p ? `${p.species.name}:${Math.round(100 * p.hp / p.maxhp)}${p.status ? '/' + p.status : ''}` : '-';
let gi = -1;
G.PLAYER_POLICIES.set(NAME, { ...inner, choose(ctx, ...rest) {
  const c = inner.choose(ctx, ...rest);
  const mv = /^move (\d)/.exec(c);
  const req = ctx.request;
  if (mv && req?.active?.[0]) {
    const id = req.active[0].moves[+mv[1] - 1].id;
    const b = ctx.battle;
    const me = b.sides[0].active[0], foe = b.sides[1].active[0];
    const mvName = req.active[0].moves[+mv[1] - 1].move;
    const cat = b.dex.moves.get(id).category;
    if (cat === 'Status') {
      const { acts, scores } = E.scoreActions(ctx, E.V5_OPTS, NAME);
      const sc = acts.map((a, i) => ({ a: a.kind === 'switch' ? 'sw>' + b.sides[0].pokemon[a.idx]?.species.name : (a.id ?? a.choice), s: +scores[i].toFixed(4) }));
      pend.push({ g: gi, b, at: b.log.length, mvName, id, trainer: ctx.trainer.name, turn: b.turn, me: pct(me), foe: pct(foe),
        foeSpe: foe?.getStat?.('spe'), meSpe: me?.getStat?.('spe'),
        sideMe: Object.keys(b.sides[0].sideConditions), sideFoe: Object.keys(b.sides[1].sideConditions), sc });
    }
  }
  return c;
} });
const rows = []; let match = 0, tot = 0;
for (let i = n0; i < n1; i++) {
  gi = i;
  const r = G.runGauntlet(gd, { op: 'gauntlet', id: 'd', team: R.team, seed: R.seeds[i], player_policy: NAME, opponent_policy: R.opp, stop_on_loss: true, log: 'none', battle_style: 'shift' });
  tot++; if (!!r.cleared === !!cache.cleared[i]) match++;
  for (const p of pend.splice(0)) {
    const L = p.b.log; let j = p.at, failed = null, used = false;
    for (; j < L.length; j++) {
      const parts = L[j].split('|');
      if (parts[1] === 'move' && parts[2].startsWith('p1') && parts[3] === p.mvName) {
        used = true; const nx = (L[j + 1] ?? '').split('|')[1];
        failed = nx === '-fail' ? 'fail' : nx === '-immune' ? 'immune' : nx === '-miss' ? 'miss' : 'ok';
        // what happened before it this turn (did the foe move first?)
        let k = j - 1, foeFirst = false;
        for (; k >= p.at; k--) { const q = L[k].split('|'); if (q[1] === 'turn') break; if (q[1] === 'move' && q[2].startsWith('p2')) foeFirst = true; }
        p.foeFirst = foeFirst; break;
      }
      if (parts[1] === 'turn') break;
    }
    delete p.b; p.used = used; p.result = failed; rows.push(p);
  }
}
console.log(JSON.stringify({ team, n0, n1, clearsMatch: `${match}/${tot}`, rows: rows.length }));
writeFileSync(outFile, JSON.stringify(rows));
