import numpy as np, pandas as pd, pickle
T=pd.read_csv("../walkforward/orb_news_2018_2026.csv",parse_dates=["d"]).set_index("d")
V=pickle.load(open("variantes.pkl","rb"))
gc=pd.Series(dict(V["challenge: trailing 3R/1R"])); gf=pd.Series(dict(V["fondeada actual: BE 2R sin trailing"]))
cal=pd.bdate_range("2021-12-13","2026-05-08")
US=T.R.reindex(cal).values; GC=gc.reindex(cal).values; GF=gf.reindex(cal).values
HC=0.05; FEE=439.0; SIZE=100000; EUR=1.12; RC=2.0; RFU=1.5
def year(w,N=10000,days=252,block=20,seed=7):
    rng=np.random.default_rng(seed)
    st=rng.integers(0,len(cal)-block,(N,days//block+1)); idx=(st[:,:,None]+np.arange(block)).reshape(N,-1)[:,:days]
    hu=np.isfinite(US[idx]); u=np.where(hu,US[idx]-HC,0)
    hg=np.isfinite(GC[idx]); gcv=np.where(hg,GC[idx]-HC,0); gfv=np.where(np.isfinite(GF[idx]),GF[idx]-HC,0)
    bal=np.zeros(N); stg=np.zeros(N,int); td=np.zeros(N); since=np.zeros(N); ref=np.zeros(N,bool)
    fees=np.ones(N); pay=np.zeros(N); first=np.full(N,np.nan)
    for t in range(days):
        fund=stg==2; risk=np.where(fund,RFU,RC)
        g=np.where(fund,gfv[:,t],gcv[:,t])
        pnl=np.maximum(u[:,t]*risk,-1.5*risk)+np.maximum(g*w*risk,-1.5*w*risk); bal+=pnl
        td+=(hu[:,t]|(hg[:,t]&(w>0)))
        fail=(bal<=-10)|(pnl<=-5)
        p1=(stg==0)&~fail&(bal>=10)&(td>=4); p2=(stg==1)&~fail&(bal>=5)&(td>=4)
        first=np.where(p2&np.isnan(first),t+1,first)
        since=np.where(fund,since+1,0); can=fund&~fail&(since>=10)&(bal>0)
        amt=np.where(can,bal/100*SIZE*0.8/EUR,0)+np.where(can&~ref,FEE,0)
        ref|=can; pay+=amt; since=np.where(can,0,since)
        fees+=fail; stg=np.where(fail,0,np.where(p1,1,np.where(p2,2,stg)))
        reset=fail|p1|p2|can; bal=np.where(reset,0,bal); td=np.where(fail|p1|p2,0,td); ref=np.where(fail,False,ref)
    net=pay-fees*FEE
    return net.mean(),np.median(net),np.percentile(net,10),(net>0).mean()*100,fees.mean(),np.nanmedian(first)
print("2-Step 100K, reto 2 % / fondeada 1,5 % (US100), 2021-12 a 2026-05, coste extra 0,05 R")
for w in ():
    m,md,p10,pp,f,tf=year(w)
    print(f"GER40 al {w:.2f} del riesgo US100: neto medio {m:+,.0f} EUR | mediana {md:+,.0f} | P10 {p10:+,.0f} | P(>0) {pp:.0f}% | cuotas {f:.1f} | dias a fondeada {tf:.0f}")
print("\nControles")
import math
base_RC,base_RF=RC,RFU
for w in (0.5,1.0):
    k=math.sqrt(1+w*w)
    RC,RFU=base_RC*k,base_RF*k
    m,md,p10,pp,f,tf=year(0); print(f"US100 solo con riesgo x{k:.2f} (misma volatilidad que +GER40 {w}): medio {m:+,.0f} | P10 {p10:+,.0f} | P(>0) {pp:.0f}% | cuotas {f:.1f}")
    RC,RFU=base_RC,base_RF
gmean_c=np.nanmean(GC); gmean_f=np.nanmean(GF)
GC=GC-gmean_c; GF=GF-gmean_f
for w in (0.5,1.0):
    m,md,p10,pp,f,tf=year(w); print(f"GER40 SIN edge (R medio restado) al {w}: medio {m:+,.0f} | P10 {p10:+,.0f} | P(>0) {pp:.0f}% | cuotas {f:.1f}")
