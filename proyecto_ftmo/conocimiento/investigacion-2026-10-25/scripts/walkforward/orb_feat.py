# Operaciones del ORB US100 2018-2026 con variables de contexto (sin mirar al futuro)
import pickle,numpy as np,pandas as pd
def day(D):
    m=D["m"]; s=16*60+30; rng=(m>=s)&(m<s+10)
    if rng.sum()<8: return None
    o,h,l,c,sp=D["o"],D["h"],D["l"],D["c"],D["sp"]; ri=np.where(rng)[0]
    r=h[ri].max()-l[ri].min()
    if r<=0: return None
    b=c[ri[-1]]-o[ri[0]]
    if abs(b)<r*0.10: return None
    dr=1 if b>0 else -1
    ei=np.where((m>=s+10)&(m<=s+15))[0]
    if len(ei)==0: return None
    k=ei[0]; R=D["atr"]*0.15
    if dr==1: ent=o[k]+sp[k]; fav=h[k:]-ent; adv=l[k:]; oo=o[k:]
    else: ent=o[k]; fav=ent-(l[k:]+sp[k:]); adv=h[k:]+sp[k:]; oo=o[k:]+sp[k:]
    cm=np.concatenate([[0],np.maximum.accumulate(fav)[:-1]])
    stop=ent+dr*np.where(cm>=3*R,cm-R,-R); hit=(adv<=stop) if dr==1 else (adv>=stop)
    if hit.any():
        j=np.argmax(hit); px=stop[j] if j==0 else (min(oo[j],stop[j]) if dr==1 else max(oo[j],stop[j]))
    else: px=c[-1] if dr==1 else c[-1]+sp[-1]
    return dict(R=dr*(px-ent)/R,dir=dr,orr=r/D["atr"],open=o[ri[0]],last=c[-1],atr=D["atr"])
rows=[]; LAST={}
F=pickle.load(open("days.pkl","rb"))
for d,D in F.items():
    LAST[d]=D['c'][-1]
    x=day(D)
    if x: x.update(d=d,src="ftmo"); rows.append(x)
df=pd.read_csv("../data/US100_M1_DUKA_2018_2022.csv",parse_dates=["time"]); df=df[df.time<min(F)]
df["d"]=df.time.dt.normalize(); df["m"]=df.time.dt.hour*60+df.time.dt.minute
g=df.groupby("d").agg(o=("open","first"),h=("high","max"),l=("low","min"),c=("close","last"),n=("open","size")); g=g[g.n>300]
pc=g.c.shift(1); tr=np.maximum(g.h-g.l,np.maximum((g.h-pc).abs(),(g.l-pc).abs())); g["atr"]=tr.rolling(14).mean().shift(1)
for d,sub in df[(df.m>=16*60+30)&(df.m<22*60+30)].groupby("d"):
    LAST[d]=sub.close.values[-1]
    if d not in g.index or np.isnan(g.at[d,"atr"]) or sub.m.iloc[0]>16*60+32: continue
    x=day(dict(m=sub.m.values,o=sub.open.values,h=sub.high.values,l=sub.low.values,c=sub.close.values,sp=sub.spread.values*0.01,atr=g.at[d,"atr"]))
    if x: x["R"]+=0.04; x.update(d=d,src="duka"); rows.append(x)
T=pd.DataFrame(rows).sort_values("d").set_index("d")
# contexto con datos previos: cierre de sesion anterior, SMA50 de cierres de sesion, percentil de ATR% en 252 dias
L=pd.Series(LAST).sort_index(); PL=L.shift(1); T["prev_last"]=PL.reindex(T.index)
T["gap"]=(T["open"]-T["prev_last"])/T["atr"]
T["sma50"]=L.shift(1).rolling(50).mean().reindex(T.index)
T["trend"]=np.sign(T["prev_last"]-T["sma50"])
T["atrp"]=T["atr"]/T["open"]
T["atrp_pct"]=T["atrp"].rolling(252,min_periods=120).apply(lambda x:(x[:-1]<x[-1]).mean() if len(x)>1 else np.nan,raw=True)
T.to_pickle("orb_feat.pkl"); print(len(T),"ops",T.index.min().date(),T.index.max().date(),"| R medio",round(T.R.mean(),3))
