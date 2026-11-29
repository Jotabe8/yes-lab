import pickle, numpy as np, pandas as pd
from sim import stats, days
combos,DL,M=pickle.load(open("grid.pkl","rb"))
dl=pd.to_datetime(DL)
def idx(**p): return [i for i,c in enumerate(combos) if c==dict(**p)][0]
cur=idx(orm=10,body=10,atrpct=15,act=3,dist=1.0)
simple=idx(orm=10,body=10,atrpct=15,act=0,dist=1.0)
top=idx(orm=15,body=30,atrpct=10,act=0,dist=1.0)
# split por lado y año
for name,i in [("actual AGR",cur),("sin trailing",simple),("mejor rejilla*",top)]:
    r=M[i]; ok=~np.isnan(r)
    print(name, stats(r[ok]))
    for y in range(2022,2027):
        ry=r[ok&(dl.year==y)]; print("   ",y,stats(ry)["avgR"],stats(ry)["pf"],end="")
    print()
# lado
dirs=[]
for d in DL:
    D=days[d]; m=D["m"]; ri=np.where((m>=990)&(m<1000))[0]
    dirs.append(np.sign(D["c"][ri[-1]]-D["o"][ri[0]]) if len(ri) else 0)
dirs=np.array(dirs)
r=M[cur]; ok=~np.isnan(r)
print("LONG",stats(r[ok&(dirs>0)]),"SHORT",stats(r[ok&(dirs<0)]))
# Monte Carlo FTMO 1-Step 10K: objetivo +10%, perdida max trailing 10% desde maximo de balance cerrado, diaria 3% (1 trade/dia -> perdida diaria = 1 trade), max 1 trade/dia
def mc(rser,risk,haircut,n=20000,block=20,horizon=250,seed=1):
    rng=np.random.default_rng(seed); r=rser-haircut; L=len(r)
    res=dict(pass_=0,fail=0,open_=0); tdays=[]
    for _ in range(n):
        seq=[]
        while len(seq)<horizon:
            s=rng.integers(0,L-block); seq+=list(r[s:s+block])
        bal=10000; peak=10000
        for t,x in enumerate(seq[:horizon]):
            pnl=x*risk/100*bal if False else x*risk/100*10000
            if pnl < -300: pnl=-300   # el EA corta al 3% diario (aprox)
            bal+=pnl; peak=max(peak,bal)
            if bal<=peak-1000: res["fail"]+=1; break
            if bal>=11000 and t>=3: res["pass_"]+=1; tdays.append(t+1); break
        else: res["open_"]+=1
    return {k:round(v/n*100,1) for k,v in res.items()}, (int(np.median(tdays)) if tdays else None)
oos_def=r[ok&(dl>=pd.Timestamp("2023-10-01"))]
print("serie OOS default n=",len(oos_def))
for hc in [0.0,0.05,0.10]:
    for risk in [0.5,1.0,1.8]:
        print(f"haircut {hc}R risk {risk}%:",mc(oos_def,risk,hc))
