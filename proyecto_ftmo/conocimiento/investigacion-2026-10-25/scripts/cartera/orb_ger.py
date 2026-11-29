import numpy as np, pandas as pd, pickle, os, itertools, sys
sys.path.insert(0,"../walkforward")
days=pickle.load(open(os.path.expandvars("$HOME/work/ger/days_ger.pkl"),"rb")); DL=sorted(days)
def sim_day(D,s=540,orm=10,body=10,atrpct=15,act=3.0,dist=1.0):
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
    so=np.where(cm>=act*R,cm-dist*R,-R) if act>0 else np.full(len(fav),-R)
    stop=ent+dr*so; hit=(adv<=stop) if dr==1 else (adv>=stop); oo=o[k:] if dr==1 else o[k:]+sp[k:]
    if hit.any():
        j=np.argmax(hit); px=stop[j] if j==0 else (min(oo[j],stop[j]) if dr==1 else max(oo[j],stop[j]))
    else: px=c[-1] if dr==1 else c[-1]+sp[-1]
    return dr*(px-ent)/R
def run(**p): return [(d,x) for d in DL for x in [sim_day(days[d],**p)] if x is not None]
def st(rs):
    rs=np.array(rs); g=rs[rs>0].sum(); l=-rs[rs<0].sum(); eq=np.cumsum(rs)
    return dict(n=len(rs),wr=round((rs>0).mean()*100,1),pf=round(g/l,2),avgR=round(rs.mean(),3),sumR=round(rs.sum(),1),dd=round((np.maximum.accumulate(eq)-eq).max(),1))
base=run()
pickle.dump(base,open("orb_ger_base.pkl","wb"))
b=pd.DataFrame(base,columns=["d","R"])
print("GER40 config US100 (OR10, cuerpo10, stop15%ATR, trail3R/1R):",st(b.R))
for y,g in b.groupby(b.d.dt.year): print("  ",y,st(g.R))
res=[]
for orm,body,atrp,act in itertools.product([5,10,15,30],[0,10,30],[10,15,20],[0,3]):
    r=[x for _,x in run(orm=orm,body=body,atrpct=atrp,act=act)]; s=st(r); res.append((orm,body,atrp,act,s["avgR"],s["pf"],s["n"]))
R=pd.DataFrame(res,columns=["orm","body","atr","act","avgR","pf","n"])
print("rejilla 72 combos: avgR>0 en",(R.avgR>0).sum(),"| mediana avgR",round(R.avgR.median(),3),"| mediana PF",round(R.pf.median(),2))
print(R.sort_values("avgR").tail(5).to_string()); print(R.groupby("orm").avgR.median())
