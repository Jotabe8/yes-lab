"""Cesta preregistrada de ventajas pequeñas (04-12-2026, auditoría del embudo).

Cuatro ventajas reales sin correlación de Sharpe 0,4 suman un Sharpe de 0,8, pero ninguna pasa el embudo sola.
Este camino deja juzgarlas JUNTAS con tres condiciones contra el rescate:

1. Los miembros se fijan en el preregistro antes de mirar datos y entran TODOS: no se quita el que sale mal.
2. Cada miembro tiene su mecanismo y su origen; la cesta toma la previa MÁS BAJA de sus miembros.
3. Se pasa por embudo() entero (placebo, costes ×2, fuera de muestra, EV, posterior) como una sola estrategia,
   con `riesgo` = riesgo por operación de cada miembro (el total repartido entre ellos).

Uso:
    from metodo.cesta import cesta
    ops, origen = cesta({"ger40": ops_a, "jp225": ops_b}, preregistro=["ger40", "jp225"],
                        origenes={"ger40": "extension", "jp225": "publicada"})
    print(embudo(ops, n_pruebas=1, corte_oos="2023-01-01", origen=origen, riesgo=0.01 / 2))
"""
from __future__ import annotations

import pandas as pd

from metodo.hipotesis import PREVIA


def cesta(miembros: dict[str, pd.DataFrame], preregistro: list[str],
          origenes: dict[str, str]) -> tuple[pd.DataFrame, str]:
    """Une las operaciones (fecha, r_bruto, coste_r) de los miembros preregistrados. Devuelve las operaciones de
    la cesta (con columna `miembro`) y el origen con la previa más baja, para embudo(origen=)."""
    if set(miembros) != set(preregistro) or len(preregistro) != len(set(preregistro)):
        faltan, sobran = set(preregistro) - set(miembros), set(miembros) - set(preregistro)
        raise ValueError(f"la cesta debe llevar exactamente los miembros preregistrados; faltan {sorted(faltan)}, "
                         f"sobran {sorted(sobran)}")
    if set(origenes) != set(preregistro) or any(o not in PREVIA for o in origenes.values()):
        raise ValueError(f"cada miembro necesita origen en {list(PREVIA)}")
    if len(preregistro) < 2:
        raise ValueError("una cesta necesita al menos 2 miembros")
    ops = pd.concat([m[["fecha", "r_bruto", "coste_r"]].assign(miembro=k) for k, m in miembros.items()],
                    ignore_index=True)
    origen = min(origenes.values(), key=lambda o: PREVIA[o])
    return ops, origen


def resumen_miembros(ops: pd.DataFrame) -> pd.DataFrame:
    """R neta, n y t de cada miembro (solo para leer: no se quita ninguno)."""
    from metodo.embudo import t_stat
    neto = ops.r_bruto - ops.coste_r
    return (pd.DataFrame({"miembro": ops.miembro, "neto": neto}).groupby("miembro")["neto"]
            .agg(n="size", r_neta="mean", t=lambda x: t_stat(x.to_numpy())))
