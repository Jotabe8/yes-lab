"""Calibración de dos puertas que frenan las ventajas pequeñas (04-12-2026, tras calibrar_palancas.py).

Puertas: fuera de muestra 2023-26 (neto > 0 y t ≥ MIN_T_OOS) y bruto ≥ MIN_BRUTO_VS_COSTE × coste.
Variantes: actual (t 1, 3×), OOS solo signo (t 0), bruto 2× (lo que ya implica "coste ×2 > 0"), y las dos.
Escenarios (forma de ORB, coste 0,03 R, n_pruebas 3, origen publicada salvo extensión):
- nulo: sin ventaja → falsos positivos.
- coste subestimado: ventaja neta 0 con el coste REAL de 0,075 R (2,5×), pero el embudo cree que es 0,03 → falso positivo
  por medir mal el coste, que es justo lo que protege el 3×.
- ventajas pequeñas: +0,05 y +0,10 R, sueltas (publicada y extensión) y en cesta de 4.

Uso: PYTHONPATH=. python metodo/pruebas/calibrar_puertas.py [reps]
"""
from __future__ import annotations

import sys
from multiprocessing import Pool

import pandas as pd

import metodo.pruebas.calibrar_plantadas as C   # parchea E.ftmo_2step a 400 simulaciones
import metodo.embudo as E
from metodo.cesta import cesta

VARIANTES = {"actual (t 1, 3×)": (1.0, 3.0), "OOS signo (t 0, 3×)": (0.0, 3.0),
             "bruto 2× (t 1, 2×)": (1.0, 2.0), "las dos (t 0, 2×)": (0.0, 2.0)}


def _datos(caso, s):
    """Devuelve (ops, kwargs de embudo) para la réplica s."""
    base = 13000 + 1000 * s
    if caso.startswith("cesta"):
        mu = float(caso.split()[1])
        m = {f"m{i}": C.serie(mu, 80, 1, 0.0, base + 17 * i) for i in range(4)}
        ops, origen = cesta(m, list(m), {k: "publicada" for k in m})
        return ops, {"origen": origen, "riesgo": 0.01 / 4}
    nombre, mu, f, origen = caso.split("|")
    o = C.serie(float(mu), int(f), 1, 0.0, base + int(f))
    if nombre == "coste subestimado":     # bruto = coste real 0,075 → neto real 0; el embudo ve coste 0,03
        o = o.assign(r_bruto=o.r_bruto + 0.045)
    return o, {"origen": origen}


def celda(args):
    caso, reps = args
    cuenta = dict.fromkeys(VARIANTES, 0)
    for s in range(reps):
        o, k = _datos(caso, s)
        for v, (t_oos, mult) in VARIANTES.items():
            E.MIN_T_OOS, E.MIN_BRUTO_VS_COSTE = t_oos, mult
            cuenta[v] += E.embudo(o, 3, "2023-01-01", **k).pasa
    return {"caso": caso.replace("|", " "), **{v: c / reps for v, c in cuenta.items()}}


CASOS = ["nulo|0.0|80|publicada", "nulo|0.0|250|publicada", "nulo|0.0|250|extension",
         "coste subestimado|0.0|80|publicada", "coste subestimado|0.0|250|publicada",
         "coste subestimado|0.0|250|extension",
         "ventaja|0.05|80|publicada", "ventaja|0.05|250|extension",
         "ventaja|0.10|80|publicada", "ventaja|0.10|80|extension", "ventaja|0.10|250|publicada",
         "cesta 0.0", "cesta 0.05", "cesta 0.10"]

if __name__ == "__main__":
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    with Pool() as p:
        filas = p.map(celda, [(c, reps) for c in CASOS])
    pd.set_option("display.width", 160)
    print(f"Puertas OOS y bruto/coste, {reps} réplicas por caso, n_pruebas 3, corte OOS 2023, coste visto 0,03 R.")
    print("nulo y coste subestimado = FALSOS POSITIVOS; ventaja y cesta = POTENCIA (columnas: t OOS mínimo, bruto/coste).\n")
    print(pd.DataFrame(filas).to_string(index=False, float_format=lambda x: f"{x:.2f}"))
