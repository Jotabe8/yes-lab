# Momentum de cierre (Gao et al. 2018; Baltussen et al. 2021): senal = retorno desde el cierre anterior
# hasta 30 min antes del cierre; se opera en esa direccion la ultima media hora y se cierra al cierre. Sin parametros.
import pandas as pd, numpy as np, sys, os
def load(inst):
    if inst=="US100":
        a=pd.read_csv("../data/US100_M1_DUKA_2018_2022.csv",parse_dates=["time"]); a["spread"]=a.spread*0.01
        b=pd.read_csv("../data/US100_cash_M1_FTMO.csv",parse_dates=["time"]); b["spread"]=b.spread*0.01
        a=a[a.time<b.time[b.time>="2021-10-01"].min()]; b=b[b.time>="2021-10-01"]
        m=pd.concat([a,b]); tz="America/New_York"; close=16*60
    elif inst=="GER40":
        m=pd.read_pickle(os.path.expandvars("$HOME/work/ger/GER40_M1.pkl")); m.index.name="time"; m=m.reset_index(); m["spread"]=m.spread*0.01; tz="Europe/Berlin"; close=17*60+30
    else:
        m=pd.read_csv(f"../data/{inst}_M1_DUKA.csv",parse_dates=["time"]); tz="America/New_York"; close=13*60+30
    m=m.set_index("time")[["open","close","spread"]]
    loc=(m.index-pd.Timedelta(hours=7)).tz_localize("America/New_York",ambiguous="NaT",nonexistent="NaT").tz_convert(tz)
    m["lm"]=loc.hour*60+loc.minute; m["ld"]=loc.normalize().tz_localize(None)
    return m,close
def test(inst):
    m,cl=load(inst)
    s=m[(m.lm>=cl-30)&(m.lm<cl)]
    g=s.groupby("ld").agg(o=("open","first"),c=("close","last"),sp=("spread","first"),f=("lm","first"),n=("lm","size"))
    g=g[(g.f==cl-30)&(g.n>=25)]
    pc=m[m.lm<cl].groupby("ld").close.last()       # cierre de cada dia (ultima vela antes del cierre)
    g["prev"]=pc.shift(1).reindex(g.index)
    g=g.dropna(); sig=np.sign(g.o-g.prev)
    gross=sig*(g.c-g.o)/g.o*1e4; net=gross-g.sp/g.o*1e4
    df=pd.DataFrame({"sig":sig,"gross":gross,"net":net}); df=df[df.sig!=0]
    t=lambda x: x.mean()/x.std()*np.sqrt(len(x))
    print(f"\n{inst}: {df.index.min().date()}→{df.index.max().date()} | dias {len(df)} | bruto {df.gross.mean():+.2f} pb/dia (t={t(df.gross):.1f}) | neto {df.net.mean():+.2f} pb (t={t(df.net):.1f}) | acierto {(df.net>0).mean()*100:.0f}% | spread medio {(df.gross-df.net).mean():.2f} pb")
    print("  por año (neto pb):"," ".join(f"{y}:{x.net.mean():+.1f}" for y,x in df.groupby(df.index.year)))
    i=df[df.index<"2024"]; o=df[df.index>="2024"]
    print(f"  hasta 2023 {i.net.mean():+.2f} pb (t={t(i.net):.1f}) | 2024-26 {o.net.mean():+.2f} pb (t={t(o.net):.1f})")
    df.to_csv(f"closing_mom_{inst}.csv")
for inst in sys.argv[1:]: test(inst)
