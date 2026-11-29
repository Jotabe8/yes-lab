import numpy as np, pickle, pandas as pd
days=pickle.load(open("days_ger.pkl","rb")); DL=sorted(days)
def sim_day(D,s=540,orm=10,body=10,atrpct=15,act=3.0,dist=1.0,be=0.0):
    m=D["m"]; rng=(m>=s)&(m<s+orm)
    if rng.sum()<max(1,orm-2): return None
    o,h,l,c,sp=D["o"],D["h"],D["l"],D["c"],D["sp"]; ri=np.where(rng)[0]
    hi=h[ri].max(); lo=l[ri].min(); r=hi-lo
    if r<=0: return None
    b=c[ri[-1]]-o[ri[0]]
    if abs(b)<r*body/100: return None
    dr=1 if b>0 else -1
    ei=np.where((m>=s+orm)&(m<=s+orm+5))[0]
    if len(ei)==0: return None
    k=ei[0]; R=D["atr"]*atrpct/100
    if dr==1: ent=o[k]+sp[k]; fav=h[k:]-ent; adv=l[k:]
    else: ent=o[k]; fav=ent-(l[k:]+sp[k:]); adv=h[k:]+sp[k:]
    cm=np.concatenate([[0],np.maximum.accumulate(fav)[:-1]])
    so=np.full(len(fav),-R)
    if be>0: so=np.where(cm>=be*R,0.0,so)
    if act>0: so=np.maximum(so,np.where(cm>=act*R,cm-dist*R,-R))
    stop=ent+dr*so; hit=(adv<=stop) if dr==1 else (adv>=stop); oo=o[k:] if dr==1 else o[k:]+sp[k:]
    if hit.any():
        j=np.argmax(hit); px=stop[j] if j==0 else (min(oo[j],stop[j]) if dr==1 else max(oo[j],stop[j]))
    else: px=c[-1] if dr==1 else c[-1]+sp[-1]
    return dr*(px-ent)/R
V={"challenge: trailing 3R/1R":dict(act=3,dist=1),"fondeada actual: BE 2R sin trailing":dict(act=0,be=2),
   "sin gestion":dict(act=0),"BE 1R":dict(act=0,be=1),"BE 3R":dict(act=0,be=3),"trailing 2R/1R":dict(act=2,dist=1),
   "trailing 3R/1R + BE 2R":dict(act=3,dist=1,be=2),"trailing 4R/1,5R":dict(act=4,dist=1.5)}
out={}
for name,p in V.items():
    rs=[(d,x) for d in DL for x in [sim_day(days[d],**p)] if x is not None]
    r=np.array([x for _,x in rs])-0.05; eq=np.cumsum(r)
    g=r[r>0].sum(); l=-r[r<0].sum()
    yrs=pd.Series(r,index=pd.to_datetime([d for d,_ in rs])).groupby(lambda t:t.year).mean().round(3).to_dict()
    print(f"{name:<36} n {len(r)} R/op neto {r.mean():+.3f} PF {g/l:.2f} DD {(np.maximum.accumulate(eq)-eq).max():.1f}R  {yrs}")
    out[name]=rs
pickle.dump(out,open("variantes.pkl","wb"))
