import engine as E, numpy as np, pandas as pd, itertools, sys, os, time, pickle
ENTRIES=[("don",20,0),("don",55,0),("ema",20,50),("ema",50,200)]
G=list(itertools.product(range(4),[1.5,2.0,2.5,3.0],[1.0,1.5,2.0,3.0],[0,1.0,2.0],[0,2.0,3.0,4.0],[True,False]))
part=int(sys.argv[1]); nparts=int(sys.argv[2])
SIG={(p,k):E.signals(E.DATA[p],*ENTRIES[k]) for p in E.PAIRS for k in range(4)}
out=[]; t0=time.time()
for gi,(k,sl,tp,be,tr,opp) in enumerate(G):
    if gi%nparts!=part: continue
    R=[]
    for p in E.PAIRS:
        for (a,b,dr,r) in E.sim(E.DATA[p],SIG[(p,k)],sl,tp,be,tr,opp): R.append((a,r))
    R=pd.DataFrame(R,columns=["d","r"])
    def st(x):
        if len(x)==0: return (0,np.nan,np.nan)
        g=x[x>0].sum(); l=-x[x<0].sum(); return (len(x),x.mean(),g/l if l>0 else np.nan)
    i=st(R.r[R.d<"2020"]); o=st(R.r[R.d>="2020"])
    out.append((gi,ENTRIES[k][0]+str(ENTRIES[k][1])+("/"+str(ENTRIES[k][2]) if ENTRIES[k][2] else ""),sl,tp,be,tr,opp)+i+o)
pickle.dump(out,open(f"grid_part{part}.pkl","wb")); print("parte",part,len(out),"combos",round(time.time()-t0),"s")
