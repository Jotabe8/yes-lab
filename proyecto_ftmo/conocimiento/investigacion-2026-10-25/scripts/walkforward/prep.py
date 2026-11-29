# Prepara arrays por dia de sesion (servidor) desde US100 M1 FTMO
import pandas as pd, numpy as np, pickle
df=pd.read_csv("../data/US100_cash_M1_FTMO.csv",parse_dates=["time"])
df=df[df.time>="2021-01-21 22:00"].copy()
df["d"]=df.time.dt.normalize()
# D1 desde M1 (dia servidor) y ATR14 de Wilder simple (SMA de TR como MT5 iATR)
g=df.groupby("d").agg(o=("open","first"),h=("high","max"),l=("low","min"),c=("close","last"),n=("open","size"))
g=g[g.n>300]
pc=g.c.shift(1)
tr=np.maximum(g.h-g.l,np.maximum((g.h-pc).abs(),(g.l-pc).abs()))
g["atr_prev"]=tr.rolling(14).mean().shift(1)   # ATR del dia anterior
days={}
mins=df.time.dt.hour*60+df.time.dt.minute
df["m"]=mins
for d,sub in df[(df.m>=16*60+30)&(df.m<22*60+30)].groupby("d"):
    if d not in g.index or np.isnan(g.at[d,"atr_prev"]): continue
    if sub.m.iloc[0]>16*60+32: continue
    days[d]=dict(m=sub.m.values,o=sub.open.values,h=sub.high.values,l=sub.low.values,c=sub.close.values,
                 sp=sub.spread.values*0.01,atr=g.at[d,"atr_prev"])
pickle.dump(days,open("days.pkl","wb"))
print(len(days),min(days),max(days))
