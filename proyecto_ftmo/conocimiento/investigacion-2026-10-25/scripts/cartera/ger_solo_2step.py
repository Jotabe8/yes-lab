# GER40 solo en cuenta 2-Step 100K propia (25/10/2026). Misma mecanica que cartera_2step_ger.py.
# Aproximacion: usa la serie del reto (trailing 3R/1R, orb_ger_base.pkl) tambien en fondeada (diferencia vs BE 2R ~0,01 R, dentro del ruido).
import numpy as np, pandas as pd, pickle
T=pd.read_csv("../walkforward/orb_news_2018_2026.csv",parse_dates=["d"]).set_index("d")
g=pd.DataFrame(pickle.load(open("orb_ger_base.pkl","rb")),columns=["d","R"]).set_index("d").R
cal=pd.bdate_range("2021-12-13","2026-05-08")
SER={"US100":T.R.reindex(cal).values,"GER40":g.reindex(cal).values}
HC=0.05; SIZE=100000; EUR=1.12
def year(X,RC,RFU,FEE,N=10000,days=252,block=20,seed=7):
    rng=np.random.default_rng(seed)
    st=rng.integers(0,len(cal)-block,(N,days//block+1)); idx=(st[:,:,None]+np.arange(block)).reshape(N,-1)[:,:days]
    h=np.isfinite(X[idx]); u=np.where(h,X[idx]-HC,0)
    bal=np.zeros(N); stg=np.zeros(N,int); td=np.zeros(N); since=np.zeros(N); ref=np.zeros(N,bool)
    fees=np.ones(N); pay=np.zeros(N); first=np.full(N,np.nan); funded_days=np.zeros(N)
    for t in range(days):
        fund=stg==2; risk=np.where(fund,RFU,RC); funded_days+=fund
        pnl=np.maximum(u[:,t]*risk,-1.5*risk); bal+=pnl; td+=h[:,t]
        fail=(bal<=-10)|(pnl<=-5)
        p1=(stg==0)&~fail&(bal>=10)&(td>=4); p2=(stg==1)&~fail&(bal>=5)&(td>=4)
        first=np.where(p2&np.isnan(first),t+1,first)
        since=np.where(fund,since+1,0); can=fund&~fail&(since>=10)&(bal>0)
        amt=np.where(can,bal/100*SIZE*0.8/EUR,0)+np.where(can&~ref,FEE,0)
        ref|=can; pay+=amt; since=np.where(can,0,since)
        fees+=fail; stg=np.where(fail,0,np.where(p1,1,np.where(p2,2,stg)))
        reset=fail|p1|p2|can; bal=np.where(reset,0,bal); td=np.where(fail|p1|p2,0,td); ref=np.where(fail,False,ref)
    net=pay-fees*FEE
    return net.mean(),np.median(net),np.percentile(net,10),np.percentile(net,90),(net>0).mean()*100,fees.mean(),np.nanmedian(first),(~np.isnan(first)).mean()*100
print("2-Step 100K, una cuenta por sistema, 2021-12 a 2026-05, coste extra 0,05 R, 10.000 anios")
for FEE in (439,540):
  for s,RC,RFU in [("US100",2,1.5),("GER40",2,1.5),("GER40",1.5,1.0),("GER40",1,0.75)]:
    m,md,p10,p90,pp,f,tf,pf=year(SER[s],RC,RFU,FEE)
    print(f"cuota {FEE} | {s} {RC}%/{RFU}% | medio {m:+,.0f} | mediana {md:+,.0f} | P10 {p10:+,.0f} | P90 {p90:+,.0f} | P(>0) {pp:.0f}% | cuotas {f:.1f} | P(fondear) {pf:.0f}% | dias a fondeada {tf:.0f}")
print("Control: GER40 sin edge (R medio restado)")
X=SER["GER40"]-np.nanmean(SER["GER40"])
for RC,RFU in [(2,1.5),(1,0.75)]:
    m,md,p10,p90,pp,f,tf,pf=year(X,RC,RFU,540)
    print(f"cuota 540 | GER40 sin edge {RC}%/{RFU}% | medio {m:+,.0f} | P10 {p10:+,.0f} | P(>0) {pp:.0f}% | cuotas {f:.1f}")
