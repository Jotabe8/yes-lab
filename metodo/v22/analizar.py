"""Análisis preregistrado v22 (PREREGISTRO.md). Uso: python metodo/v22/analizar.py > metodo/v22/salida.txt"""
import glob, os
import numpy as np, pandas as pd

D = os.path.dirname(__file__)
COSTE = {"GER40": 0.0052, "UK100": 0.0079, "JP225": 0.0157, "US100": 0.0049, "US500": 0.0049}
CARTERA = ["GER40", "UK100", "JP225"]

def t_sem(x, fechas):
    s = pd.Series(np.asarray(x, float), index=pd.DatetimeIndex(fechas)).dropna()
    w = s.groupby(s.index.to_period("W")).sum()
    return w.mean() / (w.std(ddof=1) / np.sqrt(len(w))) if len(w) > 2 else np.nan

df = pd.concat([pd.read_csv(f) for f in glob.glob(f"{D}/datos/*.csv")])
df["fecha"] = pd.to_datetime(df.fecha)
df = df[df.r.notna()].sort_values(["sim", "fecha"]).copy()
c = df.sim.map(COSTE) / 100
df["c"] = c * df.px / df.dist
df["n"], df["n2"], df["ns"] = df.r - df.c, df.r - 2 * df.c, df.r_sigue - df.c
df["cp"] = c * df.px_p / df.dist
# V2: tercil superior de |ROD| normalizado, corte solo con días anteriores
df["z"] = df.rod.abs() / (df.atr / df.px)  # ATR en % del precio
df["corte"] = df.groupby("sim").z.transform(lambda s: s.expanding(120).quantile(2 / 3).shift(1))
df["v2"] = df.z >= df.corte

def linea(nom, x):
    if len(x) < 3: print(f"{nom:30s} n {len(x)}"); return
    print(f"{nom:30s} n {len(x):5d} | bruto {x.r.mean():+.4f} | coste {x.c.mean():.4f} | neto {x.n.mean():+.4f} "
          f"(t sem {t_sem(x.n, x.fecha):5.2f}) | x2 {x.n2.mean():+.4f} | sigue {x.ns.mean():+.4f} | σ {x.r.std():.2f}")

v018 = pd.read_csv(f"{D}/serie_v018_be.csv", parse_dates=["d"]).set_index("d").R

def evaluar(nom, sel, liston):
    print(f"\n===== {nom} (listón t {liston}) =====")
    x = df[sel & df.sim.isin(CARTERA)]
    linea("CARTERA", x)
    for s in CARTERA + ["US100", "US500"]:
        linea(f"  {s}{' (informativo)' if s not in CARTERA else ''}", df[sel & (df.sim == s)])
    m2, oos = x[x.fecha >= "2019-07-01"], x[x.fecha >= "2023-01-01"]
    linea("  2.ª mitad 2019-07+", m2); linea("  2023-2026", oos)
    print("  Por año neto:", x.groupby(x.fecha.dt.year).n.mean().round(3).to_dict())
    pl = df[df.sim.isin(CARTERA) & df.r_p.notna()]
    pl = pl[pl.index.isin(x.index)] if nom.startswith("V2") else pl
    bp = pl.r_p.mean()
    dia = x.groupby("fecha").n.sum()
    j = pd.concat([dia, v018], axis=1, sort=True).fillna(0)
    j = j[j.index >= max(v018.index.min(), dia.index.min())]
    corr = j.corr().iloc[0, 1]
    pos = sum(df[sel & (df.sim == s)].n.mean() > 0 for s in CARTERA)
    crit = {"1 t neto": t_sem(x.n, x.fecha) >= liston,
            "2 2.ª mitad y 2023-26 > 0": m2.n.mean() > 0 and oos.n.mean() > 0,
            "3 costes x2 > 0": x.n2.mean() > 0,
            f"4 placebo hora (bruto {bp:+.4f} < mitad de {x.r.mean():+.4f})": bp < x.r.mean() / 2 and x.r.mean() > 0,
            "5 seguir < 0": x.ns.mean() < 0,
            f"6 mercados > 0 ({pos}/3)": pos >= 2,
            f"7 corr v018 ({corr:+.3f}) < 0,3": corr < 0.3}
    for k, v in crit.items(): print(f"  [{'OK' if v else 'NO'}] {k}")
    print(f"  VEREDICTO {nom}: {'PASA' if all(crit.values()) else 'NO PASA'}")

print("Datos:", df.groupby("sim").fecha.agg(["min", "max", "count"]).to_string())
evaluar("V1 todos los días", df.r.notna(), 2.64)
evaluar("V2 tercil alto |ROD|", df.v2.fillna(False), 2.81)
