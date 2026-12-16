// Scratch (051 R1): first-ply breakdown of v5's root at a chosen position.
import { readFileSync } from 'node:fs';
const ROOT = '/home/grant/Desktop/platinum_sim/sim/';
const { DIVERGENCES_PATH, GENERATED_DIR, loadGameData } = await import(ROOT + 'gamedata.mjs');
const G = await import(ROOT + 'gauntlet.mjs');
const E = await import(ROOT + 'policy/expectimax2.mjs');
const I = E._internal;
const gd = loadGameData({ dir: GENERATED_DIR, divergencesPath: DIVERGENCES_PATH });
const [team, gi, trainer, turn, optsTag] = [process.argv[2], +process.argv[3], process.argv[4], +process.argv[5], process.argv[6] ?? 'v5'];
const R = JSON.parse(readFileSync(`/tmp/claude-1000/s/467657096261/scratchpad/d051/${team}_reqs.json`, 'utf8'));
const NAME = 'expectimax2-v5';
const inner = G.playerPolicyFor(NAME);
const O = optsTag === 'v5' ? E.V5_OPTS : { ...E.V4_OPTS, kPly2: 2, seedName: 'expectimax2-v4' };
const hp = (S, s) => { const m = I.cloneState(S).sides[s]; const a = m.mons[m.active]; return a ? `${a.hp}/${a.maxhp}${a.status ? ' ' + a.status : ''}` : 'none'; };
let done = false;
G.PLAYER_POLICIES.set(NAME, { ...inner, choose(ctx, ...rest) {
  const c = inner.choose(ctx, ...rest);
  const b = ctx.battle;
  if (!done && ctx.trainer.name.toLowerCase().includes(trainer) && b.turn === turn) {
    done = true;
    const { X, acts, scores, opp } = E.scoreActions(ctx, O, NAME);
    const S = X.root;
    console.log(`T${turn} chose ${c}; root me ${hp(S, 0)} foe ${hp(S, 1)}; leaf(root)=${I.leafValue(X, S).toFixed(3)}`);
    console.log('opp prediction: ' + opp.map((o) => `${o.p.toFixed(2)}:${o.act.kind}${o.act.id ? '/' + o.act.id : o.act.idx != null ? '/' + o.act.idx : ''}`).join(' '));
    acts.forEach((a, i) => {
      if (a.kind !== 'move') return;
      console.log(` ${a.id} q=${scores[i].toFixed(3)}`);
      for (const { p, act } of opp) for (const br of I.resolveTurn(X, S, a, act)) {
        const v = I.valuePly2(X, br.S);
        console.log(`    opp ${act.kind}${act.id ? '/' + act.id : ''} p=${(p * br.p).toFixed(3)} -> me ${hp(br.S, 0)} foe ${hp(br.S, 1)} leaf1=${I.leafValue(X, br.S).toFixed(3)} v2=${v.toFixed(3)}`);
      }
    });
  }
  return c;
} });
G.runGauntlet(gd, { op: 'gauntlet', id: 'd', team: R.team, seed: R.seeds[gi], player_policy: NAME, opponent_policy: R.opp, stop_on_loss: true, log: 'none', battle_style: 'shift' });
