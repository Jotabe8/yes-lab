"""Carry de curva (PREREGISTRO.md): largo del vencimiento 2 en backwardation, corto en contango.

Uso: python -m darwinex.carry_curva.prueba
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


def sharpe(x):
    x = pd.Series(x).dropna()
    return x.mean() / x.std(ddof=1) * np.sqrt(12)


def vencimientos_wti(dias):
    """Último día de cotización de cada contrato WTI según la regla de CME, sobre los días hábiles de la serie."""
    out = []
    dias = pd.DatetimeIndex(dias)
    for per in pd.period_range(dias[0].to_period("M"), dias[-1].to_period("M"), freq="M"):
        d25 = pd.Timestamp(per.year, per.month, 25)
        previos = dias[dias <= d25]
        if len(previos) < 5:
            continue
        ref = previos[-1] if previos[-1] == d25 else previos[-1]  # 25 hábil, o hábil anterior
        i = dias.get_loc(ref)
        out.append(dias[i - 3])
    return set(out)


def retorno_v2(c1, c2, wti=True):
    df = pd.concat([c1.rename("c1"), c2.rename("c2")], axis=1, sort=True).dropna()
    df = df[df.c2 > 0]
    if wti:
        venc = vencimientos_wti(df.index)
        cambio = pd.Series(df.index.isin([df.index[df.index.get_loc(v) + 1] for v in venc
                                          if v in df.index and df.index.get_loc(v) + 1 < len(df)]), df.index)
    else:
        # gas: el contrato vence 3 días hábiles antes del primer día del mes de entrega, es decir, el
        # antepenúltimo día hábil del mes; el cambio es el día hábil siguiente (penúltimo del mes).
        idx = df.index.to_series()
        pen = idx.groupby(idx.dt.to_period("M")).apply(lambda d: d.iloc[-2] if len(d) > 3 else pd.NaT).dropna()
        cambio = pd.Series(df.index.isin(pd.DatetimeIndex(pen.values)), df.index)
    r = df.c2 / df.c2.shift(1) - 1
    r[cambio] = (df.c1 / df.c2.shift(1) - 1)[cambio]
    return r.dropna(), int(cambio.sum())


def mensual(r):
    return (1 + r).groupby(r.index.to_period("M")).prod() - 1


def regla(rm, s, coste, lag=1, solo_largo=False):
    pos = np.sign(s).shift(lag)
    if solo_largo:
        pos = pos.clip(lower=0)
    out = (pos * rm - pos.abs() * coste / 1e4).dropna()
    return out[pos.reindex(out.index).notna()]


def bloque(nombre, c1, c2, cfin, coste, wti=True):
    r, ncambios = retorno_v2(c1, c2, wti)
    rm = mensual(r)
    df = pd.concat([c1.rename("a"), cfin.rename("b")], axis=1, sort=True).dropna()
    df = df[(df.a > 0) & (df.b > 0)]
    s = np.log(df.a / df.b).groupby(df.index.to_period("M")).last()
    s = s.reindex(rm.index)
    ini = "1986-01" if wti else "1995-01"
    x = regla(rm, s, coste).loc[ini:"2024-03"]
    x2 = regla(rm, s, 2 * coste).loc[ini:"2024-03"]
    larg = (rm - coste / 1e4).loc[x.index]
    cad = regla(rm, s, coste, lag=6).loc[x.index[0]:"2024-03"]
    sl = regla(rm, s, coste, solo_largo=True).loc[ini:"2024-03"]
    mitad = x.index[len(x) // 2]
    f = lambda n, y: f"  {n:<36} n={len(y):3d}  media {y.mean()*1e4:+6.0f} pb/mes  Sharpe {sharpe(y):+5.2f}  t {t(y):+5.2f}"
    o = [f"{nombre} (cambios de contrato detectados: {ncambios}; meses en backwardation: {(s.loc[ini:'2024-03'] > 0).mean():.0%})",
         f(f"Principal {ini} a 2024-03", x), f("  1.ª mitad", x.loc[:mitad]), f("  2.ª mitad", x.loc[mitad:]),
         f("  2005-2024 (fuera de la literatura)", x.loc["2005":]), f("  Antes de 2005", x.loc[:"2004"]),
         f("  Costes x2", x2), f("Placebo a: siempre largo v2", larg), f("Placebo b: señal de hace 6 meses", cad),
         f("Informativo: solo largo en backwardation", sl)]
    dec = x.groupby((x.index.year // 10) * 10).agg(lambda y: y.mean() * 1e4)
    o.append("  Por década (pb/mes): " + "  ".join(f"{k}s {v:+.0f}" for k, v in dec.items()))
    o.append(f"  Peor mes {x.min()*1e4:+.0f} pb ({x.idxmin()}); mejor {x.max()*1e4:+.0f} pb ({x.idxmax()})")
    if "2020-04" in [str(p) for p in x.index]:
        o.append(f"  Abril de 2020: {x.loc['2020-04']*1e4:+.0f} pb (posición {np.sign(s).shift(1).loc['2020-04']:+.0f})")
    ok = (t(x) >= 2.4 and x.loc["2005":].mean() > 0 and x.loc[mitad:].mean() > 0 and x2.mean() > 0
          and sharpe(x) > sharpe(larg) and sharpe(x) > sharpe(cad))
    return o, ok


if __name__ == "__main__":
    o, ok = bloque("WTI: pendiente ln(C1/C3), se mantiene el vencimiento 2", serie("RCLC1"), serie("RCLC2"),
                   serie("RCLC3"), 6.0)
    print("\n".join(o)); print(f"  Veredicto principal (WTI): {'PASA' if ok else 'NO PASA'}\n")
    o, _ = bloque("Gas (informativo): pendiente ln(C1/C2)", serie("RNGC1"), serie("RNGC2"), serie("RNGC2"), 6.0,
                  wti=False)
    print("\n".join(o))


def robustez_wti():
    """Informativo (añadido tras ver que el gas depende de la detección del cambio): retorno del vencimiento 2
    poniendo a cero los días del vencimiento −1 a +2, para que ningún error de fecha meta un salto de contrato."""
    c1, c2, c3 = serie("RCLC1"), serie("RCLC2"), serie("RCLC3")
    df = pd.concat([c1.rename("c1"), c2.rename("c2")], axis=1, sort=True).dropna()
    df = df[df.c2 > 0]
    r = (df.c2 / df.c2.shift(1) - 1)
    fuera = set()
    for v in vencimientos_wti(df.index):
        i = df.index.get_loc(v)
        fuera.update(df.index[max(0, i - 1):i + 3])
    r[r.index.isin(list(fuera))] = 0.0
    rm = mensual(r.dropna())
    d = pd.concat([c1.rename("a"), c3.rename("b")], axis=1, sort=True).dropna()
    d = d[(d.a > 0) & (d.b > 0)]
    s = np.log(d.a / d.b).groupby(d.index.to_period("M")).last().reindex(rm.index)
    x = regla(rm, s, 6.0).loc["1986-01":"2024-03"]
    larg = (rm - 6e-4).loc[x.index]
    return [f"Robustez WTI sin días de vencimiento (−1 a +2): Sharpe {sharpe(x):+.2f} t {t(x):+.2f}; "
            f"2005-2024 t {t(x.loc['2005':]):+.2f}; siempre largo Sharpe {sharpe(larg):+.2f}"]


if __name__ == "__main__":
    print("\n" + "\n".join(robustez_wti()))
