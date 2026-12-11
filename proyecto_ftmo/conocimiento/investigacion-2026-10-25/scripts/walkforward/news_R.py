# R del ORB por dia con: salida normal, salida forzada a las 16:57 servidor (cierre antes de noticias 10:00 NY) y si la salida cae en 16:58-17:02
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
    stop=ent+dr*np.where(cm>=3*R,cm-R,-R)
    hit=(adv<=stop) if dr==1 else (adv>=stop)
    mm=m[k:]
    if hit.any():
        j=np.argmax(hit); px=stop[j] if j==0 else (min(oo[j],stop[j]) if dr==1 else max(oo[j],stop[j])); em=mm[j]
    else: j=len(mm)-1; px=c[-1] if dr==1 else c[-1]+sp[-1]; em=22*60+30
    Rn=dr*(px-ent)/R
    # forzada 16:57
    jf=np.searchsorted(mm,16*60+57)
    if em<16*60+57 or jf>=len(mm): Rf=Rn
    else: Rf=dr*(oo[jf]-ent)/R
    return Rn,Rf,int(16*60+58<=em<=17*60+2)
out=[]
F=pickle.load(open("days.pkl","rb"))
for d,D in F.items():
    x=day(D)
    if x: out.append((d,"ftmo")+x)
# Dukascopy hasta 2021-09
df=pd.read_csv("../data/US100_M1_DUKA_2018_2022.csv",parse_dates=["time"]); df=df[df.time<min(F)]
df["d"]=df.time.dt.normalize(); df["m"]=df.time.dt.hour*60+df.time.dt.minute
g=df.groupby("d").agg(o=("open","first"),h=("high","max"),l=("low","min"),c=("close","last"),n=("open","size")); g=g[g.n>300]
pc=g.c.shift(1); tr=np.maximum(g.h-g.l,np.maximum((g.h-pc).abs(),(g.l-pc).abs())); g["atr"]=tr.rolling(14).mean().shift(1)
for d,sub in df[(df.m>=16*60+30)&(df.m<22*60+30)].groupby("d"):
    if d not in g.index or np.isnan(g.at[d,"atr"]) or sub.m.iloc[0]>16*60+32: continue
    D=dict(m=sub.m.values,o=sub.open.values,h=sub.high.values,l=sub.low.values,c=sub.close.values,sp=sub.spread.values*0.01,atr=g.at[d,"atr"])
    x=day(D)
    if x: out.append((d,"duka",x[0]+0.04,x[1]+0.04,x[2]))
T=pd.DataFrame(out,columns=["d","src","R","Rf","inwin"]).sort_values("d"); T.to_csv("orb_news_2018_2026.csv",index=False)
print(len(T),"ops |",T.d.min().date(),"->",T.d.max().date(),"| R medio",round(T.R.mean(),3),"| R con cierre 16:57 en todos los dias",round(T.Rf.mean(),3),"| salidas en ventana",round(T.inwin.mean()*100,2),"%")
