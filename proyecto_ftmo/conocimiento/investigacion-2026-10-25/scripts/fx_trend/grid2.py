import engine as E, numpy as np, pandas as pd, itertools, sys, pickle
ENTRIES=[("don",20,0),("don",55,0),("ema",20,50),("ema",50,200)]
G=list(itertools.product(range(4),[2.0,2.5],[1.5],[0,2.0],[0,2.0,3.0],[0,1.0,1.2],["none","ema20","don10"]))
part,nparts=int(sys.argv[1]),int(sys.argv[2])
SIG={(p,k):E.signals(E.DATA[p],*ENTRIES[k]) for p in E.PAIRS for k in range(4)}
out=[]
for gi,(k,sl,tp,be,tr,vk,ex) in enumerate(G):
    if gi%nparts!=part: continue
    R=[(a,r) for p in E.PAIRS for (a,b,dr,r) in E.sim(E.DATA[p],SIG[(p,k)],sl,tp,be,tr,True,vk,ex)]
    R=pd.DataFrame(R,columns=["d","r"])
    def st(x):
        g=x[x>0].sum(); l=-x[x<0].sum(); return (len(x),x.mean() if len(x) else np.nan,g/l if l>0 else np.nan)
    e=ENTRIES[k]; out.append((e[0]+str(e[1])+(f"/{e[2]}" if e[2] else ""),sl,tp,be,tr,vk,ex)+st(R.r[R.d<"2020"])+st(R.r[R.d>="2020"]))
pickle.dump(out,open(f"grid2_part{part}.pkl","wb")); print("parte",part,len(out))
