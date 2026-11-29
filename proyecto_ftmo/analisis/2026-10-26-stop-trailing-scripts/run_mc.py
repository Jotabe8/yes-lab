from mc import *
pd.set_option("display.width",250)
C=[]
def add(nm,rk,fk,RC=2.0,RF=1.5): C.append((nm,rk,fk,RC,RF))
add("ACTUAL k1 reto 3/1, fond BE2",(1,3,1,0),(1,0,0,2))
for k in [1.25,1.5,2,2.5,3]:
    add(f"k{k} reto 3/1, fond BE2",(k,3,1,0),(k,0,0,2))
    add(f"k{k} reto 5/1.5, fond BE2",(k,5,1.5,0),(k,0,0,2))
    add(f"k{k} reto sin trail, fond sin gestion",(k,0,0,0),(k,0,0,0))
# mismo tamaño de posición en puntos (riesgo escalado)
add("k1.5 riesgo 3/2.25",(1.5,3,1,0),(1.5,0,0,2),3.0,2.25)
add("k2 riesgo 3/2.25",(2,3,1,0),(2,0,0,2),3.0,2.25)
add("k2 riesgo 4/3",(2,3,1,0),(2,0,0,2),4.0,3.0)
add("k1 riesgo 1/0.75 (=k2 al 2%)",(1,3,1,0),(1,0,0,2),1.0,0.75)
rows=[]
for nm,rk,fk,RC,RF in C:
    for per,sub in [("2018-26",None),("2018-22",("2018","2023")),("2023-26",("2023","2027"))]:
        d=year(rk,fk,RC,RF,sub=sub); rows.append(dict(config=nm,periodo=per,**d))
    d=year(rk,fk,RC,RF,flat=True); rows.append(dict(config=nm,periodo="2018-26 coste fijo 0,05R",**d))
D=pd.DataFrame(rows); D.to_csv("mc.csv",index=False); print(D.round(1).to_string(index=False))
