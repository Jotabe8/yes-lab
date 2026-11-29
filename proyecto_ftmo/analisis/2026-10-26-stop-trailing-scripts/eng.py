import pickle,numpy as np,pandas as pd
A=pickle.load(open("fv_days.pkl","rb"))
V=pd.read_csv("orb_news_vol90.csv",parse_dates=["d"]).set_index("d"); V=V[np.isfinite(V.R)]
DAYS=[d for d in V.index if d in A]
def prep(D):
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
    k=ei[0]; R0=D["atr"]*0.15
    if dr==1: ent=o[k]+sp[k]; fav=h[k:]-ent; adv=l[k:]; oo=o[k:]
    else: ent=o[k]; fav=ent-(l[k:]+sp[k:]); adv=h[k:]+sp[k:]; oo=o[k:]+sp[k:]
    cm=np.concatenate([[0],np.maximum.accumulate(fav)[:-1]])
    advoff=dr*(adv-ent)      # desplazamiento adverso (negativo = en contra)
    oooff=dr*(oo-ent)
    close=(c[-1]-ent) if dr==1 else (ent-(c[-1]+sp[-1]))
    return dict(cm=cm,adv=advoff,oo=oooff,close=close,R0=R0,ent=ent,dr=dr)
P={d:prep(A[d]) for d in DAYS}; P={d:x for d,x in P.items() if x is not None}
DL=sorted(P)
def res(x,k=1.0,act=3.0,dist=1.0,be=0.0):
    """resultado en R nuevos (R = k*R0). act=0 sin trailing; be=0 sin BE."""
    R=k*x["R0"]; cm=x["cm"]
    off=np.full(len(cm),-R)
    if be>0: off=np.where(cm>=be*R,0.0,off)
    if act>0: off=np.where(cm>=act*R,np.maximum(off,cm-dist*R),off)
    hit=x["adv"]<=off
    if hit.any():
        j=np.argmax(hit); px=off[j] if j==0 else min(x["oo"][j],off[j])
    else: px=x["close"]
    return px/R
def series(k=1.0,act=3.0,dist=1.0,be=0.0):
    return pd.Series([res(P[d],k,act,dist,be) for d in DL],index=pd.DatetimeIndex(DL))
R0=pd.Series([P[d]["R0"] for d in DL],index=pd.DatetimeIndex(DL))
PX=pd.Series([P[d]["ent"] for d in DL],index=pd.DatetimeIndex(DL))
