"""P5 automático del ORB US100 (E del motor mejor): CSV del Strategy Tester contra la simulación M1 de Python.

    python -m metodo.sim_ftmo.p5 ORB_AGR_v018_live.csv [--desde 2024-01-01] [--desfase 7h]

Genera las operaciones de Python (`simulador.dias_orb_us100`: hora de entrada 9:40 NY, lado y R bruta) y las pasa por
`comparar_ops.comparar`, con los umbrales de METODO.md P5. Los ORB_*.csv traen la hora de SALIDA; aquí se compara por
salida (hora de salida de Python = minuto k_sal).
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from metodo import rapido as rp
from metodo.comparar_ops import (MAX_DIF_ABS, MAX_DIF_MEDIA, MAX_DR, MIN_CERCANAS, MIN_CORR, MIN_EMPAREJADAS,
                                 cargar_mt5, comparar)
from metodo.sim_ftmo.simulador import dias_orb_us100


REL_DR = 0.20   # misma tolerancia relativa que la R media (comparar_ops.MAX_DIF_MEDIA)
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


def p5_por_dia(ruta_mt5: str, desde: str | None = None, desfase: str = "7h") -> dict:
    """P5 para sistemas de UNA operación al día (ORB): empareja por día y no por hora de salida, porque con el trailing
    la salida real y la simulada pueden diferir varios minutos sin que sea un fallo. Mismos umbrales que comparar_ops."""
    mt5 = cargar_mt5(ruta_mt5)
    mt5["dia"] = pd.to_datetime(mt5["hora"]).dt.normalize()
    py = ops_python(desde=desde or str(mt5["dia"].min().date()))
    py["dia"] = (py["hora"] + pd.Timedelta(desfase)).dt.normalize()
    py = py[py["dia"] <= mt5["dia"].max()]
    m = py.merge(mt5, on="dia", suffixes=("_py", "_mt5"))
    mismo = m["lado_py"] == m["lado_mt5"]
    m = m[mismo]
    dr = (m["r_py"] - m["r_mt5"]).abs()
    tol = np.maximum(MAX_DR, REL_DR * m["r_mt5"].abs())   # relativa: 0,1 R o el 20 % de la R del tester (12-12-2026)
    media_py, media_mt = m["r_py"].mean(), m["r_mt5"].mean()
    res = {"n_python": len(py), "n_mt5": len(mt5), "pares": len(m),
           "emparejadas_py": len(m) / len(py), "emparejadas_mt5": len(m) / len(mt5),
           "media_py": media_py, "media_mt5": media_mt, "dif_abs": abs(media_py - media_mt),
           "dif_rel": abs(media_py - media_mt) / abs(media_py) if media_py else np.inf,
           "corr_r": m["r_py"].corr(m["r_mt5"]), "cercanas": float((dr <= tol).mean()), "cercanas_abs": float((dr <= MAX_DR).mean()),
           "dr_stops": float(dr[m["r_mt5"] < -0.9].mean()), "solo_python": len(py) - len(m), "solo_mt5": len(mt5) - len(m)}
    res["criterios"] = {
        "pares ≥ 90 %": min(res["emparejadas_py"], res["emparejadas_mt5"]) >= MIN_EMPAREJADAS,
        "R media ±20 % (o ±0,02)": res["dif_rel"] <= MAX_DIF_MEDIA or res["dif_abs"] <= MAX_DIF_ABS,
        "corr R ≥ 0,9": res["corr_r"] >= MIN_CORR,
        "≥ 90 % con |ΔR| ≤ máx(0,1; 20 % de R)": res["cercanas"] >= MIN_CERCANAS}
    res["pasa"] = all(res["criterios"].values())
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mt5_csv")
    ap.add_argument("--desde")
    ap.add_argument("--desfase", default="7h")
    a = ap.parse_args()
    print(p5(a.mt5_csv, a.desde, a.desfase))
