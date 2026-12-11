import engine,numpy as np,pandas as pd,itertools,sys,pickle
def sim_day(D,orm=10,body=10,atrpct=15,act=3.0,dist=1.0):
    m=D["m"]; rng=(m>=0)&(m<orm)
    if rng.sum()<max(1,orm-2): return None
    o,h,l,c,sp=D["o"],D["h"],D["l"],D["c"],D["sp"]; ri=np.where(rng)[0]
    hi=h[ri].max(); lo=l[ri].min(); r=hi-lo
    if r<=0: return None
    b=c[ri[-1]]-o[ri[0]]
    if abs(b)<r*body/100: return None
    dr=1 if b>0 else -1
    ei=np.where((m>=orm)&(m<=orm+5))[0]
    if len(ei)==0: return None
    k=ei[0]; R=D["atr"]*atrpct/100
    if dr==1: ent=o[k]+sp[k]; fav=h[k:]-ent; adv=l[k:]
    else: ent=o[k]; fav=ent-(l[k:]+sp[k:]); adv=h[k:]+sp[k:]
    cm=np.concatenate([[0],np.maximum.accumulate(fav)[:-1]])
    so=np.where(cm>=act*R,cm-dist*R,-R) if act>0 else np.full(len(fav),-R)
    stop=ent+dr*so; hit=(adv<=stop) if dr==1 else (adv>=stop); oo=o[k:] if dr==1 else o[k:]+sp[k:]
    if hit.any():
        j=np.argmax(hit); px=stop[j] if j==0 else (min(oo[j],stop[j]) if dr==1 else max(oo[j],stop[j]))
    else: px=c[-1] if dr==1 else c[-1]+sp[-1]
    return dr*(px-ent)/R
def st(r):
    r=np.asarray(r); g=r[r>0].sum(); l=-r[r<0].sum(); eq=np.cumsum(r)
    return f"n={len(r)} PF={g/l:.2f} R/op={r.mean():+.3f} DD={(np.maximum.accumulate(eq)-eq).max():.1f}"
for inst in sys.argv[1:]:
    days=engine.build_days(inst); DL=sorted(days)
    base=[(d,x) for d in DL for x in [sim_day(days[d])] if x is not None]
    b=pd.DataFrame(base,columns=["d","R"]); b.to_csv(f"orb_{inst}_base.csv",index=False)
    yrs=" ".join(f"{y}:{g.R.mean():+.2f}" for y,g in b.groupby(b.d.dt.year))
    i=b[b.d<"2024"].R; o=b[b.d>="2024"].R
    res=[]
    for orm,body,atrp,act in itertools.product([5,10,15,30],[0,10,30],[10,15,20],[0,3]):
        r=[x for d in DL for x in [sim_day(days[d],orm=orm,body=body,atrpct=atrp,act=act)] if x is not None]; res.append(np.mean(r))
    res=np.array(res)
    print(f"{inst}: base {st(b.R)} | IS {i.mean():+.3f} OOS {o.mean():+.3f} | rejilla R>0 {(res>0).sum()}/72 mediana {np.median(res):+.3f}\n   años {yrs}",flush=True)
