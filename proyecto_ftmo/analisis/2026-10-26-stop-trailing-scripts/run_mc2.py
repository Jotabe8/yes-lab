from mc import *
pd.set_option("display.width",250)
import itertools
rows=[]
C=[("ACTUAL",(1,3,1,0),(1,0,0,2))]
for a,d in [(4,1),(5,1),(5,1.5),(6,2)]: C.append((f"k1 reto trail {a}/{d}",(1,a,d,0),(1,0,0,2)))
C.append(("k1 reto sin trail",(1,0,0,0),(1,0,0,2)))
for a,d in [(4,1),(5,1.5),(6,2)]: C.append((f"k1 fond trail {a}/{d}",(1,3,1,0),(1,a,d,0)))
C.append(("k1 fond trail 6/2 + BE2",(1,3,1,0),(1,6,2,2)))
C.append(("k1 fond sin gestion",(1,3,1,0),(1,0,0,0)))
C.append(("k1.25 reto 3/1 + fond BE2 riesgo 2.5/1.9",(1.25,3,1,0),(1.25,0,0,2),2.5,1.875))
for nm,rk,fk,*rr in C:
    RC,RF=(rr if rr else (2.0,1.5))
    for per,sub in [("2018-26",None),("2018-22",("2018","2023")),("2023-26",("2023","2027"))]:
        rows.append(dict(config=nm,periodo=per,**year(rk,fk,RC,RF,sub=sub)))
D=pd.DataFrame(rows); D.to_csv("mc2.csv",index=False); print(D[["config","periodo","medio","p10","mediana","ppos","cuotas","peor_caja10"]].round(0).to_string(index=False))
