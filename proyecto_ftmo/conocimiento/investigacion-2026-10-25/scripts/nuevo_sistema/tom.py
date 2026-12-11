# Turn-of-the-month (Xu & McConnell 2008): comprar al cierre del penultimo dia habil del mes, vender al cierre del 3er dia habil del mes siguiente.
import pandas as pd,numpy as np,glob,os
F=glob.glob(os.path.expandvars("$HOME/mnt/MT5Data/MetaQuotes/Terminal/D0E*/MQL5/Files/Index"))[0]
COST={"US500":0.02,"US30":0.02,"US100":0.02,"UK100":0.03}   # % ida y vuelta (spread) + swap aprox 0,01%/noche se suma abajo
t=lambda x: x.mean()/x.std()*np.sqrt(len(x))
for s in COST:
    d=pd.read_csv(f"{F}/{s}_D1.csv"); d.index=pd.to_datetime(d.Date,format="%Y.%m.%d"); d=d[d.index.weekday<5].Close
    ym=d.index.to_period("M"); rows=[]
    months=sorted(set(ym))
    for a,b in zip(months[:-1],months[1:]):
        da=d[ym==a]; db=d[ym==b]
        if len(da)<3 or len(db)<3: continue
        ent_d=da.index[-2]; ex_d=db.index[2]; nights=(ex_d-ent_d).days
        r=(db.iloc[2]/da.iloc[-2]-1)*100-COST[s]-0.01*nights
        rows.append((ent_d,r))
    T=pd.DataFrame(rows,columns=["d","r"]).set_index("d").r
    base=(d.pct_change(4).dropna()*100).mean()
    print(f"{s}: {T.index.min().date()}→{T.index.max().date()} | {len(T)} meses | neto {T.mean():+.3f}% por operación (t={t(T):.1f}) | acierto {(T>0).mean()*100:.0f}% | 4 días cualquiera {base:+.3f}% | hasta 2023 {T[T.index<'2024'].mean():+.3f}% / 2024-26 {T[T.index>='2024'].mean():+.3f}%")
