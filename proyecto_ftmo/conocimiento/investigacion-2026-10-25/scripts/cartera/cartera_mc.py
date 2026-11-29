import pickle, numpy as np, pandas as pd
combos,DL,M=pickle.load(open("../walkforward/grid.pkl","rb"))
cur=[i for i,c in enumerate(combos) if c==dict(orm=10,body=10,atrpct=15,act=3,dist=1.0)][0]
us=pd.Series(M[cur],index=pd.to_datetime(DL)).dropna()
ge=pd.DataFrame(pickle.load(open("orb_ger_base.pkl","rb")),columns=["d","R"]).set_index("d").R
lo,hi=max(us.index.min(),ge.index.min()),min(us.index.max(),ge.index.max())
cal=pd.bdate_range(lo,hi)
J=pd.DataFrame({"us":us.reindex(cal),"de":ge.reindex(cal)})
J=J[J.notna().any(axis=1)]
both=J.dropna()
print(f"Solape {lo.date()}→{hi.date()} | dias {len(J)} | dias con ambos {len(both)}")
print("Correlacion R diario (dias con ambos):",round(both.us.corr(both.de),3), "| misma direccion de ganancia/perdida:",round(((both.us>0)==(both.de>0)).mean()*100,1),"%")
print("P(ambos pierden mismo dia):",round(((both.us<0)&(both.de<0)).mean()*100,1),"% vs independiente",round((both.us<0).mean()*(both.de<0).mean()*100,1),"%")
HC=0.05
A=J.fillna(np.nan).values
def mc(ru,rg,n=20000,block=20,horizon=600,seed=3):
    rng=np.random.default_rng(seed); L=len(A); P=F=0; T=[]
    for _ in range(n):
        idx=np.concatenate([np.arange(s,s+block) for s in rng.integers(0,L-block,horizon//block+1)])[:horizon]
        bal=peak=10000.; best=0
        for t,i in enumerate(idx):
            u,g=A[i]; pnl=0.
            if ru>0 and not np.isnan(u): pnl+=(u-HC)*ru*100
            if rg>0 and not np.isnan(g): pnl+=(g-HC)*rg*100
            pnl=max(pnl,-300); bal+=pnl; peak=max(peak,bal); best=max(best,pnl)
            if bal<=peak-1000: F+=1; break
            prof=bal-10000
            if prof>=1000 and t>=3 and best<=0.5*prof: P+=1; T.append(t+1); break
    return round(P/n*100,1),round(F/n*100,1),(int(np.median(T)) if T else None)
print("\nChallenge 1-Step 10K desde cero, coste extra 0,05R/op por sistema, bootstrap conjunto por bloques de 20 dias")
print("riesgo US100 | riesgo GER40 | pasa | falla | dias habiles medianos")
for ru,rg in [(1.0,0),(0,1.0),(0.75,0),(0.75,0.25),(0.75,0.5),(1.0,0.25),(1.0,0.5),(0.5,0.5),(0.75,0.75),(1.8,0),(1.25,0.5)]:
    a,b,c=mc(ru,rg); print(f"  {ru:>4}% | {rg:>4}% | {a}% | {b}% | {c}")
