"""Prueba 4 y 5 del preregistro: ORB US100 con el simulador nuevo frente a `embudo.ftmo_2step`.
    python -m metodo.sim_ftmo.informe
"""
import numpy as np

from metodo import rapido as rp
from metodo.embudo import ftmo_2step
from metodo.sim_ftmo import simulador as sm

fechas, x = rp.cargar("metodo/v9/datos/US100_2019_m1.npz")
d = sm.dias_orb_us100(fechas, x, rp.atr_sesion(x))
neto = (d["r"] - d["coste"]).to_numpy()
print(f"ORB US100 2019-2026: {len(d)} ops, R bruta {d['r'].mean():+.3f}, coste {d['coste'].mean():.3f} R, "
      f"neta {neto.mean():+.3f}, MAE medio {d['mae'].mean():.2f} R")
for riesgo in (0.01, 0.02):
    viejo = ftmo_2step(neto, riesgo=riesgo, n=2000)
    nuevo = sm.cuenta_2step(d, riesgo=riesgo, n=2000)
    sin_intra = d.assign(mae=np.minimum(d["r"], 0))
    cierre = sm.cuenta_2step(sin_intra, riesgo=riesgo, n=2000)
    print(f"riesgo {riesgo:.0%}: ftmo_2step p_pasar {viejo['p_pasar']:.1%} ev {viejo['ev_cuota']:+.0f} € | "
          f"nuevo (solo cierre) {cierre['p_pasar']:.1%} ev {cierre['ev_cuota']:+.0f} € | "
          f"nuevo (intradía) {nuevo['p_pasar']:.1%} ev {nuevo['ev_cuota']:+.0f} € "
          f"retirado/cuota {nuevo['retirado_por_cuota']:.2f}")
