# Monte Carlo de 1 año de operativa FTMO 1-Step 10K con ORB GER40 (y US100 de referencia)
import pickle,os,numpy as np,pandas as pd
exec(open("orb_ger.py").read().split("def run(")[0])          # sim_day + days GER40
ge_tr=pd.Series({d:x for d in DL for x in [sim_day(days[d])] if x is not None})
ge_nt=pd.Series({d:x for d in DL for x in [sim_day(days[d],act=0)] if x is not None})
combos,DLu,M=pickle.load(open("../walkforward/grid.pkl","rb")); DLu=pd.to_datetime(DLu)
ix=lambda c:[i for i,k in enumerate(combos) if k==c][0]
us_tr=pd.Series(M[ix(dict(orm=10,body=10,atrpct=15,act=3,dist=1.0))],index=DLu).dropna()
us_nt=pd.Series(M[ix(dict(orm=10,body=10,atrpct=15,act=0,dist=1.0))],index=DLu).dropna()
cal=pd.bdate_range(max(ge_tr.index.min(),us_tr.index.min()),min(ge_tr.index.max(),us_tr.index.max()))
T=pd.DataFrame({"ge_tr":ge_tr,"ge_nt":ge_nt,"us_tr":us_tr,"us_nt":us_nt}).reindex(cal)
T=T[T.notna().any(axis=1)].values  # columnas: 0 ge_tr 1 ge_nt 2 us_tr 3 us_nt
HC=0.05; FEE=88.0; MAXFEES=8; EURUSD=1.12
def year(rng,cols_ch,cols_fd,r_ch,r_fd,days=252,block=20):
    idx=np.concatenate([np.arange(s,s+block) for s in rng.integers(0,len(T)-block,days//block+2)])[:days]
    fees=1; stage=0; bal=peak=10000.; best=0.; pay=0.; npass=0; since=0; funded_days=0; first_pass=None
    for t,i in enumerate(idx):
        row=T[i]; cols,risk=(cols_ch,r_ch) if stage==0 else (cols_fd,r_fd)
        pnl=sum((row[c]-HC)*risk[k]*100 for k,c in enumerate(cols) if not np.isnan(row[c]))
        pnl=max(pnl,-300); bal+=pnl; peak=max(peak,bal); best=max(best,pnl)
        if stage==1:
            funded_days+=1; since+=1
            if since>=10 and bal>10000: pay+=0.9*(bal-10000); bal=peak=10000.; since=0
        if bal<=peak-1000:                       # cuenta perdida
            if fees>=MAXFEES: return pay,fees,npass,funded_days,first_pass,True
            fees+=1; stage=0; bal=peak=10000.; best=0.; continue
        if stage==0 and bal-10000>=1000 and best<=0.5*(bal-10000):
            stage=1; npass+=1; bal=peak=10000.; since=0
            if first_pass is None: first_pass=t+1
    return pay,fees,npass,funded_days,first_pass,False
def run(name,cols_ch,cols_fd,r_ch,r_fd,n=20000,seed=5):
    rng=np.random.default_rng(seed); R=np.array([year(rng,cols_ch,cols_fd,r_ch,r_fd)[:5] for _ in range(n)],dtype=float)
    pay,fees,npass,fd,fp=R.T; net=(pay-fees*FEE)/EURUSD
    p=lambda q:np.percentile(net,q)
    print(f"\n### {name}")
    print(f"P(pasar al menos 1 challenge en el año): {np.mean(npass>0)*100:.0f}% | mediana días hasta el 1er pase: {np.nanmedian(fp):.0f} hábiles")
    print(f"Cuotas pagadas: media {fees.mean():.1f} | P(agotar las 8): {np.mean(fees>=8)*100:.0f}% | días fondeado (media): {fd.mean():.0f}")
    print(f"Retiros brutos: media {pay.mean()/EURUSD:,.0f} € | P(cobrar algo): {np.mean(pay>0)*100:.0f}%")
    print(f"NETO del año (retiros - cuotas): media {net.mean():+,.0f} € | P(neto>0): {np.mean(net>0)*100:.0f}%")
    print(f"  percentiles: 10% {p(10):+,.0f} € | 25% {p(25):+,.0f} € | mediana {p(50):+,.0f} € | 75% {p(75):+,.0f} € | 90% {p(90):+,.0f} €")
    print(f"  peor 5%: {p(5):+,.0f} € | mejor 5%: {p(95):+,.0f} €")
run("GER40 solo | challenge 1% | fondeada 0,75% CON trailing (recomendado)",[0],[0],[1.0],[0.75])
run("GER40 solo | challenge 1% | fondeada 0,75% SIN trailing (como el EA hoy, aprox.)",[0],[1],[1.0],[0.75])
run("US100 solo (referencia) | 1% / 0,75% con trailing",[2],[2],[1.0],[0.75])
run("Cartera US100 0,75% + GER40 0,5% | fondeada 0,5% + 0,4%",[2,0],[2,0],[0.75,0.5],[0.5,0.4])
