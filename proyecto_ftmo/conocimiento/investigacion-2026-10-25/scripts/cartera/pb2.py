# Reconstruccion Python de PullbackTrend EA v2.00 (logica del .mq5 de Drive), en R por operacion
import pandas as pd, numpy as np, sys, os, glob
SRC=sys.argv[1]; FRI=sys.argv[2]=="1"; TRAIL_ALWAYS=sys.argv[3]=="1"; HC=float(sys.argv[4])
SYMS="EURUSD,GBPUSD,USDJPY,AUDUSD,USDCAD,NZDUSD,USDCHF,EURJPY,GBPJPY,AUDNZD,EURAUD,XAUUSD".split(",")
H=os.path.expandvars("$HOME/mnt")
def load(s):
    if SRC=="ftmo":
        f=glob.glob(f"{H}/MT5Data/MetaQuotes/Terminal/D0E*/MQL5/Files/{'Metals' if s=='XAUUSD' else 'Forex'}/{s}_D1.csv")[0]
    else:
        f=f"{H}/Documents/Claude/Projects/NNFX algo FTMO challenge/data/dukascopy/{s}_D1.csv"
    d=pd.read_csv(f); d["Date"]=pd.to_datetime(d.Date,format="%Y.%m.%d")
    d=d[d.Date.dt.weekday<5].set_index("Date")[["Open","High","Low","Close"]]
    d.columns=list("ohlc"); return d
def wilder(x,n): return x.ewm(alpha=1/n,adjust=False).mean()
def ind(d):
    pc=d.c.shift(); tr=pd.concat([d.h-d.l,(d.h-pc).abs(),(d.l-pc).abs()],axis=1).max(axis=1)
    d["atr"]=wilder(tr,14); d["atr22"]=wilder(tr,22)
    up=d.h.diff(); dn=-d.l.diff()
    pdm=np.where((up>dn)&(up>0),up,0.); mdm=np.where((dn>up)&(dn>0),dn,0.)
    pdi=100*wilder(pd.Series(pdm,d.index),14)/d.atr; mdi=100*wilder(pd.Series(mdm,d.index),14)/d.atr
    d["adx"]=wilder(100*(pdi-mdi).abs()/(pdi+mdi),14)
    d["ema"]=d.c.ewm(span=20,adjust=False).mean(); d["s50"]=d.c.rolling(50).mean(); d["s200"]=d.c.rolling(200).mean()
    g=d.c.diff(); d["rsi"]=100-100/(1+wilder(g.clip(lower=0),14)/wilder(-g.clip(upper=0),14))
    d["hh"]=d.h.rolling(22).max(); d["ll"]=d.l.rolling(22).min()
    return d
D={s:ind(load(s)) for s in SYMS}
cal=sorted(set().union(*[set(d.index) for d in D.values()]))
ret=pd.DataFrame({s:D[s].c.pct_change() for s in SYMS})
def signal(d,i):
    r=d.iloc[i]
    if not(r.adx>28): return 0
    up=r.c>r.s50>r.s200; dn=r.c<r.s50<r.s200
    if not(up or dn): return 0
    w=d.iloc[i-7:i]  # 7 velas anteriores a la de senal
    if up and not((w.l<=w.ema)|(w.rsi<=40)).any(): return 0
    if dn and not((w.h>=w.ema)|(w.rsi>=60)).any(): return 0
    p=d.iloc[i-1]
    if up and p.l<=p.ema*1.001 and r.c>r.ema: return 1
    if dn and p.h>=p.ema*0.999 and r.c<r.ema: return -1
    return 0
pos={}; trades=[]
for t,day in enumerate(cal):
    # 1) gestionar abiertas en este dia (entrada ya hecha a la apertura)
    for s in list(pos):
        d=D[s]
        if day not in d.index: continue
        p=pos[s]; b=d.loc[day]; dr=p["dir"]
        stop=p["sl"]
        hit=(b.l<=stop) if dr==1 else (b.h>=stop)
        if hit:
            px=min(b.o,stop) if dr==1 else max(b.o,stop)
            trades.append((p["sym"],p["ent_d"],day,dr*(px-p["ent"])/p["R"],p["w"])); del pos[s]; continue
        if FRI and day.weekday()==4:   # cierre de viernes
            trades.append((s,p["ent_d"],day,dr*(b.c-p["ent"])/p["R"],p["w"])); del pos[s]; continue
        # time stop (al cierre si >=10 dias y <0.5R)
        if (day-p["ent_d"]).days>=10 and dr*(b.c-p["ent"])/p["R"]<0.5:
            trades.append((s,p["ent_d"],day,dr*(b.c-p["ent"])/p["R"],p["w"])); del pos[s]; continue
        # chandelier para el dia siguiente
        ns=(b.hh-3*b.atr22) if dr==1 else (b.ll+3*b.atr22)
        inprof=dr*(b.c-p["ent"])>0
        if (TRAIL_ALWAYS or inprof) and (dr==1 and ns>p["sl"]) or (TRAIL_ALWAYS or inprof) and (dr==-1 and ns<p["sl"]): p["sl"]=ns
    # 2) senales al cierre de 'day' -> entrada a la apertura del siguiente dia del simbolo
    for s in SYMS:
        d=D[s]
        if s in pos or len(pos)>=3 or day not in d.index: continue
        i=d.index.get_loc(day)
        if i<210 or i+1>=len(d) or day.weekday()==4: continue
        sg=signal(d,i)
        if not sg: continue
        w=1.0
        for o in pos:
            c=ret[[s,o]].loc[:day].tail(60).corr().iloc[0,1]
            if abs(c)>0.7: w=0.5
        if sum(p["w"] for p in pos.values())*0.3+w*0.3>1.0+1e-9: continue
        nd=d.index[i+1]; R=1.5*d.iloc[i].atr; ent=d.iloc[i+1].o
        pos[s]=dict(sym=s,dir=sg,ent=ent,ent_d=nd,R=R,sl=ent-sg*R,w=w)
        # el dia de entrada tambien puede tocar stop: se gestiona en el bucle del dia nd
T=pd.DataFrame(trades,columns=["sym","ent","exit","R","w"]).sort_values("exit")
T.to_csv(f"pb_trades_{SRC}_{int(FRI)}{int(TRAIL_ALWAYS)}.csv",index=False)
T["Rn"]=(T.R-HC)
def st(x):
    g=x[x>0].sum(); l=-x[x<0].sum(); eq=x.cumsum(); return f"n={len(x)} WR={round((x>0).mean()*100,1)} PF={round(g/l,2) if l else 0} avgR={round(x.mean(),3)} sumR={round(x.sum(),1)} DD_R={round((eq.cummax()-eq).max(),1)}"
print("FUENTE",SRC,"viernes",FRI,"trail_siempre",TRAIL_ALWAYS,"coste",HC)
print("TOTAL",st(T.Rn))
print("  2019-25 OOS",st(T.Rn[(T.exit.dt.year>=2019)&(T.exit.dt.year<=2025)]),"| 2021-26",st(T.Rn[T.exit.dt.year>=2021]))
