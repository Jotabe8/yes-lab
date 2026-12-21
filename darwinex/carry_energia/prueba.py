"""Carry de curva en gasóleo y RBOB, y momentum de la base (PREREGISTRO.md).

Uso: python -m darwinex.carry_energia.prueba
"""
import os

import numpy as np
import pandas as pd


D = os.path.join(os.path.dirname(__file__), "..", "..", "datos_roll")


# Utilidades copiadas sin cambios de darwinex/carry_curva/prueba.py (PR #87, aún fuera de main).
def serie(s):
    d = pd.read_csv(os.path.join(D, s + ".csv"), parse_dates=["Date"])
    return pd.Series(pd.to_numeric(d[s], errors="coerce").values, d.Date).dropna().sort_index()


def t(x):
    x = pd.Series(x).dropna()
    return x.mean() / x.std(ddof=1) * np.sqrt(len(x)) if len(x) > 2 else np.nan


def sharpe(x):
    x = pd.Series(x).dropna()
    return x.mean() / x.std(ddof=1) * np.sqrt(12)


def mensual(r):
    return (1 + r).groupby(r.index.to_period("M")).prod() - 1


def regla(rm, s, coste, lag=1, solo_largo=False):
    pos = np.sign(s).shift(lag)
    if solo_largo:
        pos = pos.clip(lower=0)
    out = (pos * rm - pos.abs() * coste / 1e4).dropna()
    return out[pos.reindex(out.index).notna()]


def vencimientos_wti(dias):
    """Último día de cotización de cada contrato WTI según la regla de CME, sobre los días hábiles de la serie."""
    out = []
    dias = pd.DatetimeIndex(dias)
    for per in pd.period_range(dias[0].to_period("M"), dias[-1].to_period("M"), freq="M"):
        previos = dias[dias <= pd.Timestamp(per.year, per.month, 25)]
        if len(previos) < 5:
            continue
        out.append(dias[dias.get_loc(previos[-1]) - 3])
    return set(out)


def primer_habil(idx):
    s = idx.to_series()
    return pd.DatetimeIndex(s.groupby(s.dt.to_period("M")).first().values)


def empalme(a, b):
    """Serie a y, desde el primer día sin dato de a, la serie b. Devuelve la serie y el día del empalme."""
    if b is None or a.index[-1] >= b.index[-1]:
        return a, None
    resto = b.loc[b.index > a.index[-1]]
    return pd.concat([a, resto]), (resto.index[0] if len(resto) else None)


def curva(pref, alt=None):
    cs, cortes = [], set()
    for i in (1, 2, 3):
        a = serie(f"{pref}{i}")
        b = serie(f"{alt}{i}") if alt else None
        c, d = empalme(a, b)
        cs.append(c)
        if d is not None:
            cortes.add(d)
    df = pd.concat([c.rename(f"c{i}") for i, c in enumerate(cs, 1)], axis=1, sort=True)
    return df, cortes


def retornos(df, cambio_fn, cortes=()):
    """r1 y r2 con roll según la regla de la bolsa; el día de empalme cuenta 0."""
    d = df[["c1", "c2", "c3"]].dropna(subset=["c1", "c2"])
    d = d[(d.c1 > 0) & (d.c2 > 0)]
    cambio = pd.Series(d.index.isin(cambio_fn(d.index)), d.index)
    r1 = d.c1 / d.c1.shift(1) - 1
    r1[cambio] = (d.c1 / d.c2.shift(1) - 1)[cambio]
    r2 = d.c2 / d.c2.shift(1) - 1
    r2[cambio] = (d.c1 / d.c2.shift(1) - 1)[cambio]
    for c in cortes:
        r1[r1.index == c] = 0.0
        r2[r2.index == c] = 0.0
    # Comprobación de la fecha de cambio: el día de cambio, ΔC1 − ΔC2 debe valer la diferencia de spreads del día
    # anterior, (C2 − C1) − (C3 − C2); pendiente de esa regresión ≈ 1 si la regla es buena, ≈ 0 si no. (La medida
    # del preregistro, |C1 − C2 previo| < |C1 − C1 previo|, no sirve en el gasóleo: su spread es de céntimos.)
    x = d.c1.diff() - d.c2.diff()
    z = ((d.c2 - d.c1) - (d.c3 - d.c2)).shift(1)
    ok = cambio & x.notna() & z.notna()
    coh = np.polyfit(z[ok], x[ok], 1)[0]
    return r1.dropna(), r2.dropna(), coh, int(cambio.sum())


