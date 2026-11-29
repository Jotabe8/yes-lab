import pandas as pd, numpy as np, os
src=os.path.expandvars("$HOME/mnt/Documents/GER40.cash_202111220105_202605082249.csv")
out=[]
for i,ch in enumerate(pd.read_csv(src,sep="\t",usecols=[0,1,2,3],names=["d","t","bid","ask"],header=0,chunksize=3_000_000)):
    ch=ch.dropna(subset=["bid","ask"])
    ts=pd.to_datetime(ch.d+" "+ch.t.str[:8],format="%Y.%m.%d %H:%M:%S")
    ch=ch.set_index(ts.dt.floor("min"))
    g=ch.groupby(level=0).agg(open=("bid","first"),high=("bid","max"),low=("bid","min"),close=("bid","last"),sp=("ask","mean"),bm=("bid","mean"))
    g["spread"]=((g.sp-g.bm)*100).round().astype(int); out.append(g.drop(columns=["sp","bm"]))
    print(i,g.index[-1],flush=True)
m=pd.concat(out); m=m.groupby(level=0).agg(open=("open","first"),high=("high","max"),low=("low","min"),close=("close","last"),spread=("spread","mean"))
m.index.name="time"; m.to_csv("GER40_M1_FTMO.csv"); print("OK",len(m))
