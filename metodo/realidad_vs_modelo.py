"""Realidad contra modelo, cada semana: ¿las operaciones reales van como esperaba el laboratorio?

    python -m metodo.realidad_vs_modelo [/mnt/project-files/operaciones-live/ops_live.csv]

Lee ops_live.csv, cuenta CADA operación una sola vez (misma fecha, símbolo y lado en varias cuentas = una; las
repetidas dentro de la misma cuenta se avisan aparte, pueden ser un duplicado) y compara, por sistema, la R media real
con la esperada. No necesita datos de mercado: es una comprobación de resultados, no de cada operación.
Referencias (memoria del proyecto): ORB US100 +0,07 R reto / +0,15 fondeada, alerta < +0,04 / < +0,10, SPRT de
`vigilancia`; ORB en juego (V2) +0,20 R, alerta si < 0. Con menos de 30 operaciones no se concluye nada.
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from metodo import vigilancia

RUTA = "/mnt/project-files/operaciones-live/ops_live.csv"
CUENTAS = {"FTMO 1-Step 10K": "006", "FTMO 2-Step 10K A": "505", "FTMO 2-Step 10K B": "321", "FTMO 2-Step 10K C": "C"}
MIN_OPS = 30
# sistema: (marca en la columna ea, esperada reto, esperada fondeada, alerta reto, alerta fondeada)
SISTEMAS = {"ORB US100": ("ORB_US100", 0.07, 0.15, 0.04, 0.10), "ORB en juego V2": ("EnJuego", 0.20, 0.20, 0.0, 0.0)}


def leer(ruta: str = RUTA) -> pd.DataFrame:
    d = pd.read_csv(ruta, sep=";")
    d["Fecha"] = pd.to_datetime(d["Fecha"], format="%Y.%m.%d")
    d["cuenta3"] = d["cuenta"].map(CUENTAS).fillna(d["cuenta"])
    return d


def una_vez(d: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve (operaciones únicas, repetidas dentro de la misma cuenta). Una operación = fecha + símbolo + lado."""
    clave = ["Fecha", "Simbolo", "Lado"]
    repes = d[d.duplicated(clave + ["cuenta"], keep="first")]
    return d.sort_values("Fecha").drop_duplicates(clave, keep="first"), repes


def evaluar(u: pd.DataFrame, marca: str, esp_reto, esp_fond, alerta_reto, alerta_fond) -> str:
    s = u[u["ea"].str.contains(marca)].sort_values("Fecha")
    if s.empty:
        return "sin operaciones"
    r = s["R"].to_numpy(float)
    fondeada = (s["fase"].str.lower() == "fondeada").iloc[-1]
    esp, alerta = (esp_fond, alerta_fond) if fondeada else (esp_reto, alerta_reto)
    n, m = len(r), r.mean()
    txt = f"{n} ops, R media {m:+.2f} (esperada {esp:+.2f}, alerta < {alerta:+.2f}), suma {r.sum():+.1f} R"
    if n < MIN_OPS:
        return txt + f" -> pocas operaciones (< {MIN_OPS}), sin conclusión"
    z = (m - esp) / (r.std(ddof=1) / np.sqrt(n))
    txt += f", desviación {z:+.1f} errores típicos"
    if marca == "ORB_US100":
        txt += "\n    " + str(vigilancia.sprt(r))
    return txt + (" -> AVISO: por debajo de la alerta" if m < alerta else " -> dentro de lo esperado")


def informe(ruta: str = RUTA) -> str:
    d = leer(ruta)
    u, repes = una_vez(d)
    sal = [f"Operaciones: {len(d)} filas, {len(u)} únicas (cada una cuenta una vez aunque esté en varias cuentas)."]
    for nombre, par in SISTEMAS.items():
        sal.append(f"- {nombre}: " + evaluar(u, *par))
    sem = u[u["Fecha"] >= u["Fecha"].max() - pd.Timedelta(days=6)]
    sal.append(f"Última semana (hasta {u['Fecha'].max().date()}): {len(sem)} ops, suma {sem['R'].sum():+.1f} R.")
    if len(repes):
        sal.append(f"AVISO: {len(repes)} fila(s) repetida(s) dentro de la misma cuenta (posible duplicado): " +
                   "; ".join(f"{r.cuenta3} {r.Fecha.date()} {r.Simbolo}" for r in repes.itertuples()))
    return "\n".join(sal)


if __name__ == "__main__":
    print(informe(sys.argv[1] if len(sys.argv) > 1 else RUTA))
