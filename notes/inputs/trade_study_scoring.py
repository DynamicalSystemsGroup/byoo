"""Trade study v2: abstract vs fork, after the logical commonality review. Reproduces every number in the report."""
import numpy as np
crit=["C1 time to tagging","C2 12-mo effort","C3 wrong-abstraction risk (5=low)","C4 maintenance/drift",
      "C5 assurance consistency","C6 reversibility","C7 evidence for the hypothesis"]
w=np.array([.20,.15,.15,.15,.15,.10,.10])
S={"A Fork":           [5,3,5,2,3,4,2],
   "B Abstract (code)":[1,3,3,5,5,2,4],
   "C Fork+seams":     [4,4,4,3,3,5,4],
   "D Spec-first fork":[3,4,4,4,4,4,5]}
v1={"A Fork":[5,3,5,2,3,4,2],"B Abstract (code)":[1,3,2,5,5,2,4],"C Fork+seams":[4,4,4,3,3,5,4]}
# constraints
assert abs(w.sum()-1)<1e-12 and (w>0).all()
for v in S.values(): assert len(v)==7 and all(isinstance(x,int) and 1<=x<=5 for x in v)
names=list(S); M=np.array([S[n] for n in names])
tot=M@w
print("v2 weighted:",{n:round(float(t),2) for n,t in zip(names,tot)})
print("v1 weighted (A-C):",{n:round(float(np.dot(w,v)),2) for n,v in v1.items()})
def win(ww,MM=M): return names[int(np.argmax(MM@ww))]
print("\none-at-a-time weight sweep 0..0.8 (others rescaled):")
for i,c in enumerate(crit):
    prev=None; out=[]
    for wi in np.linspace(0,0.8,801):
        ww=w*(1-wi)/(1-w[i]); ww[i]=wi; n=win(ww)
        if n!=prev: out.append(f"{wi:.2f}->{n}"); prev=n
    print(" ",c,out)
rng=np.random.default_rng(0)
cnt={n:0 for n in names}
for _ in range(50000): cnt[win(rng.dirichlet(np.ones(7)))]+=1
print("\nrandom weights (Dirichlet(1), 50k):",{k:round(v/50000,3) for k,v in cnt.items()})
cnt={n:0 for n in names}
for _ in range(50000):
    P=np.clip(M+rng.integers(-1,2,M.shape),1,5); cnt[win(w,P)]+=1
print("random score error ±1 per cell, base weights (50k):",{k:round(v/50000,3) for k,v in cnt.items()})
cnt={n:0 for n in names}
for _ in range(50000):
    P=np.clip(M+rng.integers(-1,2,M.shape),1,5); cnt[win(rng.dirichlet(np.ones(7)),P)]+=1
print("both perturbed (50k):",{k:round(v/50000,3) for k,v in cnt.items()})
# D's most uncertain cell: C1 (does the spec block tagging?)
for c1 in (2,3,4):
    MM=M.copy(); MM[3,0]=c1; print(f"D with C1={c1}:",{n:round(float(t),2) for n,t in zip(names,MM@w)})
