from mc import *
import mc
from geng import series
pd.set_option("display.width",250)
D=pd.read_csv("grid.csv"); d=D[D.cost=="pts"]
0 and print(d[(d.be==0)&(d.act.isin([0,3,5,6]))&(d.dist.isin([0,1,2]))][["k","act","dist","wr","avg","pf","dd","s1822","s2326","ypos","racha_w_media","racha_w_max","racha_l_max"]].round(3).to_string(index=False))
0 and print(d[d.act==0].pivot_table(index="be",columns="k",values="avg").round(3))
base=d[(d.k==1)&(d.act==3)&(d.dist==1)&(d.be==0)].iloc[0]
for k,g in d.groupby("k"): print(k,"R>0",(g.avg>0).mean().round(2),"mejor que actual en ambos periodos",((g.s1822>base.s1822)&(g.s2326>base.s2326)).mean().round(2))
rows=[]
C=[("ACTUAL k1 3/1 + BE2",(1,3,1,0),(1,0,0,2),2,1.5)]
for k in [1.25,1.5,2,3]: C.append((f"k{k} 3/1 + BE2",(k,3,1,0),(k,0,0,2),2,1.5))
for k in [1.5,2]: C.append((f"k{k} misma posicion",(k,3,1,0),(k,0,0,2),2*k,1.5*k))
for a,dd in [(3,2),(4,2),(5,2),(6,4),(8,3),(0,0)]: C.append((f"k1 reto trail {a}/{dd}",(1,a,dd,0),(1,0,0,2),2,1.5))
for a,dd in [(3,1),(5,2),(8,3),(0,0)]: C.append((f"k1 fond trail {a}/{dd}",(1,3,1,0),(1,a,dd,0),2,1.5))
for nm,rk,fk,RC,RF in C:
    for key in (rk,fk):
        if key not in mc.S: mc.S[key]=series(*key)
    for per,sub in [("18-26",None),("18-22",("2018","2023")),("23-26",("2023","2027"))]:
        rows.append(dict(config=nm,periodo=per,**year(rk,fk,RC,RF,sub=sub)))
# control sin edge para la actual
for key in [(1,3,1,0),(1,0,0,2)]:
    s=mc.S[key]; mc.S[key[:3]+(-9,)]=s-(s-0.05).mean()
rows.append(dict(config="CONTROL sin edge (actual)",periodo="18-26",**year((1,3,1,-9),(1,0,0,-9),2,1.5)))
R=pd.DataFrame(rows); R.to_csv("mc_ger.csv",index=False)
print(R[["config","periodo","medio","p10","mediana","ppos","cuotas","fondeadas_perdidas","peor_caja10"]].round(0).to_string(index=False))
