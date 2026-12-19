"""Parte 2 del preregistro: reversión IBS con condiciones FTMO (H1-H6) y D1 (en qué días pierde el ORB)."""
import sys, numpy as np, pandas as pd
S=sys.argv[1] if len(sys.argv)>1 else "/mnt/user-data/uploads/Prop Firm Challenges/sentry"
SPR=dict(US100=0.6,US500=0.8,US30=0.6)   # horquilla FTMO en pb del precio (1 por operación)
SWAP=3.0                                   # pb por noche natural (cubre el triple del miércoles)
def tsem(r,f):
    r=np.asarray(r,float); m=r.mean(); g=pd.DatetimeIndex(f).to_period("W").astype(str)
    return m/(np.sqrt((pd.Series(r-m).groupby(g).sum()**2).sum())/len(r))
def dd(x): e=np.cumsum(x); return float((np.maximum.accumulate(np.r_[0,e])[1:]-e).max())
def diario(s):
    d=pd.read_pickle(f"{S}/cache/{s}.pkl"); ny=d.index-pd.Timedelta(hours=7)
    mi=ny.hour*60+ny.minute; m=(mi>=570)&(mi<958)&(ny.dayofweek<5); d=d[m]; f=ny[m].normalize()
    g=d.groupby(f); D=pd.DataFrame(dict(o=g.open.first(),h=g.high.max(),l=g.low.min(),c=g.close.last(),n=g.size()))
    D=D[D.n>=300]          # sesiones casi completas (390 min posibles)
    pc=D.c.shift(); tr=np.maximum(D.h-D.l,np.maximum((D.h-pc).abs(),(D.l-pc).abs())); D["atr"]=tr.rolling(20).mean()
    return D
def operar(D,s,viernes=False,k=1.0):
    c,h,l,atr=D.c.to_numpy(),D.h.to_numpy(),D.l.to_numpy(),D.atr.to_numpy(); F=D.index; out=[]; mtm=np.zeros(len(D)); i=21
    while i<len(D)-1:
        ibs=(c[i]-l[i])/(h[i]-l[i]) if h[i]>l[i] else .5
        if not (ibs<.2 and c[i]<c[i-1] and np.isfinite(atr[i])): i+=1; continue
        if viernes and (F[i+1]-F[i]).days>1: i+=1; continue      # no abre si la siguiente pausa > 2 h
        j=i+1
        while True:
            if c[j]>h[j-1] or j-i>=5 or j==len(D)-1: break
            if viernes and (F[j+1]-F[j]).days>1: break            # cierra antes del fin de semana / festivo
            j+=1
        noches=(F[j]-F[i]).days; e=c[i]; A=atr[i]
        bruto=(c[j]-e)/A; coste=k*(SPR[s]+SWAP*noches)*1e-4*e/A
        out.append((F[i],F[j],s,bruto,coste,j-i,noches))
        mtm[i+1:j+1]+=np.diff(c[i:j+1])/A; mtm[i+1]-=k*SPR[s]*1e-4*e/A; mtm[i+1:j+1]-=k*SWAP*1e-4*e/A*np.diff(F[i:j+1]).astype("timedelta64[D]").astype(float)
        i=j+1
    return pd.DataFrame(out,columns=["fecha","salida","mkt","r","c","sesiones","noches"]),pd.Series(mtm,index=F)
def res(o,txt):
    n=o.r-o.c; y=(o.fecha.max()-o.fecha.min()).days/365.25; pf=n.groupby(o.fecha).mean(); a=n.groupby(o.fecha.dt.year).sum()
    print(f"  {txt:34s} n {len(o):5d} bruto {o.r.mean():+.3f} coste {o.c.mean():.3f} neto {n.mean():+.3f} t(sem) {tsem(n,o.fecha):+.2f} t(fecha) {pf.mean()/pf.std()*np.sqrt(len(pf)):+.2f} R/año {n.sum()/y:+5.1f} peor {n.min():+.2f} años+ {(a>0).sum()}/{len(a)}")
DD={s:diario(s) for s in SPR}
for s,D in DD.items(): print(s,D.index.min().date(),D.index.max().date(),len(D),"sesiones")
v24=pd.read_csv(f"{S}/10-comparacion-v024/v024_ops.csv",sep=";"); v24["fecha"]=pd.to_datetime(v24.Fecha,format="%Y.%m.%d"); d24=v24.R.groupby(v24.fecha).sum()
ref=pd.read_csv(f"{S}/orb_ref.csv",parse_dates=["fecha"]); d18=ref.neto_ftmo.groupby(ref.fecha.dt.normalize()).sum()

