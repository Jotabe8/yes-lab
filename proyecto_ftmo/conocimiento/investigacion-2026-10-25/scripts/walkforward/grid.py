from sim import *
import itertools, numpy as np, pickle, time
t=time.time()
combos=[]
for orm,body,atr,act in itertools.product([5,10,15,30],[10,30,50],[10,15,20,30],[0,2,3,4]):
    for dist in ([1.0] if act==0 else [1.0,1.5]):
        combos.append(dict(orm=orm,body=body,atrpct=atr,act=act,dist=dist))
M=np.full((len(combos),len(DL)),np.nan)
for i,p in enumerate(combos):
    for j,d in enumerate(DL):
        x=sim_day(days[d],**p)
        if x is not None: M[i,j]=x
pickle.dump((combos,DL,M),open("grid.pkl","wb"))
print(len(combos),round(time.time()-t),"s")
