"""v22 rollover (29-11-2026). Comprobación rápida en XAUUSD H1 bid/ask Dukascopy 2012-26:
(1) horquilla por hora de NY (coste de cruzar el rollover de las 17:00 NY);
(2) ¿hay algo en el precio medio alrededor de la pausa diaria? Rendimiento medio de la hora previa
a la pausa (16:00 NY), de la primera tras reabrir (18:00 NY) y reversión de la primera hora contra
el movimiento de 9:30-16:00 NY... todo en pb del precio y en unidades de la horquilla normal."""
import numpy as np, pandas as pd
def lee(l):
    d = pd.read_csv(f"datos_oro/xauusd-h1-{l}-2012-01-01-2026-11-13.csv.gz")
    d.index = pd.DatetimeIndex(pd.to_datetime(d.timestamp, unit="ms", utc=True)).tz_convert("America/New_York")
    return d[["open", "close", "high", "low"]]
b, a = lee("bid"), lee("ask")
m = (b + a) / 2
s = (a.open - b.open) / m.open * 1e4            # horquilla a la apertura de la hora, pb
vivo = b.high != b.low                            # quita horas planas (cerrado)
h = m.index.hour
print("Horquilla XAUUSD por hora NY (pb del precio, mediana / p90), 2012-26 y 2023-26")
for hr in [14, 15, 16, 17, 18, 19, 20]:
    k = (h == hr) & vivo
    k2 = k & (m.index.year >= 2023)
    print(f"  {hr:02d}:00  {s[k].median():5.2f} / {s[k].quantile(.9):5.2f}   2023-26 {s[k2].median():5.2f} / {s[k2].quantile(.9):5.2f}  n={k.sum()}")
norm = s[(h >= 9) & (h <= 11) & vivo].median()
print(f"Horquilla normal 9-11 NY: {norm:.2f} pb")
r = (m.close / m.open - 1) * 1e4
def t(x): x = x.dropna(); return x.mean() / x.std(ddof=1) * np.sqrt(len(x))
print("\nRendimiento medio del precio medio (pb) y t:")
for hr in [15, 16, 18, 19]:
    x = r[(h == hr) & vivo]
    print(f"  hora {hr:02d}:00 NY  media {x.mean():+.2f} pb  t {t(x):+.2f}  n={len(x)}   (horquilla de entrada {s[(h==hr)&vivo].median():.2f})")
# reversión: primera hora tras reabrir (18:00) contra el movimiento de la sesión 9:00-17:00
dia = m.index.date
ses = m[(h >= 9) & (h < 17)].groupby(m[(h >= 9) & (h < 17)].index.date).agg(o=("open", "first"), c=("close", "last"))
mov = np.sign(ses.c - ses.o)
x18 = r[(h == 18) & vivo]
x18.index = x18.index.date
j = pd.concat([mov.rename("mov"), x18.rename("r18")], axis=1).dropna()
rv = -j.mov * j.r18
print(f"\nReversión 18:00 contra la sesión: {rv.mean():+.2f} pb t {t(rv):+.2f} n={len(rv)}; 2023-26 {rv[pd.to_datetime(rv.index).year>=2023].mean():+.2f} pb")
print(f"Coste de ida y vuelta a las 18:00 ≈ {s[(h==18)&vivo].median():.2f} pb vs bruto |{rv.mean():.2f}|")
