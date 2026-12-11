# 1 año de ORB US100 v018 en FTMO 2-Step Swing con K cuentas de 100K a la vez (K = 1..4; 4 = tope de 400K por estrategia).
# Misma señal en todas las cuentas: las K cuentas ven exactamente las mismas operaciones (mismos días remuestreados),
# pero cada una lleva su propio estado (fase, saldo, días, retiros, recompras). Así la correlación es la real:
# idéntica en el mercado, distinta solo por la fase en que está cada cuenta.
# Reto 2 % con trailing 3R/1R (columna R); fondeada 1,5 % con stop a entrada a +2 R (columna Rbe). Cuota 540 €.
# Uso: python anio_4x100k.py SERIE.csv [cuota]   (SERIE.csv con columnas d, R, Rbe: R por operación, una por día, filtro vol p90)
import numpy as np, pandas as pd, sys
T=pd.read_csv(sys.argv[1],parse_dates=["d"]).set_index("d").sort_index()
FEE=float(sys.argv[2]) if len(sys.argv)>2 else 540.0
cal=pd.bdate_range(T.index.min(),T.index.max())
R=T.R.reindex(cal).values; RB=T.Rbe.reindex(cal).values
HC=0.05; SIZE=100000; EUR=1.12; RC=2.0; RFU=1.5
def year(K,gap=0,N=10000,days=252,block=20,seed=7):
    # gap: días hábiles entre la compra de una cuenta y la siguiente (0 = las K a la vez)
    start=np.arange(K)*gap
    rng=np.random.default_rng(seed)
    st=rng.integers(0,len(R)-block,(N,days//block+1)); idx=(st[:,:,None]+np.arange(block)).reshape(N,-1)[:,:days]
    has=np.isfinite(R[idx]); r=np.where(has,R[idx]-HC,0); rb=np.where(has,RB[idx]-HC,0)
    S=(N,K)
    bal=np.zeros(S); stg=np.zeros(S,int); tdays=np.zeros(S); since=np.zeros(S); refunded=np.zeros(S,bool)
    fees=np.ones(S); pay=np.zeros(S); first=np.full(S,np.nan); nrew=np.zeros(S); lostf=np.zeros(S)
    cash=np.zeros(N); worst=cash.copy()
    for t in range(days):
        act=(t>=start)[None,:]; cash-=FEE*(start==t).sum()
        fund=stg==2
        x=np.where(fund,rb[:,t][:,None],r[:,t][:,None])
        risk=np.where(fund,RFU,RC)
        pnl=np.where(act,np.maximum(x*risk,-1.5*risk),0); bal+=pnl
        tdays+=has[:,t][:,None]&act
        fail=(bal<=-10)|(pnl<=-5); lostf+=fail&fund
        p1=(stg==0)&~fail&(bal>=10)&(tdays>=4); p2=(stg==1)&~fail&(bal>=5)&(tdays>=4)
        first=np.where(p2&np.isnan(first),t+1,first)
        since=np.where(fund,since+1,0)
        can=fund&~fail&(since>=10)&(bal>0)
        amt=np.where(can,bal/100*SIZE*0.8/EUR,0)+np.where(can&~refunded,FEE,0)
        refunded|=can; pay+=amt; nrew+=can; since=np.where(can,0,since)
        fees+=fail
        cash+=amt.sum(1)-np.where(fail,FEE,0).sum(1); worst=np.minimum(worst,cash)
        stg=np.where(fail,0,np.where(p1,1,np.where(p2,2,stg)))
        bal=np.where(fail|p1|p2|can,0,bal); tdays=np.where(fail|p1|p2,0,tdays); refunded=np.where(fail,False,refunded)
    net=(pay-fees*FEE).sum(1); F=fees.sum(1)
    pc=np.percentile
    # correlación entre el neto anual de la cuenta 1 y la 2
    corr=np.corrcoef((pay-fees*FEE)[:,0],(pay-fees*FEE)[:,1])[0,1] if K>1 else np.nan
    return dict(K=K,gap=gap,mean=net.mean(),p10=pc(net,10),med=np.median(net),p90=pc(net,90),pneg=(net<0).mean()*100,
                p5=pc(net,5),fees=F.mean(),fees90=pc(F,90),spent=(F*FEE).mean(),worst=np.median(worst),worst10=pc(worst,10),
                worst5=pc(worst,5),nrew=nrew.sum(1).mean(),lostf=lostf.sum(1).mean(),corr=corr,
                funded=np.isfinite(first).any(1).mean()*100)
D=pd.DataFrame([year(K) for K in (1,2,3,4)]+[year(4,gap=g) for g in (20,60)]); D.to_csv(f"anio_4x100k_{FEE:.0f}.csv",index=False)
print(f"Cuota {FEE:.0f} € | 10.000 años | bloques de 20 días | mismas operaciones en todas las cuentas")
for _,x in D.iterrows():
    print(f"\n## {int(x.K)} × 100K" + (f", una cuenta nueva cada {int(x.gap)} días hábiles" if x.gap else ", todas a la vez"))
    print(f"  neto: medio {x['mean']:+,.0f} € | P5 {x.p5:+,.0f} | P10 {x.p10:+,.0f} | mediana {x.med:+,.0f} | P90 {x.p90:+,.0f} | años negativos {x.pneg:.1f} %")
    print(f"  cuotas: {x.fees:.1f} (P90 {x.fees90:.0f}) = {x.spent:,.0f} € | retiros {x.nrew:.1f} | fondeadas perdidas {x.lostf:.1f} | corr neto cuenta1-cuenta2 {x["corr"]:.2f}")
    print(f"  caja peor momento: mediana {x.worst:+,.0f} € | 10 % peor {x.worst10:+,.0f} € | 5 % peor {x.worst5:+,.0f} €")
