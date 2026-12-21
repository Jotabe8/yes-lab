"""Presión del rebalanceo anual de los índices de materias primas (PREREGISTRO.md).

Uso: python -m darwinex.rebalanceo_indices.prueba
"""
import os

import numpy as np
import pandas as pd

D = os.path.join(os.path.dirname(__file__), "..", "..", "datos_diversificadora")
MERCADOS = ["GC", "SI", "HG", "PL", "CL", "BZ", "HO", "RB", "NG", "ZC", "KE", "HE", "LE"]
COSTE = 20.0  # pb sobre el retorno largo-corto (10 pb ida y vuelta por pata)


def cierres():
    s = {}
    for m in MERCADOS:
        d = pd.read_csv(os.path.join(D, m + ".csv"), parse_dates=["Date"], index_col="Date")
        s[m] = pd.to_numeric(d["Close"], errors="coerce")
    p = pd.DataFrame(s).sort_index()
    p = p[p.index.isin(p.GC.dropna().index)]
    return p.where(p > 0)


def habil(dias, anio, mes, n):
    """Fecha del n-ésimo día hábil (1 = primero) del mes, o None."""
    m = dias[(dias.year == anio) & (dias.month == mes)]
    return m[n - 1] if len(m) >= n else None


def t(x):
    x = pd.Series(x).dropna()
    return x.mean() / x.std(ddof=1) * np.sqrt(len(x)) if len(x) > 2 else np.nan


def evento(p, anio, mes):
    """Retorno largo-corto de la ventana (cierre 5.º hábil → cierre 10.º) y datos por mercado."""
    dias = p.index
    a0, a5, a10 = habil(dias, anio - 1, mes, 10), habil(dias, anio, mes, 5), habil(dias, anio, mes, 10)
    if a0 is None or a5 is None or a10 is None:
        return None
    deriva = np.log(p.loc[a5] / p.loc[a0])
    ret = p.loc[a10] / p.loc[a5] - 1
    i9 = dias.get_loc(a10) - 1
    ult = p.loc[a10] / p.iloc[i9] - 1
    ok = deriva.notna() & ret.notna()
    deriva, ret, ult = deriva[ok] - deriva[ok].mean(), ret[ok], ult[ok]
    if len(deriva) < 9:
        return None
    k = len(deriva) // 3
    orden = deriva.sort_values()
    largos, cortos = orden.index[:k], orden.index[-k:]
    return dict(ls=ret[largos].mean() - ret[cortos].mean(), deriva=deriva, ret=ret, ult=ult, n=len(deriva))


def fila(n, x):
    x = pd.Series(x).dropna()
    return f"  {n:<44} n={len(x):3d}  media {x.mean()*1e4:+7.1f} pb  desv {x.std()*1e4:6.1f}  t {t(x):+5.2f}"


if __name__ == "__main__":
    p = cierres()
    anios = range(2002, 2027)
    ene = {y: evento(p, y, 1) for y in anios}
    ene = {y: e for y, e in ene.items() if e}
    bruto = pd.Series({y: e["ls"] for y, e in ene.items()})
    neto, neto2 = bruto - COSTE / 1e4, bruto - 2 * COSTE / 1e4
    plac = pd.Series({(y, m): e["ls"] - COSTE / 1e4 for y in anios for m in range(2, 13)
                      for e in [evento(p, y, m)] if e})
    print(f"Eneros con datos: {len(ene)} ({min(ene)}-{max(ene)}); mercados por año: "
          f"{min(e['n'] for e in ene.values())}-{max(e['n'] for e in ene.values())}\n")
    print("Largo lo que el índice compra (menor deriva) y corto lo que vende (mayor deriva), días hábiles 6-10")
    print(fila("Bruto", bruto)); print(fila("Neto (principal)", neto)); print(fila("  Costes x2", neto2))
    print(fila("  2002-2016", neto.loc[:2016])); print(fila("  2017-2026 (tras Yan et al.)", neto.loc[2017:]))
    print(fila("  2022-2026 (tras Schmid et al.)", neto.loc[2022:]))
    print(fila("Placebo: otros 11 meses, misma regla", plac))
    d = neto.mean() - plac.mean()
    se = np.sqrt(neto.var(ddof=1) / len(neto) + plac.var(ddof=1) / len(plac))
    print(f"  Enero − placebo: {d*1e4:+.1f} pb, t {d/se:+.2f}")
    pct = (plac < neto.mean()).mean()
    print(f"  Percentil de la media de enero entre los meses placebo: {pct:.0%}")
    print("  Por año (pb neto): " + " ".join(f"{y % 100:02d}:{v*1e4:+.0f}" for y, v in neto.items()))

    # Informativo: regresión agrupada del retorno de la ventana sobre −deriva, y el último día
    xs, ys, us = [], [], []
    for e in ene.values():
        xs += list(-e["deriva"].values); ys += list(e["ret"].values); us += list(e["ult"].values)
    xs, ys, us = map(np.array, (xs, ys, us))
    pend = lambda y: np.polyfit(xs, y, 1)[0]
    porano = pd.Series({yr: np.polyfit(-e["deriva"].values, e["ret"].values, 1)[0] for yr, e in ene.items()})
    porano_u = pd.Series({yr: np.polyfit(-e["deriva"].values, e["ult"].values, 1)[0] for yr, e in ene.items()})
    print("\nInformativo")
    print(f"  Pendiente retorno ventana ~ −deriva (agrupada): {pend(ys):+.4f}; t por años {t(porano):+.2f}")
    print(f"  Último día de la ventana ~ −deriva: {pend(us):+.4f}; t por años {t(porano_u):+.2f}")

    ok = (t(neto) >= 2.4 and neto.loc[2017:].mean() > 0 and neto2.mean() > 0 and d / se >= 2)
    print(f"\nVeredicto: {'PASA' if ok else 'NO PASA'}")
