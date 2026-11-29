import numpy as np, pickle
days=pickle.load(open("days.pkl","rb"))
DL=sorted(days)
def sim_day(D,orm=10,body=10,atrpct=15,act=3.0,dist=1.0):
    m=D["m"]; s=16*60+30
    rng=(m>=s)&(m<s+orm)
    if rng.sum()<max(1,orm-2): return None
    o,h,l,c,sp=D["o"],D["h"],D["l"],D["c"],D["sp"]
    ri=np.where(rng)[0]
    hi=h[ri].max(); lo=l[ri].min(); r=hi-lo
    if r<=0: return None
    b=c[ri[-1]]-o[ri[0]]
    if abs(b)<r*body/100: return None
    dr=1 if b>0 else -1
    ei=np.where((m>=s+orm)&(m<=s+orm+5))[0]
    if len(ei)==0: return None
    k=ei[0]
    R=D["atr"]*atrpct/100
    if dr==1:
        ent=o[k]+sp[k]
        fav=h[k:]-ent; adv_px=l[k:]
    else:
        ent=o[k]
        fav=ent-(l[k:]+sp[k:]); adv_px=h[k:]+sp[k:]
    cm=np.concatenate([[0],np.maximum.accumulate(fav)[:-1]])
    if act>0:
        trail=cm>=act*R
        stopoff=np.where(trail,cm-dist*R,-R)   # offset favorable del stop
    else:
        stopoff=np.full(len(fav),-R)
    stop=ent+dr*stopoff
    hit=(adv_px<=stop) if dr==1 else (adv_px>=stop)
    oo=o[k:] if dr==1 else o[k:]+sp[k:]
    if hit.any():
        j=np.argmax(hit)
        px=stop[j] if j==0 else (min(oo[j],stop[j]) if dr==1 else max(oo[j],stop[j]))
    else:
        px=c[-1] if dr==1 else c[-1]+sp[-1]
    return dr*(px-ent)/R
def run(params,dl=DL):
    out=[]
    for d in dl:
        x=sim_day(days[d],**params)
        if x is not None: out.append((d,x))
    return out
def stats(rs):
    rs=np.array(rs)
    if len(rs)==0: return dict(n=0)
    g=rs[rs>0].sum(); ls=-rs[rs<0].sum()
    eq=np.cumsum(rs); dd=(np.maximum.accumulate(eq)-eq).max()
    return dict(n=len(rs),wr=round((rs>0).mean()*100,1),pf=round(g/ls,2) if ls>0 else 99,sumR=round(rs.sum(),1),avgR=round(rs.mean(),3),maxDD_R=round(dd,1))
