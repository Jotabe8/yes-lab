# Trend following FX D1 con 2 posiciones: A (TP) y B (runner: break-even + trailing). Resultado en R (1R = riesgo total de la operacion).
import pandas as pd, numpy as np
PAIRS=["EURUSD","GBPUSD","USDJPY","AUDUSD","USDCAD","USDCHF","NZDUSD"]
SPREAD_BP=1.2      # coste ida+vuelta por posicion en pb del precio (spread+comision)
SWAP_Y=0.01        # recargo de financiacion anual sobre nocional
def load(p):
    d=pd.read_csv(f"../data/D1/{p}.csv",parse_dates=["date"]).set_index("date"); d=d[d.index.weekday<5]
    d=d[["open","high","low","close","vol"]].astype(float)
    d["vma"]=d.vol.rolling(20).mean().shift(1)
    d["ema20"]=d.close.ewm(span=20,adjust=False).mean()
    d["dh10"]=d.high.rolling(10).max().shift(1); d["dl10"]=d.low.rolling(10).min().shift(1)
    pc=d.close.shift(); tr=np.maximum(d.high-d.low,np.maximum((d.high-pc).abs(),(d.low-pc).abs()))
    d["atr"]=tr.ewm(alpha=1/14,adjust=False).mean()
    return d
DATA={p:load(p) for p in PAIRS}
def signals(d,kind,a,b):
    c=d.close
    if kind=="don":   # ruptura de Donchian a cierre: +1 si cierra por encima del maximo de a dias, -1 por debajo del minimo
        hh=d.high.rolling(a).max().shift(1); ll=d.low.rolling(a).min().shift(1)
        s=np.where(c>hh,1,np.where(c<ll,-1,0))
    else:              # cruce de EMAs: senal el dia del cruce
        f=c.ewm(span=a,adjust=False).mean(); sl=c.ewm(span=b,adjust=False).mean()
        up=(f>sl)&(f.shift()<=sl.shift()); dn=(f<sl)&(f.shift()>=sl.shift())
        s=np.where(up,1,np.where(dn,-1,0))
    return s
def sim(d,sig,sl=2.5,tp=1.5,be=2.0,tr=2.0,opp_exit=True,volk=0,exind='none'):
    vol,vma,ema,dh10,dl10=d.vol.values,d.vma.values,d.ema20.values,d.dh10.values,d.dl10.values
    o,h,l,c,atr=d.open.values,d.high.values,d.low.values,d.close.values,d.atr.values; idx=d.index
    n=len(c); trades=[]; i=60
    while i<n-1:
        s=sig[i]
        if s==0 or not np.isfinite(atr[i]): i+=1; continue
        if volk>0 and not (np.isfinite(vma[i]) and vol[i]>volk*vma[i]): i+=1; continue
        dr=int(s); A=atr[i]; e=o[i+1]; stop=e-dr*sl*A; tgt=e+dr*tp*A
        R1=sl*A   # riesgo por posicion en precio (ambas mismo stop)
        a_open=True; b_open=True; ra=rb=0.0; sb=stop; beon=False; ext=e; j=i+1; nights=0
        while j<n and (a_open or b_open):
            # intradia: primero stop (conservador), luego objetivos
            if dr==1:
                if a_open and l[j]<=stop: ra=(min(o[j],stop)-e)/R1; a_open=False
                if b_open and l[j]<=sb: rb=(min(o[j],sb)-e)/R1; b_open=False
                if a_open and h[j]>=tgt: ra=(tgt-e)/R1; a_open=False
            else:
                if a_open and h[j]>=stop: ra=(e-max(o[j],stop))/R1; a_open=False
                if b_open and h[j]>=sb: rb=(e-max(o[j],sb))/R1; b_open=False
                if a_open and l[j]<=tgt: ra=(e-tgt)/R1; a_open=False
            if not(a_open or b_open): break
            # al cierre: break-even y trailing del runner (efectivos desde el dia siguiente)
            ext=max(ext,h[j]) if dr==1 else min(ext,l[j])
            if b_open:
                if be>0 and not beon and dr*(ext-e)>=be*A: beon=True; sb=e if dr==1 and sb<e or dr==-1 and sb>e else sb
                if tr>0 and (beon or be==0):
                    ts=ext-dr*tr*atr[j]
                    sb=max(sb,ts) if dr==1 else min(sb,ts)
                ind=(exind=='ema20' and dr*(c[j]-ema[j])<0) or (exind=='don10' and ((dr==1 and c[j]<dl10[j]) or (dr==-1 and c[j]>dh10[j])))
                if (opp_exit and sig[j]==-dr) or ind:
                    rb=dr*(c[j]-e)/R1; b_open=False
                    if a_open: ra=dr*(c[j]-e)/R1; a_open=False
            if a_open and not b_open and exind!='none' and ((exind=='ema20' and dr*(c[j]-ema[j])<0) or (exind=='don10' and ((dr==1 and c[j]<dl10[j]) or (dr==-1 and c[j]>dh10[j])))): ra=dr*(c[j]-e)/R1; a_open=False
            nights+=1; j+=1
        if a_open: ra=dr*(c[min(j,n-1)]-e)/R1
        if b_open: rb=dr*(c[min(j,n-1)]-e)/R1
        notional_per_R=e/R1                       # nocional por posicion en unidades de R
        cost=(SPREAD_BP/1e4*notional_per_R)*2/2 + SWAP_Y/252*nights*notional_per_R   # 2 posiciones de medio riesgo -> coste en R total
        r=(ra+rb)/2-cost                         # cada posicion = 0,5 R
        trades.append((idx[i+1],idx[min(j,n-1)],dr,r))
        i=j+1 if j>i else i+1
    return trades
