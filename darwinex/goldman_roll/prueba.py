"""Goldman roll (PREREGISTRO.md): largo vto. 2 / corto vto. 1 del cierre del 1.er al 9.º día hábil de cada mes.

Uso: python -m darwinex.goldman_roll.prueba
"""
import os
import numpy as np
import pandas as pd

D = os.path.join(os.path.dirname(__file__), "..", "..", "datos_roll")


def serie(s):
    d = pd.read_csv(os.path.join(D, s + ".csv"), parse_dates=["Date"])
    return pd.Series(pd.to_numeric(d[s], errors="coerce").values, d.Date).dropna().sort_index()


def t(x):
    x = pd.Series(x).dropna()
    return x.mean() / x.std(ddof=1) * np.sqrt(len(x)) if len(x) > 2 else np.nan


def meses(p1, p2, ini, fin):
    """Suma de r2 - r1 (pb) entre el cierre del día hábil `ini` y el del `fin` (1 = primero) de cada mes."""
    df = pd.concat([p1.rename("p1"), p2.rename("p2")], axis=1, sort=True).dropna()
    df = df[(df.p1 > 0) & (df.p2 > 0)]
    r = pd.DataFrame({"r1": df.p1.pct_change(), "r2": df.p2.pct_change()}).dropna()
    r["m"] = r.index.to_period("M")
    df["m"] = df.index.to_period("M")
    filas, descartes = {}, 0
    for m, g in r.groupby("m"):
        dias = df.index[df.m == m]
        if len(dias) < fin + 1:
            continue
        v = r.loc[(r.index > dias[ini - 1]) & (r.index <= dias[fin - 1])]
        if (v[["r1", "r2"]].abs() > 0.25).any().any():
            descartes += 1
            continue
        filas[m.to_timestamp()] = ((1 + v.r2).prod() - (1 + v.r1).prod()) * 1e4
    return pd.Series(filas), descartes


def linea(nombre, x, coste, dias=None):
    x = x.dropna() - coste
    extra = f"  por día {x.mean() / dias:+5.1f}" if dias else ""
    return f"  {nombre:<32} n={len(x):4d}  neto {x.mean():+7.1f} pb  t {t(x):+5.2f}{extra}"


def bloque(nombre, c1, c2, coste):
    p1, p2 = serie(c1), serie(c2)
    regla, desc = meses(p1, p2, 1, 9)
    plac, _ = meses(p1, p2, 10, 13)
    pre, _ = meses(p1, p2, 1, 4)
    roll, _ = meses(p1, p2, 4, 9)
    out = [f"{nombre}: largo {c2} / corto {c1}, días hábiles 1→9 (meses descartados por saltos: {desc})"]
    pr = regla.loc["2000":"2026-10"]
    mitad = pr.index[len(pr) // 2]
    out += [linea("Principal 2000-2026", pr, coste, 8),
            linea("  1.ª mitad", pr.loc[:mitad], coste),
            linea("  2.ª mitad", pr.loc[mitad:], coste),
            linea("  Muestra de Mou 2000-2010", pr.loc[:"2010"], coste),
            linea("  Fuera de Mou 2011-2026", pr.loc["2011":], coste),
            linea("  Costes x2", pr, 2 * coste),
            linea("  Placebo días 10→13 (3 ret.)", plac.loc["2000":"2026-10"], coste, 3),
            linea("Informativo 1990-1999", regla.loc[:"1999"], coste),
            linea("Informativo solo previos 1→4", pre.loc["2000":"2026-10"], coste / 2, 3),
            linea("Informativo solo roll 4→9", roll.loc["2000":"2026-10"], coste / 2, 5)]
    out.append("  Por año (neto medio pb): " + " ".join(
        f"{a}:{v:+.0f}" for a, v in (pr - coste).groupby(pr.index.year).mean().items()))
    x = pr - coste
    p = plac.loc["2000":"2026-10"] - coste
    ok = (t(x) >= 2.4 and x.loc["2011":].mean() > 0 and x.loc[mitad:].mean() > 0
          and (pr - 2 * coste).mean() > 0 and p.mean() / 3 < x.mean() / 8)
    return out, ok


if __name__ == "__main__":
    o, ok = bloque("WTI", "RCLC1", "RCLC2", 3.0)
    print("\n".join(o)); print(f"  Veredicto principal (WTI): {'PASA' if ok else 'NO PASA'}\n")
    try:
        o, _ = bloque("Gas natural (informativo)", "RNGC1", "RNGC2", 6.0)
        print("\n".join(o))
    except FileNotFoundError as e:
        print("Gas natural: sin datos", e)
