"""Walk-forward (F del motor mejor): cada año se opera la variante que fue mejor en los años de entrenamiento anteriores.

Con una sola regla fija (sin parámetros que elegir) se reduce a la estabilidad año a año; con varias variantes mide si
el proceso de ELEGIR funciona fuera de muestra. Puerta preregistrada: R neta media fuera de muestra > 0 y t ≥ 1.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

MIN_T_WF = 1.0


def walk_forward(variantes: dict[str, pd.DataFrame], entrenar: int = 3, min_ops: int = 20) -> dict:
    """variantes: {nombre: ops con fecha, r_bruto, coste_r}. Devuelve media, t, años positivos y la tabla por año."""
    v = {}
    for k, o in variantes.items():
        o = o.copy()
        o["fecha"] = pd.to_datetime(o["fecha"])
        o["r"] = o["r_bruto"] - o["coste_r"]
        o["año"] = o["fecha"].dt.year
        v[k] = o
    anios = sorted(set().union(*[set(o["año"]) for o in v.values()]))
    filas, oos = [], []
    for y in anios[entrenar:]:
        previo = {k: o[(o["año"] < y) & (o["año"] >= y - entrenar)] for k, o in v.items()}
        previo = {k: p for k, p in previo.items() if len(p) >= min_ops}
        if not previo:
            continue
        mejor = max(previo, key=lambda k: previo[k]["r"].mean())
        r = v[mejor][v[mejor]["año"] == y]["r"].to_numpy()
        if len(r):
            oos.append(r)
            filas.append({"año": y, "variante": mejor, "n": len(r), "media": float(r.mean())})
    tabla = pd.DataFrame(filas)
    r = np.concatenate(oos) if oos else np.array([])
    t = float(r.mean() / r.std(ddof=1) * np.sqrt(len(r))) if len(r) > 2 and r.std(ddof=1) > 0 else 0.0
    return {"media": float(r.mean()) if len(r) else float("nan"), "t": t, "n": len(r),
            "años_positivos": float((tabla["media"] > 0).mean()) if len(tabla) else 0.0, "tabla": tabla,
            "pasa": bool(len(r) and r.mean() > 0 and t >= MIN_T_WF)}
