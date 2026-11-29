# Monte Carlo condicionado al estado actual del challenge (23/10/2026)
import pickle, numpy as np, pandas as pd
combos,DL,M=pickle.load(open("grid.pkl","rb")); dl=pd.to_datetime(DL)
cur=[i for i,c in enumerate(combos) if c==dict(orm=10,body=10,atrpct=15,act=3,dist=1.0)][0]
r=M[cur]; ok=~np.isnan(r)
series={"OOS 2023-10→2026-09":r[ok&(dl>="2023-10-01")],"solo 2025 (estres)":r[ok&(dl.year==2025)]}
BAL0=10137.43; PEAK0=10137.43; BEST0=429.91
def mc(rs,risk,hc=0.05,n=20000,block=20,horizon=500,seed=11):
    rng=np.random.default_rng(seed); rs=rs-hc; L=len(rs); P=F=0; T=[]
    for _ in range(n):
        seq=[]
        while len(seq)<horizon:
            s=rng.integers(0,L-block); seq+=list(rs[s:s+block])
        bal,peak,best=BAL0,PEAK0,BEST0
        for t,x in enumerate(seq):
            pnl=max(x*risk*100,-300); bal+=pnl; peak=max(peak,bal); best=max(best,pnl)
            if bal<=peak-1000: F+=1; break
            prof=bal-10000
            if prof>=1000 and best<=0.5*prof: P+=1; T.append(t+1); break
    return round(P/n*100,1),round(F/n*100,1),(int(np.median(T)) if T else None)
print(f"Estado: balance {BAL0} | suelo {PEAK0-1000:.2f} | faltan {11000-BAL0:.2f} $")
for nm,s in series.items():
    print("==",nm)
    for k in [0.5,0.75,1.0,1.25,1.5,1.8]:
        a,b,c=mc(s,k); print(f"  riesgo {k}%: pasa {a}% | falla {b}% | ops medianas {c} | faltan {(11000-BAL0)/(k*100):.1f}R | colchon {1000/(k*100):.1f} perdidas")
