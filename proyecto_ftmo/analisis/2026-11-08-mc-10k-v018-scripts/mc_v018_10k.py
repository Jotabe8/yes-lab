# MC 08/11/2026: cuenta FTMO 1-Step 10K (...8006) desde el estado del 06/11, v017 (sin filtro) vs v018 (filtro vol p90)
import numpy as np,pandas as pd,sys
W=sys.argv[1]
A=pd.read_csv(W+"/orb_news_2018_2026.csv",parse_dates=["d"]).set_index("d").R
B=pd.read_csv(W+"/orb_news_vol90.csv",parse_dates=["d"]).set_index("d").R.reindex(A.index)
print("ops base",A.notna().sum(),"ops vol",B.notna().sum(),"R/op base %.3f vol %.3f"%(A.mean(),B.mean()))
BAL0=10283.14; PEAK0=10376.10; BEST0=429.91
def mc(sel,risk=1.0,hc=0.05,n=20000,block=20,horizon=800,seed=11):
    a=A[sel].values; b=B[sel].values; L=len(a); rng=np.random.default_rng(seed); out={}
    starts=rng.integers(0,L-block,(n,horizon//block+1))
    for name,rs in (("v017",a),("v018",b)):
        P=F=0; T=[]; TD=[]
        for k in range(n):
            idx=(starts[k][:,None]+np.arange(block)).ravel()
            bal,peak,best=BAL0,PEAK0,BEST0; ops=0
            for t,x in enumerate(rs[idx]):
                if not np.isfinite(x): continue
                ops+=1; pnl=max((x-hc)*risk*100,-300); bal+=pnl; peak=max(peak,bal); best=max(best,pnl)
                if bal<=peak-1000: F+=1; break
                if bal-10000>=1000 and best<=0.5*(bal-10000): P+=1; T.append(ops); TD.append(t+1); break
        out[name]=(P/n*100,F/n*100,int(np.median(T)),int(np.median(TD)))
    return out
S={"2018-2026 completo":A.index>="2018","2018-2022":A.index<"2023","2023-2026":A.index>="2023","2020 (crash)":A.index.year==2020}
for r in [1.0,1.25,1.5]:
  print(f"\nriesgo {r}%  | P(pasar) | P(perder) | ops mediana | dias habiles mediana")
  for k,s in S.items():
    o=mc(s,risk=r)
    for v,(p,f,t,td) in o.items(): print(f"{k:20s} {v}: {p:5.1f}% | {f:5.1f}% | {t} | {td}")
