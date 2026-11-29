import pandas as pd, numpy as np, pickle, glob, os
fs=sorted(glob.glob(os.path.expandvars("$HOME/work/ger/part_*.pkl")))
m=pd.concat([pd.read_pickle(f) for f in fs])
m=m.groupby(level=0).agg(open=("open","first"),high=("high","max"),low=("low","min"),close=("close","last"),spread=("spread","mean"))
m.to_pickle(os.path.expandvars("$HOME/work/ger/GER40_M1.pkl"))
m["d"]=m.index.normalize()
g=m.groupby("d").agg(o=("open","first"),h=("high","max"),l=("low","min"),c=("close","last"),n=("open","size"))
g=g[g.n>300]; pc=g.c.shift(1)
tr=np.maximum(g.h-g.l,np.maximum((g.h-pc).abs(),(g.l-pc).abs())); g["atr_prev"]=tr.rolling(14).mean().shift(1)
# hora Frankfurt: servidor = NY+7
ny=(m.index-pd.Timedelta(hours=7)).tz_localize("America/New_York",ambiguous="NaT",nonexistent="NaT")
be=ny.tz_convert("Europe/Berlin")
m["bm"]=be.hour*60+be.minute
days={}
sess=m[(m.bm>=9*60)&(m.bm<17*60+25)]
for d,sub in sess.groupby("d"):
    if d not in g.index or np.isnan(g.at[d,"atr_prev"]) or sub.bm.iloc[0]>9*60+2: continue
    days[d]=dict(m=sub.bm.values,o=sub.open.values,h=sub.high.values,l=sub.low.values,c=sub.close.values,sp=sub.spread.values*0.01,atr=g.at[d,"atr_prev"])
pickle.dump(days,open(os.path.expandvars("$HOME/work/ger/days_ger.pkl"),"wb"))
print(len(days),min(days),max(days),"spread mediano",round(float(np.median(sess.spread))/100,2))
