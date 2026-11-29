import pickle, numpy as np, pandas as pd
combos,DL,M=pickle.load(open("grid.pkl","rb")); dl=pd.to_datetime(DL)
cur=[i for i,c in enumerate(combos) if c==dict(orm=10,body=10,atrpct=15,act=3,dist=1.0)][0]
r=M[cur]; ok=~np.isnan(r)
series={"OOS 2023-10→2026-09":r[ok&(dl>="2023-10-01")],"solo 2025 (estrés)":r[ok&(dl.year==2025)]}
def mc(rs,risk,hc,n=20000,block=20,horizon=500,seed=7):
    rng=np.random.default_rng(seed); rs=rs-hc; L=len(rs); P=F=0; T=[]
    for _ in range(n):
        seq=[]
        while len(seq)<horizon:
            s=rng.integers(0,L-block); seq+=list(rs[s:s+block])
        bal=peak=10000.0; best=0
        for t,x in enumerate(seq):
            pnl=max(x*risk*100,-300); bal+=pnl; peak=max(peak,bal); best=max(best,pnl)
            if bal<=peak-1000: F+=1; break
            prof=bal-10000
            if prof>=1000 and t>=3 and best<=0.5*prof: P+=1; T.append(t+1); break
    return round(P/n*100,1),round(F/n*100,1),(int(np.median(T)) if T else None)
for nm,s in series.items():
    print("==",nm,"n=",len(s),"avgR",round(s.mean(),3))
    for hc in [0.0,0.05,0.10]:
        print("  coste extra",hc,"R:"," | ".join(f"riesgo {k}%: pasa {a}% falla {b}% ({c} ops)" for k in [0.5,0.75,1.0,1.8] for a,b,c in [mc(s,k,hc)]))
