import pickle, numpy as np, pandas as pd
from sim import stats
combos,DL,M=pickle.load(open("grid.pkl","rb"))
dl=pd.to_datetime(DL)
def score(r):
    r=r[~np.isnan(r)]
    if len(r)<150: return -1e9
    eq=np.cumsum(r); dd=(np.maximum.accumulate(eq)-eq).max()
    return r.sum()/max(dd,1)        # recovery factor en R
default=[i for i,c in enumerate(combos) if c==dict(orm=10,body=10,atrpct=15,act=3,dist=1.0)][0]
starts=pd.date_range("2023-10-01","2026-04-01",freq="6MS")
oos_wf=[];oos_def=[];rows=[]
for s in starts:
    e=s+pd.DateOffset(months=6); isS=s-pd.DateOffset(months=24)
    ism=(dl>=isS)&(dl<s); oom=(dl>=s)&(dl<e)
    sc=np.array([score(M[i,ism]) for i in range(len(combos))])
    best=int(np.argmax(sc))
    ro=M[best,oom]; ro=ro[~np.isnan(ro)]; rd=M[default,oom]; rd=rd[~np.isnan(rd)]
    ri=M[best,ism]; ri=ri[~np.isnan(ri)]
    oos_wf+=list(ro); oos_def+=list(rd)
    rows.append(dict(OOS=s.strftime("%Y-%m"),params=combos[best],IS_avgR=round(ri.mean(),3),OOS_avgR=round(ro.mean(),3),OOS_sumR=round(ro.sum(),1),DEF_sumR=round(rd.sum(),1)))
for r in rows: print(r)
print("WF OOS total:",stats(oos_wf))
print("Default OOS same periods:",stats(oos_def))
# robustez: distribucion de avgR de todas las combos en todo el periodo
allavg=np.nanmean(M,axis=1); n=np.sum(~np.isnan(M),axis=1)
print("combos con avgR>0:",(allavg>0).sum(),"/",len(combos)," mediana avgR:",round(np.median(allavg),3))
order=np.argsort(-allavg)[:8]
for i in order: print(combos[i],round(allavg[i],3),n[i])
print("default full:",round(allavg[default],3))
# meseta alrededor del default
for i,c in enumerate(combos):
    if c["orm"]==10 and c["body"]==10 and c["act"] in (0,3) and c["dist"]==1.0: print("vecino",c,round(allavg[i],3))
pickle.dump((oos_wf,oos_def),open("oos.pkl","wb"))
