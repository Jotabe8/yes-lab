"""Simulación de 4 cuentas FTMO 2-Step con ORB, Centinela o los dos (19-12-2026, petición de Jorge).
Mismos supuestos que la previsión de 3 meses y el doc de 500 €/mes: serie ORB v018 con ajuste a cero (dos-orb/serie_v018_be.csv) menos 0,05 R,
Centinela (sentry ops_US100_trail.csv) con 0,5 pb por lado de deslizamiento extra, fechas comunes 2018-26 en bloques de 20 días,
mezcla de ventaja conservada 100/60/40/0 % (pesos 20/35/30/15) para las dos estrategias, recompra al suspender, 24 meses, 1 € = 1,17 $.
Reglas: fase 1 +10 %, fase 2 +5 %, mínimo 4 días con operación, pérdida máxima 10 % estática y diaria 5 %; fondeada: retiro mensual
de todo lo ganado (80 %), cuota devuelta con el primer retiro. Sin ORB en juego (V2), sin impuestos."""
import numpy as np, pandas as pd, sys
P="/mnt/project-files/"; S=sys.argv[1] if len(sys.argv)>1 else "/mnt/user-data/uploads/Prop Firm Challenges/sentry"
EUR=1.17; BLOCK=20; DAYS=504; N=8000
c=pd.bdate_range("2018-01-23","2026-09-30")
U=pd.read_csv(P+"dos-orb/serie_v018_be.csv",parse_dates=["d"]).set_index("d")
UR=(U.R-0.05).reindex(c).values; URB=(U.Rbe-0.05).reindex(c).values
o=pd.read_csv(f"{S}/01-ruido-limpio/ops_US100_trail.csv",parse_dates=["fecha"]); n=o.r-o.c-2*0.005/o["stop"]
CR=n.groupby(o.fecha).sum().reindex(c).values     # NaN = sin operación
print("ORB R/año",np.nansum(UR)/len(c)*252,"Centinela R/año",np.nansum(CR)/len(c)*252,"corr",pd.Series(np.nan_to_num(UR)).corr(pd.Series(np.nan_to_num(CR))))
def simula(k,cfg,size,fee,rr,rf,seed=3):
    """cfg: lista de 4 (peso ORB, peso Centinela) por cuenta; rr riesgo total en retos, rf en fondeada (%)."""
    ur=UR-(1-k)*np.nanmean(UR); urb=URB-(1-k)*np.nanmean(URB); cr=CR-(1-k)*np.nanmean(CR)
    rng=np.random.default_rng(seed); st=rng.integers(0,len(c)-BLOCK,(N,DAYS//BLOCK+1)); I=(st[:,:,None]+np.arange(BLOCK)).reshape(N,-1)[:,:DAYS]
    wo=np.array([a for a,b in cfg]); wc=np.array([b for a,b in cfg]); A=4
    bal=np.zeros((N,A)); stg=np.zeros((N,A),int); td=np.zeros((N,A)); ref=np.zeros((N,A),bool)
    caja=-fee*A*np.ones(N); minc=caja.copy(); retos=np.full(N,A); pay_y=np.zeros((N,2)); fee_y=np.zeros((N,2)); fee_y[:,0]=fee*A
    fund_any=np.zeros(N,bool); allfail=np.zeros(N,int)
    for t in range(DAYS):
        j=I[:,t]; y=t//252
        ro=ur[j]; rob=urb[j]; rc=cr[j]; ho=np.isfinite(ro); hc=np.isfinite(rc)
        ro=np.nan_to_num(ro)[:,None]; rob=np.nan_to_num(rob)[:,None]; rc=np.nan_to_num(rc)[:,None]
        fund=stg==2; risk=np.where(fund,rf,rr)
        pnl=risk*(wo*np.where(fund,rob,ro)+wc*rc); bal+=pnl
        td+=((ho[:,None]&(wo>0))|(hc[:,None]&(wc>0)))
        fail=(bal<=-10)|(pnl<=-5)
        p1=(stg==0)&~fail&(bal>=10)&(td>=4); p2=(stg==1)&~fail&(bal>=5)&(td>=4)
        allfail+=(fail&fund).sum(1)==A
        cobro=fund&~fail&((t+1)%21==0)&(bal>0)
        pay=np.where(cobro,bal*size/100*0.8/EUR,0)+np.where(cobro&~ref,fee,0)
        ref|=cobro; caja+=pay.sum(1)-fail.sum(1)*fee; pay_y[:,y]+=pay.sum(1); fee_y[:,y]+=fail.sum(1)*fee; retos+=fail.sum(1)
        minc=np.minimum(minc,caja); fund_any|=(p2).any(1)
        stg=np.where(fail,0,np.where(p1,1,np.where(p2,2,stg)))
        bal=np.where(fail|p1|p2|cobro,0,bal); td=np.where(fail|p1|p2,0,td); ref=np.where(fail,False,ref)
    return dict(n1=pay_y[:,0]-fee_y[:,0],n2=pay_y[:,1]-fee_y[:,1],minc=minc,retos=retos,fund=fund_any,allfail=allfail>0)
W={1.0:.20,.6:.35,.4:.30,0.:.15}
def mezcla(cfg,size,fee,rr,rf):
    R=[simula(k,cfg,size,fee,rr,rf) for k in W]; w=np.array(list(W.values()))
    # caminos ponderados: se remuestrean según los pesos para percentiles
    rng=np.random.default_rng(1); idx=rng.choice(4,N,p=w); g=lambda key: np.array([R[i][key][m] for m,i in enumerate(idx)])
    n1,n2,mc,rt,af=g("n1"),g("n2"),g("minc"),g("retos"),g("allfail"); tot=n1+n2
    return dict(a1_media=n1.mean(),a1_tipico=np.median(n1),a2_media=n2.mean(),a2_tipico=np.median(n2),dos_media=tot.mean(),dos_tipico=np.median(tot),
                dos_malo=np.percentile(tot,10),dos_bueno=np.percentile(tot,90),p_neg=(tot<0).mean(),caja_tipica=np.median(mc),caja_mala=np.percentile(mc,10),
                retos=np.median(rt),p_todas_fondeadas_caen=af.mean())
CFG={"4 cuentas solo ORB (como ahora)":[(1,0)]*4,"3 ORB + 1 Centinela (el plan de C)":[(1,0)]*3+[(0,1)],
     "2 ORB + 2 Centinela":[(1,0)]*2+[(0,1)]*2,"4 cuentas con los dos a medias":[(.5,.5)]*4,"4 cuentas solo Centinela":[(0,1)]*4}
pd.set_option("display.width",250); pd.set_option("display.float_format",lambda v:f"{v:,.2f}")
for nom,size,fee,rr,rf in (("10K (89 €, retos 2 %, fondeada 1,5 %)",10_000,89,2.0,1.5),("100K (540 €, retos 2 %, fondeada 0,3 %)",100_000,540,2.0,0.3)):
    print("\n==",nom,"=="); T=pd.DataFrame({k:mezcla(v,size,fee,rr,rf) for k,v in CFG.items()}).T; print(T.to_string())
