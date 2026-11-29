"""Revisión de los 3 sistemas vivos con las puertas nuevas (PREREGISTRO.md). Uso: python -m metodo.revision_vivos.revisar"""
import glob
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

from metodo.embudo import embudo, t_agrupado
from metodo.hipotesis import monotonia, posterior

R = Path(__file__).resolve().parents[2]
BASE = R / "metodo" / "v14" / "base"
DZ = R / "datos_reversion_dz"
COSTE_PCT = {"GER40": 0.0052, "UK100": 0.0079, "JP225": 0.0157, "XAUUSD": 0.0110}
N = NormalDist()


def semanas(f):
    return pd.to_datetime(pd.Series(f)).dt.to_period("W").astype(str).to_numpy()


def t_mr(m):
    """Implicación de monotonía como t para el embudo: 0 si algún salto va en contra (J ≤ 0)."""
    return float(N.inv_cdf(1 - max(m["p"], 1e-4))) if m["J"] > 0 else 0.0


def base(sim):
    df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(BASE / f"{sim}_*.csv")))])
    df["fecha"] = pd.to_datetime(df.fecha)
    return df.drop_duplicates("fecha").sort_values("fecha").reset_index(drop=True)


# ---------- ORB US100 (v018: sin filtro de rango, con filtro vol p90) ----------
us = base("US100")
x = (us.atr / us.px).to_numpy()
pct = np.full(len(x), np.nan)
for i in range(len(x)):
    prev = x[max(0, i - 252):i]
    prev = prev[np.isfinite(prev)]
    if len(prev) >= 120 and np.isfinite(x[i]):
        pct[i] = 100.0 * (prev < x[i]).mean()
us["pct"] = pct
us = us[us.pct.notna() & (us.pct <= 90) & us.lado.notna() & us.r.notna()].copy()
us["coste_r"] = 0.00007 * us.px / (0.15 * us.atr)
us["n"] = us.r - us.coste_r

# ---------- ORB en juego V2 (4 mercados, todos los días para I1/I2) ----------
ej_all = pd.concat([base(s) for s in COSTE_PCT])
ej_all = ej_all[(ej_all.fecha >= "2012-03-01") & ej_all.lado.notna() & ej_all.r.notna()].copy()
ej_all["coste_r"] = ej_all.sim.map(COSTE_PCT) / 100 * ej_all.px / ej_all.dist
ej_all["n"] = ej_all.r - ej_all.coste_r
ej = ej_all[ej_all.rrango >= 1.5].copy()


# ---------- Reversión DZ (ES/NQ/YM) ----------
def carga(n):
    d = pd.read_csv(DZ / f"{n}.csv", parse_dates=["Date"]).set_index("Date").dropna()
    d = d[(d.High > d.Low) & (d.Close > 0)]
    tr = pd.concat([d.High - d.Low, (d.High - d.Close.shift()).abs(), (d.Low - d.Close.shift()).abs()], axis=1).max(axis=1)
    d["ATR"] = tr.rolling(20).mean()
    return d.dropna().loc["2003":"2026"]


def ops_rev(d, coste, ibs_max):
    H, L, C, A = (d[c].values for c in ("High", "Low", "Close", "ATR"))
    IBS = (C - L) / (H - L)
    out, i, n = [], 1, len(C)
    while i < n - 1:
        if not (IBS[i] < ibs_max and C[i] < C[i - 1]):
            i += 1
            continue
        j = i + 1
        while j < n - 1 and (j - i) < 5 and not C[j] > H[j - 1]:
            j += 1
        out.append((d.index[i], (C[j] - C[i]) / A[i], coste / A[i], IBS[i]))
        i = j + 1
    return pd.DataFrame(out, columns=["fecha", "r_bruto", "coste_r", "ibs"])