print("\n== D1 en qué días pierde el ORB (réplica v018 2012-26, rasgos conocidos antes de la apertura) ==")
D=DD["US100"].copy(); D["ibs"]=(D.c-D.l)/(D.h-D.l); D["ibs_ayer"]=D.ibs.shift(); D["hueco"]=(D.o/D.c.shift()-1)/(D.atr.shift()/D.c.shift())
D["atr_rel"]=D.atr.shift()/D.atr.shift().rolling(250).median(); D["orb"]=d18.reindex(D.index)
x=D.dropna(subset=["orb","ibs_ayer","hueco","atr_rel"])
for col,cortes in (("ibs_ayer",[0,.2,.5,.8,1]),("hueco",[-9,-.5,-.15,.15,.5,9]),("atr_rel",[0,.8,1,1.25,9])):
    g=x.groupby(pd.cut(x[col],cortes)).orb.agg(["size","mean"]); print(f"  {col}: "+" | ".join(f"{k}: n {int(r['size'])} {r['mean']:+.3f}" for k,r in g.iterrows()))
print("  día semana: "+" | ".join(f"{k}: {v:+.3f}" for k,v in x.groupby(x.index.dayofweek).orb.mean().items()))

for nombre,vie in (("R1 reto (fin de semana permitido)",False),("R2 fondeada Standard (fuera el viernes)",True)):
    print(f"\n== {nombre} ==")
    O=[];M={}
    for s,D in DD.items():
        o,m=operar(D,s,vie); O.append(o); M[s]=m; res(o,s)
    o=pd.concat(O); res(o,"3 mercados 2012-26"); res(o[o.fecha>="2023-01-01"],"3 mercados 2023-26"); res(o[o.fecha<"2023-01-01"],"3 mercados 2012-22")
    O2=pd.concat([operar(D,s,vie,k=2)[0] for s,D in DD.items()]); res(O2,"coste x2")
    print("   sesiones medias",round(o.sesiones.mean(),2),"noches",round(o.noches.mean(),2),"| R/año por año:",(o.r-o.c).groupby(o.fecha.dt.year).sum().round(1).to_dict())
    if not vie: M1,O1=M,o
    else: M2,Ov=M,o

print("\n== H5 complemento (P&L diario marcado a mercado de la reversión, suma de 3 mercados) ==")
for txt,M in (("R1",M1),("R2",M2)):
    rev=pd.concat(M,axis=1).fillna(0).sum(1)
    for nom,orb in (("v024 2022-26",d24),("v018 2012-26",d18)):
        dias=pd.bdate_range(max(orb.index.min(),rev.index.min()),min(orb.index.max(),rev.index.max()))
        a=orb.reindex(dias,fill_value=0.); b=rev.reindex(dias,fill_value=0.)
        m=pd.DataFrame(dict(o=a,b=b)).groupby(dias.to_period("M")).sum(); malos=m.o<=m.o.quantile(.1)
        print(f"  {txt} vs ORB {nom}: corr diaria {a.corr(b):+.2f} mensual {m.o.corr(m.b):+.2f} | reversión en días que el ORB pierde {b[a<0].mean():+.3f} R (suma {b[a<0].sum():+.1f}), días que gana {b[a>0].mean():+.3f} | 10 % peores meses ORB: ORB {m.o[malos].sum():+.1f}, reversión {m.b[malos].sum():+.1f}")

print("\n== H6 cuenta FTMO 2-Step: ORB v024 2 % frente a ORB 2 % + reversión 0,3 % por mercado (2022-26) ==")
dias=pd.bdate_range("2022-01-12","2026-11-05"); A=d24.reindex(dias,fill_value=0.).to_numpy()
rng=np.random.default_rng(11)
def fases(x,N=6000,L=756):
    ok=f1=0
    for _ in range(N):
        k=rng.integers(0,len(x)-10,L//10+1); y=x[np.concatenate([np.arange(i,i+10) for i in k])[:L]]
        def f(z,obj):
            s=np.cumsum(z); a=np.flatnonzero(s>=obj); b=np.flatnonzero((s<=-10)|(z<=-5)); ia=a[0] if len(a) else 10**9; ib=b[0] if len(b) else 10**9
            return (ia<ib), min(ia,ib)
        p,t=f(y,10)
        if p:
            f1+=1; p2,_=f(y[t+1:],5); ok+=p2
    return f1/N,ok/N
for txt,M in (("R1",M1),("R2",M2)):
    rev=pd.concat(M,axis=1).fillna(0).sum(1).reindex(dias,fill_value=0.).to_numpy()
    for nom,x in (("ORB 2 % solo",2*A),(f"ORB 2 % + reversión {txt} 0,3 %",2*A+0.3*rev),(f"reversión {txt} 0,3 % sola",0.3*rev)):
        y=len(x)/252; p1,p2=fases(x)
        print(f"  {nom:34s} %/año {x.sum()/y:+5.1f} peor racha {dd(x):5.1f} % ganancia/racha {x.sum()/y/dd(x):.2f} peor día {x.min():+.2f} % | fase 1 {p1:.0%} ambas {p2:.0%}")
    if txt=="R1": break