def pendiente(df):
    d = df.dropna(subset=["c1", "c3"])
    d = d[(d.c1 > 0) & (d.c3 > 0)]
    return np.log(d.c1 / d.c3).groupby(d.index.to_period("M")).last()


def fila(n, y):
    y = pd.Series(y).dropna()
    return f"  {n:<40} n={len(y):3d}  media {y.mean()*1e4:+6.0f} pb/mes  Sharpe {sharpe(y):+5.2f}  t {t(y):+5.2f}"


def carry(nombre, df, cambio_fn, cortes, ini, fin="2024-03", principal=True):
    r1, r2, coh, nc = retornos(df, cambio_fn, cortes)
    rm = mensual(r2)
    s = pendiente(df).reindex(rm.index)
    x = regla(rm, s, 6.0).loc[ini:fin]
    x2 = regla(rm, s, 12.0).loc[ini:fin]
    larg = (rm - 6e-4).loc[x.index]
    cad = regla(rm, s, 6.0, lag=6).reindex(x.index).dropna()
    mitad = x.index[len(x) // 2]
    o = [f"{nombre}: cambios {nc}, pendiente de comprobación del cambio {coh:.2f} (≈1 bien), meses en backwardation "
         f"{(s.loc[ini:fin] > 0).mean():.0%}, empalmes {sorted(str(c.date()) for c in cortes)}",
         fila(f"Principal {x.index[0]} a {x.index[-1]}", x), fila("  1.ª mitad", x.loc[:mitad]),
         fila("  2.ª mitad", x.loc[mitad:]), fila("  2005-2024", x.loc["2005":]), fila("  Antes de 2005", x.loc[:"2004"]),
         fila("  Costes x2", x2), fila("Placebo a: siempre largo v2", larg), fila("Placebo b: señal de hace 6 meses", cad),
         fila("Informativo: solo largo en backwardation", regla(rm, s, 6.0, solo_largo=True).loc[ini:fin])]
    mes = x.groupby(x.index.month).mean() * 1e4
    o.append("  Por mes del año (pb): " + " ".join(f"{k}:{v:+.0f}" for k, v in mes.items()))
    o.append(f"  Peor mes {x.min()*1e4:+.0f} pb ({x.idxmin()}); mejor {x.max()*1e4:+.0f} pb ({x.idxmax()})")
    if principal:
        ok = (t(x) >= 2.4 and x.loc["2005":].mean() > 0 and x.loc[mitad:].mean() > 0 and x2.mean() > 0
              and sharpe(x) > sharpe(larg) and sharpe(x) > sharpe(cad))
    else:
        ok = t(x) >= 1.5 and sharpe(x) > sharpe(larg) and sharpe(x) > sharpe(cad)
    o.append(f"  Veredicto: {'PASA' if ok else 'NO PASA'}")
    return o, x, coh


def momentum_base(df, cambio_fn, cortes):
    r1, r2, _, _ = retornos(df, cambio_fn, cortes)
    m1 = np.log1p(r1).groupby(r1.index.to_period("M")).sum()
    m2 = np.log1p(r2).groupby(r2.index.to_period("M")).sum()
    bm = (m1 - m2).rolling(12).sum()
    rm = mensual(r2)
    return rm, bm.reindex(rm.index)


def cambio_wti(idx):
    venc = sorted(vencimientos_wti(idx))
    return [idx[idx.get_loc(v) + 1] for v in venc if idx.get_loc(v) + 1 < len(idx)]


if __name__ == "__main__":
    ho, cortes_ho = curva("HO")  # la EIA no publica series ULSD aparte: la de heating oil sigue hasta 2024
    rb, _ = curva("RB")
    wti = pd.concat([serie(f"RCLC{i}").rename(f"c{i}") for i in (1, 2, 3)], axis=1, sort=True)
    print(f"Gasóleo: {ho.c1.dropna().index[0].date()} a {ho.c1.dropna().index[-1].date()}; "
          f"RBOB: {rb.c1.dropna().index[0].date()} a {rb.c1.dropna().index[-1].date()}\n")

    print("PRUEBA 1 · Carry de curva, largo/corto del vencimiento 2 según ln(C1/C3)")
    o, xho, coh = carry("Gasóleo (principal)", ho, primer_habil, cortes_ho, "1994-03")
    if coh < 0.60:
        raise SystemExit("Pendiente de comprobación del cambio < 0,6: revisar antes de dar resultados")
    print("\n".join(o) + "\n")
    o, xrb, _ = carry("RBOB (secundaria)", rb, primer_habil, set(), "2006-01", principal=False)
    print("\n".join(o) + "\n")
    rw, r2w, _, _ = retornos(wti, cambio_wti)
    rmw = mensual(r2w)
    xw = regla(rmw, pendiente(wti).reindex(rmw.index), 6.0).loc["1986-01":"2024-03"]
    cesta = pd.concat([xw, xho, xrb], axis=1).mean(axis=1, skipna=True).loc["1994-03":"2024-03"]
    print("Cesta informativa (media igual WTI + gasóleo + RBOB desde 2006)")
    print(fila("Cesta", cesta)); print(fila("  2005-2024", cesta.loc["2005":]))
    print(f"  Correlación WTI-gasóleo de la regla: {pd.concat([xw, xho], axis=1).dropna().corr().iloc[0, 1]:+.2f}\n")

    print("PRUEBA 2 · Momentum de la base (12 meses, r1 − r2), vencimiento 2, cartera WTI + gasóleo")
    partes = {}
    for nombre, df, fn, cor in [("WTI", wti, cambio_wti, set()), ("Gasóleo", ho, primer_habil, cortes_ho)]:
        rm, bm = momentum_base(df, fn, cor)
        partes[nombre] = dict(dos=regla(rm, bm, 6.0), asim=regla(rm, bm, 6.0, solo_largo=True),
                              larg=(rm - 6e-4), cad=regla(rm, bm, 6.0, lag=6))
    ini, fin = "1995-03", "2024-03"
    cart = {k: pd.concat([partes["WTI"][k], partes["Gasóleo"][k]], axis=1).mean(axis=1).loc[ini:fin]
            for k in ("dos", "asim", "larg", "cad")}
    x = cart["dos"]
    print(fila("Dos lados (principal)", x)); print(fila("  2010-2024", x.loc["2010":]))
    print(fila("  Antes de 2010", x.loc[:"2009"]))
    for n in ("WTI", "Gasóleo"):
        print(fila(f"  Solo {n}", partes[n]["dos"].loc[ini:fin]))
    print(fila("Placebo a: siempre largo", cart["larg"])); print(fila("Placebo b: señal de hace 6 meses", cart["cad"]))
    print(fila("Informativo: asimétrica (largo o fuera)", cart["asim"]))
    print(fila("  asimétrica 2010-2024", cart["asim"].loc["2010":]))
    ok = (t(x) >= 2.4 and x.loc["2010":].mean() > 0 and sharpe(x) > sharpe(cart["larg"])
          and sharpe(x) > sharpe(cart["cad"]))
    print(f"  Veredicto: {'PASA' if ok else 'NO PASA'}")
