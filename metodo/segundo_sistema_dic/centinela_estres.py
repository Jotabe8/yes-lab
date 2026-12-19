"""Parte 1 del preregistro: estrés de Centinela (C1-C5). Sin cambiar ninguna regla."""
import sys, numpy as np, pandas as pd
S=sys.argv[1] if len(sys.argv)>1 else "/mnt/user-data/uploads/Prop Firm Challenges/sentry"
LIVE="/mnt/project-files/operaciones-live/ops_live.csv"
def tsem(r,f):
    r=np.asarray(r,float); m=r.mean(); g=pd.DatetimeIndex(f).to_period("W").astype(str)
    return m/(np.sqrt((pd.Series(r-m).groupby(g).sum()**2).sum())/len(r))
def dd(x): e=np.cumsum(x); return float((np.maximum.accumulate(np.r_[0,e])[1:]-e).max())
o=pd.read_csv(f"{S}/01-ruido-limpio/ops_US100_trail.csv",parse_dates=["fecha"])
ea=pd.read_csv(f"{S}/01-ruido-limpio/Centinela_v002_con.csv",sep=";")
ea["fecha"]=pd.to_datetime(ea.apertura,format="%Y.%m.%d %H:%M:%S").dt.normalize()
tk=pd.read_csv(f"{S}/01-ruido-limpio/EA_v002_ticks.csv",sep=";")
v24=pd.read_csv(f"{S}/10-comparacion-v024/v024_ops.csv",sep=";"); v24["fecha"]=pd.to_datetime(v24.Fecha,format="%Y.%m.%d")
ref=pd.read_csv(f"{S}/orb_ref.csv",parse_dates=["fecha"])
live=pd.read_csv(LIVE,sep=";")

print("== C1 deslizamiento real ==")
st=live[(live.R<-0.85)&(live.R>-1.3)&live.ea.str.contains("ORB_US100")]
print(f"ORB US100 real, operaciones cerradas en stop: n {len(st)}, exceso medio {(st.R+1).mean():+.4f} R, peor {(st.R+1).min():+.3f} R, mejor {(st.R+1).max():+.3f} R")
s=tk[tk.por_stop==1]
print(f"Centinela EA con ticks reales FTMO (oct-nov 2026): {len(tk)} ops, deslizamiento en stops medio {s.desliz_stop_pct.mean()*100:.2f} pb del precio (máx {s.desliz_stop_pct.max()*100:.2f}), en entradas {tk.desliz_entrada_pct.mean()*100:.2f} pb")
print(f"stop mediano de Centinela: {o['stop'].median():.3f} % del precio -> 0,5 pb por lado = {2*0.005/o['stop'].median():.3f} R por operación")

print("\n== C2/C3 Centinela con deslizamiento extra ==")
def linea(x,txt):
    n=x.r-x.c-x.sl; y=(x.fecha.max()-x.fecha.min()).days/365.25; a=n.groupby(x.fecha.dt.year).sum()
    print(f"  {txt:30s} n {len(x):5d} neto {n.mean():+.3f} t {tsem(n,x.fecha):+.2f} R/año {n.sum()/y:+6.1f} racha {dd(n.to_numpy()):5.1f} años+ {(a>0).sum()}/{len(a)}")
    return n
for pb in (0,0.25,0.5,1.0):
    o["sl"]=2*pb*0.01/o["stop"]
    print(f"deslizamiento {pb} pb por lado")
    linea(o,"2012-26"); linea(o[o.fecha<"2020-01-01"],"2012-19 (no visto por el autor)"); linea(o[o.fecha>="2020-01-01"],"2020-26"); linea(o[o.fecha>="2023-01-01"],"2023-26")
o["sl"]=2*0.5*0.01/o["stop"]; n=o.r-o.c-o.sl
print("R por año con 0,5 pb:",n.groupby(o.fecha.dt.year).sum().round(1).to_dict())

