from geng import *
import itertools
X=0.02*PX/R0          # exposicion necesaria con stop base al 2 %
def streaks(r):
    w=(r>0).astype(int).values; best=[];cur=0;lw=0;cl=0
    for v in w:
        if v: cur+=1; cl=0
        else:
            if cur: best.append(cur)
            cur=0; cl+=1; lw=max(lw,cl)
    if cur: best.append(cur)
    return (np.mean(best) if best else 0), (max(best) if best else 0), lw
def met(r):
    eq=r.cumsum(); dd=(eq.cummax()-eq).max()
    aw,mw,ml=streaks(r)
    return dict(n=len(r),wr=(r>0).mean()*100,avg=r.mean(),pf=r[r>0].sum()/-r[r<0].sum(),dd=dd,
                s1822=r[r.index<'2023'].mean(),s2326=r[r.index>='2023'].mean(),
                ypos=(r.groupby(r.index.year).sum()>0).sum(),racha_w_media=aw,racha_w_max=mw,racha_l_max=ml)
rows=[];S={}
for k in [1,1.25,1.5,2,2.5,3]:
    cap=np.minimum(1,13/(X/k))
    for act,dist in [(0,0)]+[(a,d) for a in [2,3,4,5,6] for d in [0.5,1,1.5,2] if d<a]:
        for be in [0,1,2]:
            if act and be>=act: continue
            s=series(k,act,dist,be); S[(k,act,dist,be)]=s
            for cost in ["pts","flat"]:
                c=0.05/k if cost=="pts" else 0.05
                r=(s-c)*cap
                rows.append(dict(k=k,act=act,dist=dist,be=be,cost=cost,**met(r)))
D=pd.DataFrame(rows); D.to_csv("grid.csv",index=False); pickle.dump(S,open("S.pkl","wb"))
