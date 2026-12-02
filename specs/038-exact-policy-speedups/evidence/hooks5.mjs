// 038: module load hook that patches the SOURCE of sim/policy/expectimax2.mjs in memory with two counters (the repo file is
// never touched; each anchor must match exactly once or the run aborts):
//  (F) resolveTurn's end-state merge: branches per call, and how many share a cheap pre-key (turn + both actives' idx, hp, status)
//      with another branch of the same call (only those would need the full signature in a bucketed merge);
//  (E) damageOutcomes: calls, and repeats within one decision context X of (damage-table entry, t.hp, t.maxhp, hits, berry).
const TARGET = '/sim/policy/expectimax2.mjs';
const HELPERS = `
globalThis.__PH = { mergeCalls: 0, mergeBranches: 0, preKeyShared: 0, preKeyDistinct: 0, fullKeysMerged: 0,
  doCalls: 0, doRepeats: 0, ids: new WeakMap(), nextId: 1, perX: new WeakMap(),
  id(o) { let i = this.ids.get(o); if (!i) { i = this.nextId++; this.ids.set(o, i); } return i; },
  report() { const { ids, perX, id, report, ...r } = this; return r; } };
`;
const PATCHES = [
  ['  const merged = new Map();\n  for (const b of out) {',
   `  { const P = globalThis.__PH; P.mergeCalls++; const pk = new Map(); let live = 0;
    for (const b of out) { if (b.p <= 0) continue; live++; const a0 = b.S.sides[0], a1 = b.S.sides[1];
      const m0 = a0.mons[a0.active], m1 = a1.mons[a1.active];
      const k = b.S.turn + '|' + a0.active + ',' + (m0 ? m0.hp + ',' + m0.status : '-') + '|' + a1.active + ',' + (m1 ? m1.hp + ',' + m1.status : '-');
      pk.set(k, (pk.get(k) || 0) + 1); }
    P.mergeBranches += live; P.preKeyDistinct += pk.size; for (const n of pk.values()) if (n > 1) P.preKeyShared += n; }
  const merged = new Map();
  for (const b of out) {`],
  ['  const berry = resistBerryApplies(X, t, d); // 029: the first hit is halved (integer), the rest as rolled\n',
   `  const berry = resistBerryApplies(X, t, d); // 029: the first hit is halved (integer), the rest as rolled
  { const P = globalThis.__PH; P.doCalls++; let m = P.perX.get(X); if (!m) { m = new Set(); P.perX.set(X, m); }
    const k = P.id(d) + '|' + t.hp + '|' + t.maxhp + '|' + eff(rec) + '|' + (berry ? 1 : 0); if (m.has(k)) P.doRepeats++; else m.add(k); }
`],
];
export async function load(url, context, next) {
  const r = await next(url, context);
  if (!url.endsWith(TARGET)) return r;
  let src = String(r.source);
  for (const [a, b] of PATCHES) {
    const n = src.split(a).length - 1;
    if (n !== 1) throw new Error(`hooks5: anchor matched ${n} times: ${a.slice(0, 60)}`);
    src = src.replace(a, b);
  }
  return { ...r, source: HELPERS + src, shortCircuit: true };
}
