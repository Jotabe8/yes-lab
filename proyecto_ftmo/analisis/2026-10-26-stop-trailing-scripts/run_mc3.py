from mc import *
import mc
from eng import series
pd.set_option("display.width",250)
for k in [1.1,1.25,1.4,1.5,1.75,2]:
    mc.S[(k,3,1,0)]=series(k,3,1,0); mc.S[(k,0,0,2)]=series(k,0,0,2)
mc.S[(1,3,1,0)]=series(1,3,1,0); mc.S[(1,0,0,2)]=series(1,0,0,2)
rows=[]
for k in [1,1.1,1.25,1.4,1.5,1.75,2]:
  for scale in ["igual_riesgo","igual_posicion"]:
    RC,RF=(2.0,1.5) if scale=="igual_riesgo" else (2.0*k,1.5*k)
    if k==1 and scale=="igual_posicion": continue
    for per,sub in [("2018-26",None),("2018-22",("2018","2023")),("2023-26",("2023","2027"))]:
        rows.append(dict(k=k,modo=scale,RC=RC,periodo=per,**year((k,3,1,0),(k,0,0,2),RC,RF,sub=sub)))
    rows.append(dict(k=k,modo=scale,RC=RC,periodo="2018-26 coste fijo",**year((k,3,1,0),(k,0,0,2),RC,RF,flat=True)))
    for seed in [11,23]:
        rows.append(dict(k=k,modo=scale,RC=RC,periodo=f"2018-26 semilla {seed}",**year((k,3,1,0),(k,0,0,2),RC,RF,seed=seed)))
D=pd.DataFrame(rows); D.to_csv("mc3.csv",index=False); print(D[["k","modo","RC","periodo","medio","p10","mediana","ppos","cuotas","fondeadas_perdidas","peor_caja10"]].round(1).to_string(index=False))
s=series(1.25,3,1,0); print("peor R k1.25",s.min(), "peor R k1", series(1,3,1,0).min())
