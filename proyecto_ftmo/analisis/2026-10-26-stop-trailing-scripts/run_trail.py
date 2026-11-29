from mc import *
import mc
from eng import series
pd.set_option("display.width",250)
C=[(3,1),(3,1.5),(3,2),(3,2.5),(4,2),(4,3),(5,2),(5,3),(6,3),(6,4),(8,3),(0,0)]
rows=[]
mc.S[(1,0,0,2)]=series(1,0,0,2)
for a,d in C:
    s=series(1,a,d,0); mc.S[(1,a,d,0)]=s
    r=s-0.05; eq=r.cumsum()
    base=dict(act=a,dist=d,wr=(r>0).mean()*100,Rop=r.mean(),R1822=r[r.index<'2023'].mean(),R2326=r[r.index>='2023'].mean(),dd=(eq.cummax()-eq).max())
    for per,sub in [("18-26",None),("18-22",("2018","2023")),("23-26",("2023","2027"))]:
        y=year((1,a,d,0),(1,0,0,2),sub=sub); base["reto_"+per]=y["medio"]
    y=year((1,0,0,2),(1,a,d,0)); base["fond_trail_18-26"]=y["medio"]
    rows.append(base)
D=pd.DataFrame(rows); D.to_csv("trail_amplio.csv",index=False); print(D.round(3).to_string(index=False))
