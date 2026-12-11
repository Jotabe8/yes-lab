"""Comprueba el tope de pausa de ORB_MNQ_Lucid_v2 sobre la réplica (ref_combinada.csv, 2018-01 → 2026-09).

Supuesto: el día forzado tiene vela del rango válida (si es doji, el EA lo intenta al día siguiente).
Mide el hueco más largo en días naturales entre entradas: Lucid borra la cuenta a los 30 sin operar.
"""
import sys
import pandas as pd

d = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "ref_combinada.csv", parse_dates=["d"])


def sim(tope):
    ult, ent, forz = None, [], []
    for _, r in d.iterrows():
        if r.bloqueo == "festivo":
            continue
        if r.bloqueo == "volatilidad":
            if tope and ult is not None and (r.d - ult).days >= tope:
                forz.append(r.d)
            else:
                continue
        elif pd.isna(r.lado):
            continue
        ent.append(r.d)
        ult = r.d
    g = pd.Series(ent).diff().dt.days
    return len(ent), forz, g


for t in (0, 21, 25):
    n, f, g = sim(t)
    print(f"tope {t:2d}: ops {n}, forzadas {len(f)}, hueco máx {g.max():.0f} días, huecos >= 30: {(g >= 30).sum()}")
    if t == 21:
        print("  forzadas:", ", ".join(x.date().isoformat() for x in f))
