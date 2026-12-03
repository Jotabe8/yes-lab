"""ORB US100/US500 en días NFP/IPC 8:30 (PREREGISTRO.md). Uso: python -m metodo.noticias_830.prueba"""
import glob
from pathlib import Path

import numpy as np
import pandas as pd

from metodo.embudo import t_agrupado

R = Path(__file__).resolve().parents[1]
D = R / "v9" / "datos"
I_RANGO, I_ENT, I_FIN = 150, 160, 539          # 9:30, 9:40, 15:59 (minuto desde 07:00 NY)


def cargar(sim):
    fe, xs = [], []
    for f in sorted(glob.glob(str(D / f"{sim}_*_m1.npz"))):
        z = np.load(f); fe.append(z["fechas"]); xs.append(z["x"])
    fe = np.concatenate(fe); x = np.concatenate(xs)
    _, i = np.unique(fe, return_index=True); fe, x = fe[i], x[i]
    di = pd.concat([pd.read_csv(f, index_col=0) for f in sorted(glob.glob(str(D / f"{sim}_*_diario.csv")))])
    di = di[~di.index.duplicated()].sort_index(); di = di[di.n > 300]
    tr = pd.concat([di.h - di.l, (di.h - di.c.shift()).abs(), (di.l - di.c.shift()).abs()], axis=1).max(axis=1)
    atr = tr.rolling(14).mean().shift(1); atr.index = atr.index.astype(str)
    return fe, x, atr.reindex(fe).values


def orb(fe, x, atr):
    out = []
    for d in range(len(fe)):
        a = atr[d]
        if not np.isfinite(a) or a <= 0: continue
        rg = x[d, I_RANGO:I_ENT]
        ok = np.isfinite(rg[:, 0])
        if ok.sum() < 7: continue
        rg = rg[ok]
        O, C, H, L = rg[0, 0], rg[-1, 3], np.nanmax(rg[:, 1]), np.nanmin(rg[:, 2])
        if H - L <= 0 or abs(C - O) < 0.1 * (H - L): continue
        lado = 1 if C > O else -1
        post = x[d, I_ENT:I_FIN + 1]; post = post[np.isfinite(post[:, 0])]
        if len(post) < 10: continue
        ent, dist = post[0, 0], 0.15 * a
        stop = ent - lado * dist; r = None
        for i in range(len(post)):
            o, h, l = post[i, 0], post[i, 1], post[i, 2]
            if lado == 1 and l <= stop: r = ((stop if i == 0 else min(stop, o)) - ent) / dist; break
            if lado == -1 and h >= stop: r = (ent - (stop if i == 0 else max(stop, o))) / dist; break
        if r is None: r = lado * (post[-1, 3] - ent) / dist
        p829, p929 = x[d, 89, 3], x[d, 149, 3]
        sorpresa = abs(p929 - p829) / a if np.isfinite(p829) and np.isfinite(p929) else np.nan
        out.append((fe[d], lado, r, ent, a, sorpresa))
    df = pd.DataFrame(out, columns=["fecha", "lado", "r", "px", "atr", "sorpresa"])
    df["fecha"] = pd.to_datetime(df.fecha)
    df["coste"] = 0.00007 * df.px / (0.15 * df.atr)
    df["n"] = df.r - df.coste
    return df


def tdif(a, b):
    """t de la diferencia de medias con error de clúster por semana en cada grupo."""
    def se(s):
        t = t_agrupado(s.n.to_numpy(), s.fecha.dt.to_period("W").astype(str).to_numpy())
        return abs(s.n.mean() / t) if t else np.nan
    return (a.n.mean() - b.n.mean()) / np.sqrt(se(a) ** 2 + se(b) ** 2)


def comparar(df, mask, nombre):
    a, b = df[mask], df[~mask]
    print(f"  {nombre}: {len(a)} ops neto {a.n.mean():+.3f} R vs resto {len(b)} ops {b.n.mean():+.3f} "
          f"→ dif {a.n.mean() - b.n.mean():+.3f} (t {tdif(a, b):+.2f})")
    return a.n.mean() - b.n.mean(), tdif(a, b)


ev = pd.read_csv(R / "v9" / "eventos.csv", parse_dates=["fecha"])
f830 = set(ev[ev.evento.isin(["NFP", "CPI"])].fecha)
ffomc = set(ev[ev.evento == "FOMC"].fecha)
fplac = {f + pd.Timedelta(days=7) for f in f830} - f830 - ffomc

base = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(R / "v14" / "base" / "US100_*.csv")))])
base["fecha"] = pd.to_datetime(base.fecha)

PER = {"2012-26": ("2012-01-01", "2026-12-31"), "2012-18": ("2012-01-01", "2018-12-31"),
       "2019-26": ("2019-01-01", "2026-12-31")}
for sim in ["US100", "US500"]:
    df = orb(*cargar(sim))
    df = df[df.fecha >= "2012-01-01"].reset_index(drop=True)
    print(f"\n===== {sim}: {len(df)} ops {df.fecha.min():%Y-%m-%d} → {df.fecha.max():%Y-%m-%d}, "
          f"neto medio {df.n.mean():+.3f} R, coste {df.coste.mean():.3f} R")
    if sim == "US100":
        m = df.merge(base[["fecha", "lado", "r"]], on="fecha", suffixes=("", "_b"))
        print(f"  Control réplica vs v14/base: {len(m)} días comunes, mismo lado {np.mean(m.lado == m.lado_b):.1%}, "
              f"corr R {np.corrcoef(m.r, m.r_b)[0, 1]:.3f}")
    for nom, (a, b) in PER.items():
        s = df[(df.fecha >= a) & (df.fecha <= b)].reset_index(drop=True)
        print(f" -- {nom}")
        comparar(s, s.fecha.isin(f830), "N1 NFP/IPC")
        if sim == "US100":
            comparar(s, s.fecha.isin(fplac), "Placebo +7 d")
            comparar(s, s.fecha.isin(ffomc), "N3 FOMC")
            if nom == "2012-26":
                e = s[s.fecha.isin(f830)].dropna(subset=["sorpresa"])
                comparar(e, e.sorpresa > e.sorpresa.median(), "N2 sorpresa grande (dentro de 8:30)")
                for ev_ in ["NFP", "CPI"]:
                    comparar(s, s.fecha.isin(set(ev[ev.evento == ev_].fecha)), f"   solo {ev_}")
                print("   por año (dif 8:30 − resto):", ", ".join(
                    f"{y}: {g[g.fecha.isin(f830)].n.mean() - g[~g.fecha.isin(f830)].n.mean():+.2f}"
                    for y, g in s.groupby(s.fecha.dt.year)))
    if sim == "US100":
        # informativo: con filtro p90 del EA (ATR% de ayer > p90 de 252 días previos, mínimo 120)
        xx = (df.atr / df.px).to_numpy(); pct = np.full(len(xx), np.nan)
        for i in range(len(xx)):
            p = xx[max(0, i - 252):i]
            if len(p) >= 120: pct[i] = 100 * (p < xx[i]).mean()
        f = df[pct <= 90]
        print(" -- Informativo con filtro p90 (2012-26)")
        comparar(f, f.fecha.isin(f830), "N1 NFP/IPC con filtro")
