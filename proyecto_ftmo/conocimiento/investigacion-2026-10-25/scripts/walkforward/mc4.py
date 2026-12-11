# MC desde el estado actual con historico completo 2018-2026 (Dukascopy ajustado +0,04R hasta 2021-09, FTMO despues)
import pickle,numpy as np,pandas as pd
combos,DL,M=pickle.load(open("grid.pkl","rb"))
cur=[i for i,c in enumerate(combos) if c==dict(orm=10,body=10,atrpct=15,act=3,dist=1.0)][0]
ft=pd.Series(M[cur],index=pd.to_datetime(DL)).dropna()
du=pd.read_csv("orb_duka_trades.csv",parse_dates=["d"]).set_index("d").R
du=du[du.index<ft.index.min()]+0.04
full=pd.concat([du,ft]).sort_index(); full.to_csv("orb_R_2018_2026.csv")
def st(x): g=x[x>0].sum(); l=-x[x<0].sum(); eq=x.cumsum(); return f"n={len(x)} PF={g/l:.2f} R/op={x.mean():+.3f} DD={(eq.cummax()-eq).max():.1f}R"
print("Historico completo",st(full))
for y,x in full.groupby(full.index.year): print(" ",y,st(x))
BAL0=PEAK0=10137.43; BEST0=429.91
def mc(rs,risk,hc=0.05,n=20000,block=20,horizon=600,seed=11):
    rng=np.random.default_rng(seed); rs=rs-hc; L=len(rs); P=F=0; T=[]
    for _ in range(n):
        seq=np.concatenate([rs[s:s+block] for s in rng.integers(0,L-block,horizon//block+1)])
        bal,peak,best=BAL0,PEAK0,BEST0
        for t,x in enumerate(seq):
            pnl=max(x*risk*100,-300); bal+=pnl; peak=max(peak,bal); best=max(best,pnl)
            if bal<=peak-1000: F+=1; break
            if bal-10000>=1000 and best<=0.5*(bal-10000): P+=1; T.append(t+1); break
    return P/n*100,(int(np.median(T)) if T else 0)
S={"2018-2026 completo":full.values,"2018-2020 (nunca visto)":full[full.index<"2021"].values,"2020 (peor año)":full[full.index.year==2020].values}
print("\nProbabilidad de pasar desde balance 10.137 $ (coste extra 0,05R/op)")
print("riesgo | "+" | ".join(S))
for k in [0.5,0.75,1.0,1.25,1.5,1.8]:
    print(f"{k}% | "+" | ".join(f"{p:.0f}% ({t} ops)" for p,t in [mc(v,k) for v in S.values()]))
