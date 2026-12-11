# ORB US100 con parametros fijos sobre Dukascopy 2018-2022 (validacion fuera del periodo FTMO)
# Uso: python3 orb_2018.py [csv]   (por defecto ../data/US100_M1_DUKA_2018_2022.csv)
import pandas as pd, numpy as np, sys, os
sys.path.insert(0,"."); 
from sim import sim_day, stats
f=sys.argv[1] if len(sys.argv)>1 else "../data/US100_M1_DUKA_2018_2022.csv"
df=pd.read_csv(f,parse_dates=["time"]); df["d"]=df.time.dt.normalize(); df["m"]=df.time.dt.hour*60+df.time.dt.minute
g=df.groupby("d").agg(o=("open","first"),h=("high","max"),l=("low","min"),c=("close","last"),n=("open","size")); g=g[g.n>300]
pc=g.c.shift(1); tr=np.maximum(g.h-g.l,np.maximum((g.h-pc).abs(),(g.l-pc).abs())); g["atr_prev"]=tr.rolling(14).mean().shift(1)
days={}
for d,sub in df[(df.m>=16*60+30)&(df.m<22*60+30)].groupby("d"):
    if d not in g.index or np.isnan(g.at[d,"atr_prev"]) or sub.m.iloc[0]>16*60+32: continue
    days[d]=dict(m=sub.m.values,o=sub.open.values,h=sub.high.values,l=sub.low.values,c=sub.close.values,sp=sub.spread.values*0.01,atr=g.at[d,"atr_prev"])
res=[(d,x) for d in sorted(days) for x in [sim_day(days[d])] if x is not None]
R=pd.DataFrame(res,columns=["d","R"]); R.to_csv("orb_duka_trades.csv",index=False)
print("Dias",len(days),"| ops",len(R)); print("TOTAL",stats(R.R.values))
for y,x in R.groupby(R.d.dt.year): print(" ",y,stats(x.R.values))
for nm,a,b in [("2018-2020 (fuera FTMO)","2018","2020-12-31"),("2020 crash feb-abr","2020-02-15","2020-04-30"),("2022 bajista","2022","2022-12-31")]:
    x=R[(R.d>=a)&(R.d<=b)]; print(nm,stats(x.R.values) if len(x) else "-")
# comparacion con FTMO en el solape (si existe)
import pickle
F=pickle.load(open("days.pkl","rb")); common=[d for d in days if d in F]
if common:
    a=np.array([sim_day(days[d]) for d in common],dtype=float); b=np.array([sim_day(F[d]) for d in common],dtype=float)
    ok=~np.isnan(a)&~np.isnan(b); print("Solape con FTMO:",len(common),"dias | misma senal",round(((np.isnan(a))==(np.isnan(b))).mean()*100,1),"% | corr R",round(np.corrcoef(a[ok],b[ok])[0,1],3),"| precio medio duka/ftmo cierres", round(np.mean([days[d]['c'][-1]/F[d]['c'][-1] for d in common]),4))
