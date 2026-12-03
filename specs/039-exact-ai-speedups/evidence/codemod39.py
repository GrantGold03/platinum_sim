import re,sys
def region(s, start_pat):
    i=s.index(start_pat); j=s.index('{\n', i); d=0; k=j
    while True:
        c=s[k]
        if c=='{': d+=1
        elif c=='}':
            d-=1
            if d==0: return j+2, k
        k+=1
def rewrite(path, funcs, call_res, builder, ctxexpr, imp_old, imp_new, after=None):
    s=open(path).read(); names=set()
    for f in funcs:
        b0,b1=region(s,f); body=s[b0:b1]
        def sub(m): names.add(m.group(1)); return f'KR.{m.group(1)}'
        nb=body
        for r in call_res: nb=re.sub(r, sub, nb)
        assert nb!=body, f
        assert 'KR' not in body, f
        line=f'  const KR = hoisted({ctxexpr}, {builder}); // 039 D: hot constant names, resolved once per table\n'
        if after:
            ai=nb.index(after)+len(after)+1; nb=nb[:ai]+line+nb[ai:]
        else: nb=line+nb
        s=s[:b0]+nb+s[b1:]
    lit=',\n'.join(f"    {n}: C.get('{n}')" for n in sorted(names))
    s+=f"\n// 039 D: the constant names the hot routines above compare against, resolved once per constants table\n// (constants.mjs `hoisted`).\nfunction {builder}(C) {{\n  return {{\n{lit},\n  }};\n}}\n"
    assert s.count(imp_old)==1, imp_old; s=s.replace(imp_old,imp_new,1)
    open(path,'w').write(s); print(path, len(names), 'names')
LIT="'([A-Z][A-Z0-9_]*)'"
rewrite('calcdamage.mjs', ['export function calcDamage(', 'export function moveType('], [r"\bmv\("+LIT+r"\)", r"\bK\(ai, "+LIT+r"\)"], 'calcdamageConsts', 'env.ai.constants',
  "import { DECOMP_ROOT, readList } from './constants.mjs';", "import { DECOMP_ROOT, hoisted, readList } from './constants.mjs';")
rewrite('choose.mjs', ['export function battlerHeldItemEffect(', 'function moveImprisoned(', 'export function checkInvalidMoves('], [r"\bK\(ai, "+LIT+r"\)", r"\bC\("+LIT+r"\)"], 'chooseConsts', 'ai.constants',
  "import { DECOMP_ROOT } from './constants.mjs';", "import { DECOMP_ROOT, hoisted } from './constants.mjs';")
rewrite('adapter.mjs', ['export function createAdapter('], [r"\bK\("+LIT+r"\)"], 'adapterConsts', 'C',
  "import { DECOMP_ROOT, loadConstants } from './constants.mjs';", "import { DECOMP_ROOT, hoisted, loadConstants } from './constants.mjs';", after='  const C = T.C;')
