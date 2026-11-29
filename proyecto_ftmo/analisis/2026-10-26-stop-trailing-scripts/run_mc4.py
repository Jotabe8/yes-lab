from mc import *
import mc
from eng import series
for k in [1,1.1,1.25]:
    mc.S[(k,3,1,0)]=series(k,3,1,0); mc.S[(k,0,0,2)]=series(k,0,0,2)
rows=[]
for k,RC,RF in [(1,2.2,1.65),(1,2.5,1.875),(1,2.0,1.875),(1.25,2.0,1.875),(1.1,2.0,1.65),(1.25,2.5,1.5)]:
    for per,sub in [("2018-26",None),("2018-22",("2018","2023")),("2023-26",("2023","2027"))]:
        rows.append(dict(k=k,RC=RC,RF=RF,periodo=per,**year((k,3,1,0),(k,0,0,2),RC,RF,sub=sub)))
    rows.append(dict(k=k,RC=RC,RF=RF,periodo="coste fijo",**year((k,3,1,0),(k,0,0,2),RC,RF,flat=True)))
D=pd.DataFrame(rows); D.to_csv("mc4.csv",index=False); print(D[["k","RC","RF","periodo","medio","p10","mediana","ppos","cuotas","fondeadas_perdidas","peor_caja10"]].round(1).to_string(index=False))
