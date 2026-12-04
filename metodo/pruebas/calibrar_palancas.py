"""Calibración de las tres palancas de la auditoría del embudo (04-12-2026).

Pregunta: ¿cuántas ventajas reales más ven (potencia) y cuántas falsas dejan pasar (falsos positivos)?
A. Previa "extension" (15 %) frente a "publicada" (5 %): misma serie, mismo embudo, solo cambia la previa.
B. Cesta preregistrada de 4 ventajas pequeñas (80 ops/año cada una) juzgada junta, frente a probarlas sueltas.
C. Historia diaria larga tras publicarse (t_historia) + 8 años intradía, frente a solo los 8 años intradía.

Usa la forma de ORB de calibrar_plantadas.py (−1 R el 62 %, coste 0,03 R) y su EV rápida (400 simulaciones).
Uso: PYTHONPATH=. python metodo/pruebas/calibrar_palancas.py [reps]
"""
from __future__ import annotations

import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

import metodo.pruebas.calibrar_plantadas as C   # parchea E.ftmo_2step a 400 simulaciones
import metodo.embudo as E
from metodo.cesta import cesta
from metodo.hipotesis import PREVIA, t_tras_publicar

CORTE = "2023-01-01"
N_PRUEBAS = 3          # extensión, cesta o regla con historia: preregistradas, pocas variantes
SIGMA_ORB = 1.74       # desviación de R en la forma de ORB (medida en C.serie)


def _pasa(o, **k):
    return E.embudo(o, N_PRUEBAS, CORTE, **k).pasa


def celda_a(args):
    mu, f, reps = args
    pub = ext = 0
    for s in range(reps):
        o = C.serie(mu, f, 1, 0.0, 7000 + 1000 * s + int(mu * 1000) + f)
        pub += _pasa(o, origen="publicada")
        ext += _pasa(o, origen="extension")
    return {"parte": "A", "caso": f"R {mu:+.2f}, {f} ops/año", "publicada (5 %)": pub / reps,
            "extension (15 %)": ext / reps}


def celda_b(args):
    mus, rho, reps = args
    suelta = junta = 0
    for s in range(reps):
        # 4 miembros, 80 ops/año cada uno; con rho > 0 comparten parte del ruido del día
        if rho > 0:
            todos = C.serie(0.0, 320, 4, rho, 9000 + 1000 * s)
            n = len(todos) // 4
            partes = [todos.iloc[i * n:(i + 1) * n] for i in range(4)]
            miembros = {}
            for i, (p, mu) in enumerate(zip(partes, mus)):
                miembros[f"m{i}"] = p.assign(r_bruto=p.r_bruto + mu).reset_index(drop=True)
        else:
            miembros = {f"m{i}": C.serie(mu, 80, 1, 0.0, 9000 + 1000 * s + 17 * i) for i, mu in enumerate(mus)}
        suelta += any(_pasa(m, origen="publicada") for m in miembros.values())
        ops, origen = cesta(miembros, list(miembros), {k: "publicada" for k in miembros})
        junta += _pasa(ops, origen=origen, riesgo=0.01 / 4)
    return {"parte": "B", "caso": f"miembros R {', '.join(f'{m:+.2f}' for m in mus)}, rho {rho}",
            "alguna suelta pasa": suelta / reps, "la cesta pasa": junta / reps}


def celda_c(args):
    sr, rho, reps = args
    sin = con = 0
    dias = pd.bdate_range("1960-01-04", "2026-10-30")
    m18 = dias >= "2018-01-01"
    for s in range(reps):
        rng = np.random.default_rng(11000 + 1000 * s + int(sr * 100) + int(rho * 10))
        z = rng.standard_normal(len(dias))
        pub = dias >= "2000-01-01"
        diario = z + np.where(pub, sr / np.sqrt(252), 0.0)          # Sharpe anual sr tras publicarse
        th = t_tras_publicar(dias, diario, "2000-01-01")["t"]
        # intradía 2018-26, 80 ops/año, misma ventaja en Sharpe; ruido compartido con el diario en ese día
        idx = np.flatnonzero(m18)
        elegidos = np.sort(rng.choice(idx, int(80 * 8.8), replace=False))
        mu = sr * SIGMA_ORB / np.sqrt(80)
        e = rho * z[elegidos] + np.sqrt(1 - rho ** 2) * rng.standard_normal(len(elegidos))
        o = pd.DataFrame({"fecha": dias[elegidos], "r_bruto": mu + C.COSTE + SIGMA_ORB * e, "coste_r": C.COSTE})
        sin += _pasa(o, origen="publicada")
        con += _pasa(o, origen="publicada", t_historia=th)
    return {"parte": "C", "caso": f"Sharpe {sr:.1f}, rho {rho}", "solo intradía": sin / reps,
            "con historia larga": con / reps}


if __name__ == "__main__":
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    tareas = ([(celda_a, (mu, f, reps)) for mu in (0.0, 0.05, 0.10) for f in (80, 250)]
              + [(celda_b, (mus, rho, reps)) for rho in (0.0, 0.3)
                 for mus in ((0, 0, 0, 0), (0.05,) * 4, (0.10,) * 4, (0.10, 0.05, 0, 0))]
              + [(celda_c, (sr, rho, reps)) for rho in (0.0, 0.5) for sr in (0.0, 0.4, 0.6)])
    with Pool() as p:
        filas = [r.get() for r in [p.apply_async(fn, (a,)) for fn, a in tareas]]
    pd.set_option("display.width", 160)
    print(f"Palancas de la auditoría, {reps} réplicas por celda, n_pruebas {N_PRUEBAS}, corte OOS {CORTE}, "
          f"coste {C.COSTE} R. Con R 0 / Sharpe 0 las cifras son FALSOS POSITIVOS; si no, POTENCIA.\n")
    for parte in "ABC":
        t = pd.DataFrame([f for f in filas if f["parte"] == parte]).drop(columns="parte").dropna(axis=1, how="all")
        print(t.to_string(index=False, float_format=lambda x: f"{x:.2f}"), "\n")
    print("Previas:", PREVIA)
