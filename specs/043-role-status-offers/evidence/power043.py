import random
from math import comb
def p_two_sided(a,b):
    n=a+b
    if n==0: return 1.0
    k=min(a,b); t=sum(comb(n,i) for i in range(k+1))/2**n
    return min(1.0,2*t)
def run(N, d, delta, rng):
    # per pair: discordant with prob d; new-only with prob (d+delta)/2, cur-only (d-delta)/2
    pa=(d+delta)/2; pb=(d-delta)/2
    a=b=0
    for _ in range(N):
        u=rng.random()
        if u<pa: a+=1
        elif u<pa+pb: b+=1
    return a,b
def B(N,d,delta,rng):
    a,b=run(2*N,d,delta,rng); return (a>b and p_two_sided(a,b)<0.05), 2*N
def C(N,d,delta,rng):
    a=b=0; n=0
    for step in range(4):
        x,y=run(N,d,delta,rng); a+=x;b+=y;n+=N
        p=p_two_sided(a,b)
        if p<0.05: return (a>b), n
        if p>=0.25: return False, n
    return False, n
def A(N,d,delta,rng):
    a,b=run(N,d,delta,rng); return (a>b and p_two_sided(a,b)<0.05), N
rng=random.Random(43); T=4000; N=100
for d in (0.08,0.15):
  print(f"discordant rate {d}")
  for delta in (0.0,0.02,0.03,0.05):
    row=[]
    for name,f in (("A",A),("B",B),("C",C)):
        ad=0; runs=0
        for _ in range(T):
            x,n=f(N,d,delta,rng); ad+=x; runs+=n
        row.append(f"{name}: adopt {ad/T:5.1%} runs {runs/T:4.0f}")
    print(f"  gain {delta:.2f} | "+" | ".join(row))
def C5(N,d,delta,rng):
    a=b=0; n=0
    for step in range(4):
        x,y=run(N,d,delta,rng); a+=x;b+=y;n+=N
        p=p_two_sided(a,b)
        if p<0.05: return (a>b), n
        if p>=0.5 or a<=b: return False, n
    return False, n
print("C with band 0.05-0.5, stop early when the new set is not ahead")
for d in (0.08,0.15):
  for delta in (0.0,0.02,0.03,0.05):
    ad=runs=0
    for _ in range(T):
        x,n=C5(N,d,delta,rng); ad+=x; runs+=n
    print(f"  d {d} gain {delta:.2f}: adopt {ad/T:5.1%} runs {runs/T:4.0f}")
