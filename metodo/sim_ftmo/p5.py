"""P5 automático del ORB US100 (E del motor mejor): CSV del Strategy Tester contra la simulación M1 de Python.

    python -m metodo.sim_ftmo.p5 ORB_AGR_v018_live.csv [--desde 2024-01-01] [--desfase 7h]

Genera las operaciones de Python (`simulador.dias_orb_us100`: hora de entrada 9:40 NY, lado y R bruta) y las pasa por
`comparar_ops.comparar`, con los umbrales de METODO.md P5. Los ORB_*.csv traen la hora de SALIDA; aquí se compara por
salida (hora de salida de Python = minuto k_sal).
"""
from __future__ import annotations

import argparse

import pandas as pd

from metodo import rapido as rp
from metodo.comparar_ops import cargar_mt5, comparar
from metodo.sim_ftmo.simulador import dias_orb_us100


EVENTOS = "metodo/sim_ftmo/eventos.csv"


def ops_python(ruta_m1: str = "metodo/v9/datos/US100_2019_m1.npz", desde: str | None = None,
               salida: str = "ea", filtro_vol: bool = True) -> pd.DataFrame:
    """Por defecto replica la v019 real: trailing, cierre FOMC y filtro de volatilidad p90 (aproximado)."""
    fechas, x = rp.cargar(ruta_m1)
    ev = pd.read_csv(EVENTOS)
    d = dias_orb_us100(fechas, x, rp.atr_sesion(x), salida=salida, fomc=ev[ev.evento == "FOMC"].fecha,
                       filtro_vol=filtro_vol)
    base = pd.to_datetime(d["fecha"]) + pd.Timedelta(hours=7)
    out = pd.DataFrame({"hora": base + pd.to_timedelta(d["k_sal"], unit="min"), "lado": d["lado"].astype(int),
                        "r": d["r"]})
    return out[out["hora"] >= pd.Timestamp(desde)] if desde else out


def p5(ruta_mt5: str, desde: str | None = None, desfase: str = "7h", tolerancia: str = "5min"):
    """Devuelve la Comparacion (`.pasa`, `.resumen`, `str(...)`)."""
    mt5 = cargar_mt5(ruta_mt5)
    py = ops_python(desde=desde or str(pd.to_datetime(mt5["hora"]).min().date()))
    return comparar(py, mt5, tolerancia, desfase)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mt5_csv")
    ap.add_argument("--desde")
    ap.add_argument("--desfase", default="7h")
    a = ap.parse_args()
    print(p5(a.mt5_csv, a.desde, a.desfase))