US = {"ES": ("GSPC", 0.66), "NQ": ("NDX", 0.9), "YM": ("DJI", 2.2)}
vix = pd.read_csv(DZ / "VIX.csv", parse_dates=["Date"]).set_index("Date").Close
rev = pd.concat([ops_rev(carga(n), c, 0.2).assign(m=k) for k, (n, c) in US.items()])
rev_ancho = pd.concat([ops_rev(carga(n), c, 0.5).assign(m=k) for k, (n, c) in US.items()])
for o in (rev, rev_ancho):
    o["n"] = o.r_bruto - o.coste_r
rev["vix"] = vix.reindex(rev.fecha).to_numpy()

# ---------- factores diarios ----------
ndx = pd.read_csv(DZ / "NDX.csv", parse_dates=["Date"]).set_index("Date").Close.pct_change().mul(100).rename("NDX")
dia = {"ORB US100": us.groupby("fecha").n.sum(), "ORB en juego": ej.groupby("fecha").n.sum(),
       "Reversión DZ": rev.groupby("fecha").n.sum()}


def factores(nombre):
    otros = {k: v for k, v in dia.items() if k != nombre}
    return pd.concat([ndx] + [v.rename(k) for k, v in otros.items()], axis=1).fillna(0.0)


# ---------- implicaciones ----------
imp = {}
m1 = monotonia(us.rrango, us.n, grupos=semanas(us.fecha), reps=1000)
m2 = monotonia(us.rvol, us.n, grupos=semanas(us.fecha), reps=1000)
imp["ORB US100"] = ({"I1 rrango MR": t_mr(m1), "I2 rvol MR": t_mr(m2)}, {"I1": m1, "I2": m2})

m3 = monotonia(ej_all.rrango, ej_all.n, grupos=semanas(ej_all.fecha), reps=1000)
juego, nada = ej_all[ej_all.rrango >= 1.5], ej_all[ej_all.rrango < 1.0]
dif = juego.n.mean() - nada.n.mean()
se = np.sqrt(juego.n.var() / len(juego) + nada.n.var() / len(nada))
imp["ORB en juego"] = ({"I1 rrango MR": t_mr(m3), "I2 en juego − tranquilos": dif / se},
                       {"I1": m3, "I2": f"en juego {juego.n.mean():+.3f} (n {len(juego)}) vs rrango<1 "
                                        f"{nada.n.mean():+.3f} (n {len(nada)}), dif {dif:+.3f} t {dif / se:.2f}"})

m5 = monotonia(rev_ancho.ibs, rev_ancho.n, grupos=semanas(rev_ancho.fecha), reps=1000, creciente=False)
rv = rev[rev.vix.notna()]
m6 = monotonia(rv.vix, rv.n, grupos=semanas(rv.fecha), reps=1000)
imp["Reversión DZ"] = ({"I1 IBS MR (decreciente)": t_mr(m5), "I2 VIX MR": t_mr(m6)}, {"I1": m5, "I2": m6})

SIS = {"ORB US100": (us, 50, "2023-05-01"), "ORB en juego": (ej, 10, "2024-03-01"),
       "Reversión DZ": (rev, 10, "2009-01-01")}

for nombre, (o, n_pr, fpub) in SIS.items():
    print(f"\n==================== {nombre} ====================")
    ops = o[["fecha", "coste_r"]].assign(r_bruto=o.n + o.coste_r).reset_index(drop=True)
    i_t, i_det = imp[nombre]
    for k, v in i_det.items():
        print(f"  {k}: {v}")
    res = embudo(ops, n_pr, "2023-01-01", implicaciones=i_t, fecha_publicacion=fpub,
                 factores=factores(nombre), origen="publicada",
                 rivales={"beta o deriva": True, "régimen único": True})
    print(res)
    t_tot = t_agrupado(o.n.to_numpy(), semanas(o.fecha))
    sin_mejor = o[o.fecha.dt.year != o.groupby(o.fecha.dt.year).n.sum().idxmax()]
    print(f"  t semana {t_tot:.2f}, posterior {posterior(t_tot, 'publicada'):.0%}; sin el mejor año "
          f"{sin_mejor.n.mean():+.3f} R t {t_agrupado(sin_mejor.n.to_numpy(), semanas(sin_mejor.fecha)):.2f}")