print("\n== C4 días malos del ORB ==")
cen=(o.r-o.c-o.sl).groupby(o.fecha).sum()
cea=ea.r_bruto.groupby(ea.fecha).sum()-2*0.005/ (0.29)  # EA con 0,5 pb por lado aprox (stop mediano 0,29 %)
d24=v24.R.groupby(v24.fecha).sum(); d18=ref.neto_ftmo.groupby(ref.fecha.dt.normalize()).sum()
def cond(orb,c,txt):
    dias=pd.bdate_range(max(orb.index.min(),c.index.min()),min(orb.index.max(),c.index.max()))
    a=orb.reindex(dias,fill_value=0.); b=c.reindex(dias,fill_value=0.)
    pierde=a<0; gana=a>0
    m=pd.DataFrame(dict(o=a,c=b)).groupby(dias.to_period("M")).sum(); malos=m.o<=m.o.quantile(.1)
    peores=a.nsmallest(int(len(a[a!=0])*0.1)).index
    print(f"  {txt}: corr diaria {a.corr(b):+.2f} | Centinela en días que el ORB pierde ({pierde.sum()}): media {b[pierde].mean():+.3f} R, suma {b[pierde].sum():+.1f} | días que gana: {b[gana].mean():+.3f} | días sin ORB: {b[a==0].mean():+.3f}")
    print(f"     10 % peores meses del ORB ({malos.sum()}): ORB {m.o[malos].sum():+.1f} R, Centinela {m.c[malos].sum():+.1f} R (media/mes {m.c[malos].mean():+.2f} frente a {m.c.mean():+.2f} todos)")
    print(f"     ambos pierden el mismo día: {((a<0)&(b<0)).sum()} de {(a<0).sum()} días perdedores del ORB; corr mensual {m.o.corr(m.c):+.2f}")
cond(d24,cen,"ORB v024 (tester 2022-26) vs Centinela Python")
cond(d24,cea,"ORB v024 (tester 2022-26) vs Centinela EA tester")
cond(d18,cen,"ORB v018 réplica (2012-26) vs Centinela Python")

print("\n== C5 cuentas que suspenden a la vez (fase 1: +10 % antes de -10 %; 2022-26, bloques de 10 días) ==")
dias=pd.bdate_range("2022-01-12","2026-11-05")
A=d24.reindex(dias,fill_value=0.).to_numpy(); C=cen.reindex(dias,fill_value=0.).to_numpy()
rng=np.random.default_rng(7)
def fase(x,rp,obj=10,lim=-10):
    s=np.cumsum(x)*rp; a=np.flatnonzero(s>=obj); b=np.flatnonzero(s<=lim); ia=a[0] if len(a) else 10**9; ib=b[0] if len(b) else 10**9
    return 1 if ia<ib else (-1 if ib<10**9 else 0)
def corrida(N=6000,L=504):
    res=[]
    for _ in range(N):
        k=rng.integers(0,len(dias)-10,L//10+1); idx=np.concatenate([np.arange(i,i+10) for i in k])[:L]
        a=A[idx]; c=C[idx]; k2=rng.integers(0,len(dias)-10,L//10+1); idx2=np.concatenate([np.arange(i,i+10) for i in k2])[:L]
        res.append((fase(a,2.0),fase(c,0.5),fase(c,1.0),fase(a,2.0)))   # la última: B con el mismo ORB = misma serie
    return np.array(res)
r=corrida()
pa=(r[:,0]==-1).mean()
for j,txt in ((3,"C = ORB 2 % (misma estrategia que A)"),(1,"C = Centinela 0,5 %"),(2,"C = Centinela 1 %")):
    print(f"  {txt:38s}: A suspende {pa:.0%}, C suspende {(r[:,j]==-1).mean():.0%}, las dos a la vez {((r[:,0]==-1)&(r[:,j]==-1)).mean():.0%}, C aprueba {(r[:,j]==1).mean():.0%}, al menos una aprueba {((r[:,0]==1)|(r[:,j]==1)).mean():.0%}")
