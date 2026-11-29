# Punto de equilibrio ORB US100: riesgo x producto x tamano, 1 ano de operativa, vectorizado.
import numpy as np, pandas as pd, sys
r=pd.read_csv("../walkforward/orb_R_2018_2026.csv",index_col=0,parse_dates=True).iloc[:,0]
cal=pd.bdate_range(r.index.min(),r.index.max()); X=r.reindex(cal).values   # NaN = dia sin operacion
HC=0.05
POST='official'
CONS='net'     # 'net': Consistency (pedidos desde 12/10/2026, mejor dia <= 50 % del beneficio total); 'pos': Best Day legacy   # 'reset': tras retiro el suelo vuelve a -10 %; 'keep': el suelo no se mueve y se deja colchon del 5 %
FEE1={10:79,25:199,50:319,100:499,200:999}; FEE2={10:89,25:250,50:345,100:540,200:1080}
def sim(prod,size,rc,rf,budget,N=20000,days=252,block=20,seed=1,raw=False):
    rng=np.random.default_rng(seed)
    starts=rng.integers(0,len(X)-block,(N,days//block+1))
    idx=(starts[:,:,None]+np.arange(block)).reshape(N,-1)[:,:days]
    R=np.nan_to_num(X[idx]-HC,nan=0.0)*np.isfinite(X[idx])   # 0 sin operacion
    fee=(FEE1 if prod==1 else FEE2)[size]; maxf=max(1,int(budget//fee))
    bal=np.zeros(N); peak=np.zeros(N); st=np.zeros(N,int)          # st: 0 fase1, 1 fase2 (2-Step), 2 fondeada, 3 parado
    fees=np.ones(N); pay=np.zeros(N); best=np.zeros(N); pos=np.zeros(N); since=np.zeros(N); npass=np.zeros(N); dph=np.zeros(N); refunded=np.zeros(N,bool)
    split=0.9 if prod==1 else 0.8; dl=3.0 if prod==1 else 5.0
    for t in range(days):
        risk=np.where(st==2,rf,rc)
        pnl=np.where(st==3,0,R[:,t]*risk); pnl=np.maximum(pnl,-1.5*risk)   # % de la cuenta; deslizamiento max 1,5R
        bal+=pnl
        tradeday=(R[:,t]!=0)&(st!=3); dph+=tradeday
        best=np.where(pnl>best,pnl,best); pos+=np.where(pnl>0,pnl,0)
        # suelo
        if prod==1: floor=(np.maximum(peak,0)-10) if POST=='official' else np.minimum(peak-10,0)   # oficial: mayor saldo EOD (o inicial) - 10 %, sin tope
        else: floor=np.full(N,-10.0)
        fail=((bal<=floor)|(pnl<=-dl))&(st!=3)
        peak=np.maximum(peak,bal)
        # superar fase
        tgt=np.where(st==0,10.0,5.0)
        bd_ok=((best<=0.5*bal) if CONS=='net' else (best<=0.5*pos)) if prod==1 else np.ones(N,bool)
        mind=(dph>=4) if prod==2 else np.ones(N,bool)
        ok=(~fail)&(st<=1)&(bal>=tgt)&bd_ok&mind
        if prod==1: newst=np.where(ok,2,st)
        else: newst=np.where(ok&(st==0),1,np.where(ok&(st==1),2,st))
        reset=ok
        # fondeada: retiro cada 10 dias habiles si hay beneficio y (1-Step) Best Day ok
        since=np.where(st==2,since+1,0)
        can=(st==2)&(~fail)&(since>=10)&(bal>0)&((((best<=0.5*bal) if CONS=='net' else (best<=0.5*pos))) if prod==1 else True)
        if POST=='keep' and prod==1:
            fl=np.minimum(peak-10,0); wamt=np.maximum(bal-(fl+5),0); can=can&(wamt>0)
        else: wamt=bal
        payout=np.where(can,wamt*split/100*size*1000,0)
        refund=np.where(can&(~refunded)&(prod==2),fee,0); refunded|=can
        pay+=payout+refund
        if POST=='keep' and prod==1:
            bal=np.where(can,bal-wamt,bal); best=np.where(can,0,best); pos=np.where(can,0,pos)
        else: reset|=can
        since=np.where(can,0,since)
        npass+=ok&(newst==2)
        # fallo -> recompra si queda presupuesto
        rebuy=fail&(fees<maxf); stop=fail&(fees>=maxf)
        fees+=rebuy; newst=np.where(rebuy,0,np.where(stop,3,newst)); reset|=fail
        refunded=np.where(rebuy,False,refunded)
        st=newst
        bal=np.where(reset,0,bal); peak=np.where(reset,0,peak); best=np.where(reset,0,best); pos=np.where(reset,0,pos); dph=np.where(reset,0,dph)
    if raw: return pay, fees
    net=pay/1.12-fees*fee   # retiros $ -> EUR
    return dict(prod=prod,size=size,rc=rc,rf=rf,fee=fee,maxf=maxf,mean=net.mean(),med=np.median(net),p10=np.percentile(net,10),p90=np.percentile(net,90),
                ppos=(net>0).mean()*100,pass1=(npass>0).mean()*100,fees=fees.mean(),spent=(fees*fee).mean(),pay=pay.mean()/1.12)
if __name__=="__main__":
    budget=float(sys.argv[1]) if len(sys.argv)>1 else 632
    prods=[int(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else [1,2]
    rows=[]
    for prod in prods:
        for size in [10,25,50,100,200]:
            for rc in [0.75,1.0,1.5,2.0]:
                for rf in [0.75,1.0,1.5,2.0]:
                    rows.append(sim(prod,size,rc,rf,budget,N=6000))
    D=pd.DataFrame(rows); D.to_csv(f"equilibrio_budget{int(budget)}_p{sys.argv[2] if len(sys.argv)>2 else 12}.csv",index=False)
    pd.set_option("display.width",220)
    print(f"PRESUPUESTO DE CUOTAS {budget:.0f} €  (1 año, ORB US100 2018-2026, coste extra 0,05R)")
    for (p,s),g in D.groupby(["prod","size"]):
        b=g.sort_values("mean").iloc[-1]
        print(f"{'1-Step' if p==1 else '2-Step'} {s:>3}K cuota {b.fee:>4.0f}€ x{int(b.maxf)} | mejor: reto {b.rc}% fondeada {b.rf}% | neto medio {b['mean']:+7.0f}€ mediana {b.med:+7.0f}€ P10 {b.p10:+6.0f}€ P90 {b.p90:+7.0f}€ | P(neto>0) {b.ppos:.0f}% | P(pasar) {b.pass1:.0f}% | cuotas {b.fees:.1f}")
