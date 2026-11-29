import pandas as pd, numpy as np, itertools, pickle, sys
sys.path.insert(0,"."); from eventos import EVENTS
a=pd.read_csv("../data/US100_M1_DUKA_2018_2022.csv",parse_dates=["time"]); a["spread"]=a.spread*0.01
b=pd.read_csv("../data/US100_cash_M1_FTMO.csv",parse_dates=["time"]); b["spread"]=b.spread*0.01
cut=pd.Timestamp("2021-10-01"); m=pd.concat([a[a.time<cut],b[b.time>=cut]])
m["d"]=m.time.dt.normalize(); m["mm"]=m.time.dt.hour*60+m.time.dt.minute
g=m.groupby("d").agg(h=("high","max"),l=("low","min"),c=("close","last"),n=("open","size")); g=g[g.n>300]
pc=g.c.shift(); tr=np.maximum(g.h-g.l,np.maximum((g.h-pc).abs(),(g.l-pc).abs())); g["atr"]=tr.rolling(14).mean().shift(1)
S=15*60+30
days={}
for d,sub in m[(m.mm>=S)&(m.mm<22*60+30)].groupby("d"):
    if d not in g.index or not np.isfinite(g.at[d,"atr"]) or d.weekday()>4: continue
    if sub.mm.iloc[0]>S+1: continue
    days[d]=dict(m=sub.mm.values,o=sub.open.values,h=sub.high.values,l=sub.low.values,c=sub.close.values,sp=sub.spread.values,atr=g.at[d,"atr"])
pickle.dump(days,open("days_1530.pkl","wb"))
def sim(D,N=10,stp=15,trail=True,ex="pre"):
    mm=D["m"]; rng=(mm>=S)&(mm<S+N)
    if rng.sum()<N-1: return None
    o,h,l,c,sp=D["o"],D["h"],D["l"],D["c"],D["sp"]; ri=np.where(rng)[0]
    r=h[ri].max()-l[ri].min()
    if r<=0: return None
    body=c[ri[-1]]-o[ri[0]]
    if abs(body)<0.1*r: return None
    dr=1 if body>0 else -1
    end=16*60+25 if ex=="pre" else 22*60+30
    w=np.where((mm>=S+N)&(mm<end))[0]
    if len(w)<2 or mm[w[0]]>S+N+2: return None
    k=w[0]; R=D["atr"]*stp/100; o2=o[w]; h2=h[w]; l2=l[w]; c2=c[w]; sp2=sp[w]
    if dr==1: ent=o2[0]+sp2[0]; fav=h2-ent; adv=l2; oo=o2
    else: ent=o2[0]; fav=ent-(l2+sp2); adv=h2+sp2; oo=o2+sp2
    cm=np.concatenate([[0],np.maximum.accumulate(fav)[:-1]])
    so=np.where(trail&(cm>=3*R),cm-R,-R); stop=ent+dr*so
    hit=(adv<=stop) if dr==1 else (adv>=stop)
    if hit.any():
        j=np.argmax(hit); px=stop[j] if j==0 else (min(oo[j],stop[j]) if dr==1 else max(oo[j],stop[j]))
    else: px=c2[-1] if dr==1 else c2[-1]+sp2[-1]
    return dr*(px-ent)/R
rows=[]; store={}
for N,stp,trl,ex in itertools.product([5,10,15],[10,15,20],[True,False],["pre","eod"]):
    res=[(d,sim(D,N,stp,trl,ex)) for d,D in days.items()]
    T=pd.DataFrame([(d,x,d in EVENTS) for d,x in res if x is not None],columns=["d","R","ev"]); T["R"]-=0.05
    store[(N,stp,trl,ex)]=T
    E=T[T.ev]; C=T[~T.ev]
    i=E[E.d<"2023"].R; o=E[E.d>="2023"].R
    t=lambda x: x.mean()/x.std()*np.sqrt(len(x)) if len(x)>2 else np.nan
    rows.append((N,stp,trl,ex,len(i),i.mean(),t(i),len(o),o.mean(),t(o),C.R.mean(),len(C)))
D=pd.DataFrame(rows,columns=["N","stop%","trail","salida","n_is","R_is","t_is","n_oos","R_oos","t_oos","R_control","n_control"])
pickle.dump((D,store),open("news_res.pkl","wb"))
pd.set_option("display.width",220)
print("Dias con dato en la muestra:",sum(1 for d in days if d in EVENTS),"| dias control:",sum(1 for d in days if d not in EVENTS))
print(f"Combinaciones: {len(D)} | 2018-22 R>0: {(D.R_is>0).sum()} (mediana {D.R_is.median():+.3f}) | 2023-26 R>0: {(D.R_oos>0).sum()} (mediana {D.R_oos.median():+.3f}) | control (sin dato) mediana {D.R_control.median():+.3f}")
print(D.sort_values("R_is",ascending=False).round(3).to_string(index=False))
