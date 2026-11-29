# Trend following multiactivo (time-series momentum), reglas de la literatura, sin optimizar.
#  A "estandar" (Hurst-Ooi-Pedersen): media de signos de retornos 1, 3 y 12 meses.
#  B "rapida": media de signos de retornos 20 y 60 dias.
# Rebalanceo semanal al cierre del viernes. Tamano por volatilidad; cartera escalada a una vol objetivo (10 % anual base;
# los demas niveles escalan linealmente). Costes: medio spread por rotacion + financiacion (swap) anual sobre nocional bruto.
import pandas as pd, numpy as np, glob, os, sys
H=os.path.expandvars("$HOME/mnt")
D1=f"{H}/Documents/Claude/Projects/Prop Firm Challenges/data/D1"
CLS={"LIGHTCMDUSD":"ene","BRENTCMDUSD":"ene","GASCMDUSD":"ene","XAGUSD":"met","XAUUSD":"met","COPPERCMDUSD":"met",
     "DEUIDXEUR":"idx","JPNIDXJPY":"idx","EUSIDXEUR":"idx","FRAIDXEUR":"idx","GBRIDXGBP":"idx","AUSIDXAUD":"idx","HKGIDXHKD":"idx",
     "USA500IDXUSD":"idx","USA30IDXUSD":"idx","USATECHIDXUSD":"idx","USSC2000IDXUSD":"idx","BTCUSD":"cry","ETHUSD":"cry",
     "SOYBEANCMDUSX":"agr","WHEATCMDUSX":"agr","SUGARCMDUSD":"agr","COCOACMDUSD":"agr","COFFEECMDUSX":"agr","COTTONCMDUSX":"agr",
     "EURUSD":"fx","GBPUSD":"fx","USDJPY":"fx","AUDUSD":"fx","USDCAD":"fx","USDCHF":"fx","NZDUSD":"fx"}
HS={"fx":1.0,"idx":1.5,"met":2.5,"ene":4.0,"agr":8.0,"cry":10.0}      # medio spread en pb por operacion
SWAP={"fx":0.02,"idx":0.03,"met":0.03,"ene":0.03,"agr":0.03,"cry":0.10}   # financiacion anual sobre nocional
def load():
    P={}; O={}
    if os.path.isdir(D1):
        for f in glob.glob(f"{D1}/*.csv"):
            s=os.path.basename(f)[:-4]
            if s not in CLS: continue
            d=pd.read_csv(f,parse_dates=["date"]).set_index("date"); d=d[d.index.weekday<5]
            P[s]=d.close; O[s]=d.open
    if True:   # completar con lo que hay en el PC (FX Yahoo, indices FTMO) si falta en D1
        y=f"{H}/Documents/Claude/Projects/NNFX algo FTMO challenge/data/dukascopy"
        for s in ["EURUSD","GBPUSD","USDJPY","AUDUSD","USDCAD","USDCHF","NZDUSD"]:
            if s in P: continue
            d=pd.read_csv(f"{y}/{s}_D1.csv"); d.index=pd.to_datetime(d.Date,format="%Y.%m.%d"); d=d[d.index.weekday<5]; P[s]=d.Close; O[s]=d.Open
        F=glob.glob(f"{H}/MT5Data/MetaQuotes/Terminal/D0E*/MQL5/Files/Index")[0]
        for s,k in [("US500","USA500IDXUSD"),("US30","USA30IDXUSD"),("US100","USATECHIDXUSD"),("UK100","GBRIDXGBP")]:
            if k in P: continue
            d=pd.read_csv(f"{F}/{s}_D1.csv"); d.index=pd.to_datetime(d.Date,format="%Y.%m.%d"); d=d[d.index.weekday<5]; P[k]=d.Close; O[k]=d.Open
    P=pd.DataFrame(P).sort_index(); O=pd.DataFrame(O).reindex(P.index)
    return P,O
def backtest(P,O,rule="A",tv=0.10,weekend_flat=False,lev_cap=8.0):
    R=P.pct_change(fill_method=None)
    look={"A":[21,63,252],"B":[20,60]}[rule]
    S=sum(np.sign(P/P.shift(L)-1) for L in look)/len(look)
    vol=R.rolling(60,min_periods=40).std()*np.sqrt(252)
    fri=P.index.to_series().dt.weekday.values==4
    last_of_week=pd.Series(P.index,index=P.index).groupby(P.index.to_period("W")).transform("max")==P.index
    W=pd.DataFrame(0.0,index=P.index,columns=P.columns); w=pd.Series(0.0,index=P.columns)
    for i,t in enumerate(P.index):
        if i>=260 and last_of_week.iloc[i]:
            s=S.iloc[i]; v=vol.iloc[i]; ok=s.notna()&v.notna()&(v>0)
            raw=(s[ok]/v[ok]); raw=raw/ max(ok.sum(),1)
            cov=R.iloc[max(0,i-120):i+1][raw.index].cov()*252
            pv=np.sqrt(max(float(raw@cov@raw),1e-12))
            k=tv/pv; w=pd.Series(0.0,index=P.columns); w[raw.index]=raw*k
            g=w.abs().sum()
            if g>lev_cap: w*=lev_cap/g
        W.iloc[i]=w
    Wp=W.shift(1).fillna(0)                                  # peso vigente durante el dia t
    ret=(Wp*R.fillna(0)).sum(axis=1)
    if weekend_flat:   # lunes: solo de apertura a cierre; reentrada paga spread otra vez
        mon=P.index.weekday==0
        rmon=(P/O-1).fillna(0)
        ret[mon]=(Wp[mon]*rmon[mon]).sum(axis=1)
    hs=pd.Series({c:HS[CLS[c]] for c in P.columns})/1e4; sw=pd.Series({c:SWAP[CLS[c]] for c in P.columns})/252
    turn=(W-W.shift(1).fillna(0)).abs()
    cost=(turn*hs).sum(axis=1)+(Wp.abs()*sw).sum(axis=1)
    if weekend_flat:
        cost=cost+((Wp.abs()*hs*2).sum(axis=1)*(P.index.weekday==0))
    net=(ret-cost)[P.index>=P.index[260]]
    return net,Wp
def stats(x,name=""):
    eq=(1+x).cumprod(); dd=(eq/eq.cummax()-1).min()
    yrs=len(x)/252; cagr=eq.iloc[-1]**(1/yrs)-1
    sh=x.mean()/x.std()*np.sqrt(252)
    print(f"{name}: {x.index.min().date()}→{x.index.max().date()} | CAGR {cagr*100:+.1f}% | vol {x.std()*np.sqrt(252)*100:.1f}% | Sharpe {sh:.2f} | maxDD {dd*100:.1f}% | peor dia {x.min()*100:.2f}%")
    print("   años:"," ".join(f"{y}:{((1+g).prod()-1)*100:+.0f}%" for y,g in x.groupby(x.index.year)))
    return sh
if __name__=="__main__":
    P,O=load(); print("Universo:",len(P.columns),"mercados",list(P.columns))
    for rule in ["A","B"]:
        for wf in [False,True]:
            net,_=backtest(P,O,rule,0.10,wf); stats(net,f"Regla {rule} {'cierra fines de semana' if wf else 'mantiene fines de semana'} @vol10%")
            net.to_csv(f"tsmom_{rule}_{'wf' if wf else 'hold'}.csv")
