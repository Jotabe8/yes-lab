from mc import *
import mc
from geng import series
for key in [(1,3,1,0),(1,0,0,2),(2,3,1,0),(2,0,0,2),(1.5,3,1,0),(1.5,0,0,2)]:
    s=series(*key); mc.S[key]=s; k=key[0]; mc.S[key[:3]+(-9,)]=s-(s-0.05/k).mean()
rows=[]
for nm,rk,fk,RC,RF in [("k1 al 4/3 %",(1,3,1,0),(1,0,0,2),4,3),("k2 4/3 sin edge",(2,3,1,-9),(2,0,0,-9),4,3),("k1.5 3/2.25 sin edge",(1.5,3,1,-9),(1.5,0,0,-9),3,2.25),("k1 4/3 sin edge",(1,3,1,-9),(1,0,0,-9),4,3)]:
    rows.append(dict(config=nm,**year(rk,fk,RC,RF)))
print(pd.DataFrame(rows)[["config","medio","p10","ppos","cuotas"]].round(0).to_string(index=False))
