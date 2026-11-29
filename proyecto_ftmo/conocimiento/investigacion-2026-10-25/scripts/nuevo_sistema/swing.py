# Familia D: pullback RSI(2) en tendencia (Connors), D1 FTMO. R con stop s*ATR. Coste 0,05R + swap aprox 0,01R/noche
import pandas as pd, numpy as np, glob, os, itertools, sys
F=glob.glob(os.path.expandvars("$HOME/mnt/MT5Data/MetaQuotes/Terminal/D0E*/MQL5/Files"))[0]
SRC={"US500":"Index/US500_D1.csv","US30":"Index/US30_D1.csv","UK100":"Index/UK100_D1.csv","US100":"Index/US100_D1.csv","XAUUSD":"Metals/XAUUSD_D1.csv"}
def load(s):
    d=pd.read_csv(f"{F}/{SRC[s]}"); d.index=pd.to_datetime(d.Date,format="%Y.%m.%d"); d=d[d.index.weekday<5]
    d=d.rename(columns=str.lower)[["open","high","low","close"]]
    pc=d.close.shift(); tr=np.maximum(d.high-d.low,np.maximum((d.high-pc).abs(),(d.low-pc).abs())); d["atr"]=tr.rolling(14).mean()
    g=d.close.diff(); up=g.clip(lower=0).ewm(alpha=1/2,adjust=False).mean(); dn=(-g.clip(upper=0)).ewm(alpha=1/2,adjust=False).mean()
    d["rsi"]=100-100/(1+up/dn); d["s200"]=d.close.rolling(200).mean(); d["s5"]=d.close.rolling(5).mean()
    return d
def sim(d,th=10,s=2.0,ex="sma5",maxd=10,both=False,fri=False):
    o,h,l,c=d.open.values,d.high.values,d.low.values,d.close.values; atr,rsi,s200,s5=d.atr.values,d.rsi.values,d.s200.values,d.s5.values
    dates=d.index; out=[]; i=201
    while i<len(d)-1:
        dr=0
        if c[i]>s200[i] and rsi[i]<th: dr=1
        elif both and c[i]<s200[i] and rsi[i]>100-th: dr=-1
        if not dr: i+=1; continue
        k=i+1; ent=o[k]; R=s*atr[i]; stop=ent-dr*R; px=None; j=k
        while j<len(d):
            if (dr==1 and l[j]<=stop) or (dr==-1 and h[j]>=stop):
                px=min(o[j],stop) if dr==1 and j>k else (max(o[j],stop) if j>k else stop); break
            done=(ex=="sma5" and ((dr==1 and c[j]>s5[j]) or (dr==-1 and c[j]<s5[j]))) or (ex=="rsi" and ((dr==1 and rsi[j]>70) or (dr==-1 and rsi[j]<30)))
            if done or j-k+1>=maxd or (fri and dates[j].weekday()==4): px=c[j]; break
            j+=1
        if px is None: break
        nights=j-k
        out.append((dates[k],dates[j],dr*(px-ent)/R-0.05-0.01*nights)); i=j+1
    return pd.DataFrame(out,columns=["ent","exit","R"])
def st(r):
    r=np.asarray(r); g=r[r>0].sum(); l=-r[r<0].sum(); eq=np.cumsum(r)
    return f"n={len(r)} PF={g/l:.2f} R/op={r.mean():+.3f} DD={(np.maximum.accumulate(eq)-eq).max():.1f}" if len(r) else "n=0"
if __name__=="__main__":
    grid=list(itertools.product([5,10],[1.5,2.5],["sma5","rsi"]))
    for s in SRC:
        d=load(s); both=(s=="XAUUSD"); rows=[]
        for th,sm,ex in grid:
            t=sim(d,th,sm,ex,both=both); i=t[t.ent<"2024-01-01"].R; o=t[t.ent>="2024-01-01"].R
            rows.append((th,sm,ex,len(i),round(i.mean(),3),len(o),round(o.mean(),3)))
        R=pd.DataFrame(rows,columns=["th","s","ex","isn","isR","oosn","oosR"])
        b=R.sort_values("isR").iloc[-1]
        print(f"{s:7s} {d.index[201].date()}→{d.index[-1].date()} | OOS>0 {(R.oosR>0).sum()}/8 | med IS {R.isR.median():+.3f} | med OOS {R.oosR.median():+.3f} | elegida IS th{b.th} s{b.s} {b.ex}: IS {b.isR:+.3f} ({b.isn}) OOS {b.oosR:+.3f} ({b.oosn})")
