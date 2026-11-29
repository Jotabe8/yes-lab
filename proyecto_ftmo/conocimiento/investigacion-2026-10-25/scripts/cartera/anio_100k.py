# 1 año de ORB US100 en FTMO 2-Step 100K (cuota 540 € de tarifa; 439 € era precio con promoción; pasar otra cuota como argumento: python anio_100k.py 439), reto 2 % / fondeada 1,5 %, recompras ilimitadas, con regla de noticias.
import numpy as np, pandas as pd, sys
T=pd.read_csv("../walkforward/orb_news_2018_2026.csv",parse_dates=["d"]).set_index("d")
cal=pd.bdate_range(T.index.min(),T.index.max())
R=T.R.reindex(cal).values; RF=T.Rf.reindex(cal).values; IW=T.inwin.reindex(cal).fillna(0).values
HC=0.05; FEE=float(sys.argv[1]) if len(sys.argv)>1 else 540.0; SIZE=100000; EUR=1.12; RC=2.0; RF_=1.5
def year(mode,q=0.0574,pnews=0.14,N=10000,days=252,block=20,seed=7):
    rng=np.random.default_rng(seed)
    st=rng.integers(0,len(R)-block,(N,days//block+1)); idx=(st[:,:,None]+np.arange(block)).reshape(N,-1)[:,:days]
    has=np.isfinite(R[idx]); r=np.where(has,R[idx]-HC,0); rf=np.where(has,RF[idx]-HC,0); iw=IW[idx]
    news=rng.random((N,days))<pnews
    bal=np.zeros(N); stg=np.zeros(N,int); tdays=np.zeros(N); since=np.zeros(N); refunded=np.zeros(N,bool)
    fees=np.ones(N); pay=np.zeros(N); first=np.full(N,np.nan); cash=-FEE*np.ones(N); worst=cash.copy(); nrew=np.zeros(N); nrefund=np.zeros(N); breaches=np.zeros(N)
    for t in range(days):
        fund=stg==2
        x=r[:,t].copy()
        if mode=="std_close": x=np.where(fund&news[:,t],rf[:,t],x)
        risk=np.where(fund,RF_,RC)
        pnl=np.maximum(x*risk,-1.5*risk); bal+=pnl
        tdays+=has[:,t]
        fail=(bal<=-10)|(pnl<=-5)
        if mode=="std_naked":
            br=fund&news[:,t]&has[:,t]&(rng.random(N)<q*np.where(iw[:,t]>0,1,1)); breaches+=br; fail|=br
        # fases
        p1=(stg==0)&~fail&(bal>=10)&(tdays>=4); p2=(stg==1)&~fail&(bal>=5)&(tdays>=4)
        newfund=p2; first=np.where(newfund&np.isnan(first),t+1,first)
        # retiros cada 10 dias habiles
        since=np.where(fund,since+1,0)
        can=fund&~fail&(since>=10)&(bal>0)
        amt=np.where(can,bal/100*SIZE*0.8/EUR,0)+np.where(can&~refunded,FEE,0)
        nrefund+=can&~refunded; refunded|=can; pay+=amt; cash+=amt; nrew+=can; since=np.where(can,0,since)
        # recompra
        fees+=fail; cash-=np.where(fail,FEE,0); worst=np.minimum(worst,cash)
        stg=np.where(fail,0,np.where(p1,1,np.where(p2,2,stg)))
        reset=fail|p1|p2|can
        bal=np.where(reset,0,bal); tdays=np.where(fail|p1|p2,0,tdays); refunded=np.where(fail,False,refunded)
    net=pay-fees*FEE
    pc=lambda a,q_: np.percentile(a,q_)
    return dict(mode=mode,mean=net.mean(),med=np.median(net),p10=pc(net,10),p25=pc(net,25),p75=pc(net,75),p90=pc(net,90),ppos=(net>0).mean()*100,
                fees=fees.mean(),fees90=pc(fees,90),spent=(fees*FEE).mean(),funded=np.isfinite(first).mean()*100,tfirst=np.nanmedian(first),
                rewards=nrew.mean(),refunds=nrefund.mean(),worst=np.median(worst),worst10=pc(worst,10),breaches=breaches.mean())
rows=[year("swing"),year("std_close"),year("std_naked",q=0.0574),year("std_naked",q=0.115)]
D=pd.DataFrame(rows); D.loc[3,"mode"]="std_naked_x2"; D.to_csv(f"anio_100k_2step_{FEE:.0f}.csv",index=False)
print(f"Cuota: {FEE:.0f} €")
for _,x in D.iterrows():
    print(f"\n## {x['mode']}")
    print(f"  neto año: medio {x['mean']:+,.0f} € | P10 {x.p10:+,.0f} | P25 {x.p25:+,.0f} | mediana {x.med:+,.0f} | P75 {x.p75:+,.0f} | P90 {x.p90:+,.0f} | P(neto>0) {x.ppos:.0f}%")
    print(f"  cuotas: {x.fees:.1f} de media (P90 {x.fees90:.0f}) = {x.spent:,.0f} € | llega a fondeada: {x.funded:.0f}% (mediana {x.tfirst:.0f} días hábiles) | retiros/año {x.rewards:.1f} | cuotas devueltas {x.refunds:.1f}")
    print(f"  caja: peor momento del año (mediana) {x.worst:+,.0f} € | 10 % peores {x.worst10:+,.0f} € | incumplimientos por noticias {x.breaches:.2f}/año")
