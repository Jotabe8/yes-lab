# Barras de 30 min (hora servidor FTMO) con spread medio, para el buscador de reglas
import pandas as pd, numpy as np, os, sys
D="../data"; OUT="bars30"; os.makedirs(OUT,exist_ok=True)
def m1(inst):
    if inst=="US100":
        a=pd.read_csv(f"{D}/US100_M1_DUKA_2018_2022.csv",parse_dates=["time"]); a["spread"]=a.spread*0.01
        b=pd.read_csv(f"{D}/US100_cash_M1_FTMO.csv",parse_dates=["time"]); b["spread"]=b.spread*0.01
        cut=pd.Timestamp("2021-10-01"); m=pd.concat([a[a.time<cut],b[b.time>=cut]])
    elif inst=="GER40":
        m=pd.read_pickle(os.path.expandvars("$HOME/work/ger/GER40_M1.pkl")); m.index.name="time"; m=m.reset_index(); m["spread"]=m.spread*0.01
    else:
        m=pd.read_csv(f"{D}/{inst}_M1_DUKA.csv",parse_dates=["time"])
    return m.set_index("time")[["open","high","low","close","spread"]]
for inst in sys.argv[1:]:
    m=m1(inst)
    b=m.resample("30min").agg({"open":"first","high":"max","low":"min","close":"last","spread":"mean"}).dropna()
    b.to_pickle(f"{OUT}/{inst}.pkl"); print(inst,len(b),b.index.min(),b.index.max())
