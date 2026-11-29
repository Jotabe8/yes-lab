import pickle,numpy as np,pandas as pd,sys
from geng import PX,R0
S=pickle.load(open("S.pkl","rb")); X=0.02*PX/R0
FEE=540.0; SIZE=100000; EUR=1.12; CAPX=13
def adj(key,riskpct,flat=False):
    k=key[0]; s=S[key]; c=0.05 if flat else 0.05/k
    cap=np.minimum(1,CAPX/(X/k*riskpct/2))
    return (s-c)*cap
def year(rk,fk,RC=2.0,RF=1.5,N=10000,days=252,block=20,seed=7,sub=None,flat=False):
    a=adj(rk,RC,flat); b=adj(fk,RF,flat)
    if sub: a=a[(a.index>=sub[0])&(a.index<sub[1])]; b=b.reindex(a.index)
    cl=pd.bdate_range(a.index.min(),a.index.max()); R=a.reindex(cl).values; RFv=b.reindex(cl).values
    rng=np.random.default_rng(seed)
    st=rng.integers(0,len(R)-block,(N,days//block+1)); idx=(st[:,:,None]+np.arange(block)).reshape(N,-1)[:,:days]
    has=np.isfinite(R[idx]); r=np.where(has,R[idx],0); rf=np.where(has,RFv[idx],0)
    bal=np.zeros(N); stg=np.zeros(N,int); tdays=np.zeros(N); since=np.zeros(N); refunded=np.zeros(N,bool)
    fees=np.ones(N); pay=np.zeros(N); cash=-FEE*np.ones(N); worst=cash.copy(); nrew=np.zeros(N); lostf=np.zeros(N); first=np.full(N,np.nan); npass1=np.zeros(N)
    for t in range(days):
        fund=stg==2
        x=np.where(fund,rf[:,t],r[:,t]); risk=np.where(fund,RF,RC)
        pnl=np.maximum(x*risk,-1.5*risk); bal+=pnl; tdays+=has[:,t]
        fail=(bal<=-10)|(pnl<=-5); lostf+=fail&fund
        p1=(stg==0)&~fail&(bal>=10)&(tdays>=4); p2=(stg==1)&~fail&(bal>=5)&(tdays>=4); npass1+=p1
        first=np.where(p2&np.isnan(first),t+1,first)
        since=np.where(fund,since+1,0); can=fund&~fail&(since>=10)&(bal>0)
        amt=np.where(can,bal/100*SIZE*0.8/EUR,0)+np.where(can&~refunded,FEE,0)
        refunded|=can; pay+=amt; cash+=amt; nrew+=can; since=np.where(can,0,since)
        fees+=fail; cash-=np.where(fail,FEE,0); worst=np.minimum(worst,cash)
        stg=np.where(fail,0,np.where(p1,1,np.where(p2,2,stg)))
        reset=fail|p1|p2|can
        bal=np.where(reset,0,bal); tdays=np.where(fail|p1|p2,0,tdays); refunded=np.where(fail,False,refunded)
    net=pay-fees*FEE; P=lambda q: np.percentile(net,q)
    pass_rate=(npass1.sum())/(fees.sum()+0)  # aprox
    return dict(medio=net.mean(),p10=P(10),mediana=P(50),p90=P(90),ppos=(net>0).mean()*100,cuotas=fees.mean(),
                llega_fondeada=np.isfinite(first).mean()*100,dias_fondeada=np.nanmedian(first),fondeadas_perdidas=lostf.mean(),retiros=nrew.mean(),peor_caja=np.median(worst),peor_caja10=np.percentile(worst,10))
