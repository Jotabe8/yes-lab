"""Simulador de cuenta FTMO 2-Step con pérdida intradía y coste real (fase 1 del motor mejor, 12-12-2026).

Preregistro: `metodo/sim_ftmo/PREREGISTRO.md`. Diferencias con `embudo.ftmo_2step` (que sigue siendo la criba rápida):
  - la pérdida diaria (5 %) y la máxima (10 %, estática) se miran con la peor excursión del día (MAE), no con el cierre;
  - los días mínimos (4) cuentan días con operación;
  - se remuestrean semanas enteras, no días sueltos;
  - el coste de cada día sale de la horquilla real de la entrada.

Entrada: tabla por día con operación: fecha, r (R bruta), mae (peor R durante la operación, ≤ 0), coste (R).
`dias_orb_us100(x, atr)` la calcula desde las matrices M1 de `metodo/v9/datos` con la misma lógica que `rapido._un_dia`.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from metodo import rapido as rp


def dias_orb_us100(fechas, x, atr, dist_atr: float = 0.15) -> pd.DataFrame:
    """r, mae y coste (en R) de cada día operado del ORB US100. r coincide con rapido.orb_r_python."""
    filas = []
    for i in range(len(x)):
        d, a = x[i], atr[i]
        if not np.isfinite(a) or a <= 0:
            continue
        r_ini = slice(rp.K_INI, rp.K_RANGO_FIN)
        if not np.isfinite(d[r_ini, 1]).all():
            continue
        o, c = d[rp.K_INI, 0], d[rp.K_RANGO_FIN - 1, 3]
        h, l = d[r_ini, 1].max(), d[r_ini, 2].min()
        ent = d[rp.K_RANGO_FIN, 0]
        if h - l <= 0 or not np.isfinite(o) or not np.isfinite(c) or not np.isfinite(ent):
            continue
        if abs(c - o) < 0.10 * (h - l):
            continue
        lado = 1.0 if c > o else -1.0
        dist = dist_atr * a
        stop = ent - lado * dist
        mae, r, salio, k_sal = 0.0, np.nan, False, rp.K_SALIDA
        for k in range(rp.K_RANGO_FIN, rp.K_SALIDA):
            if not np.isfinite(d[k, 1]):
                continue
            peor = d[k, 2] if lado > 0 else d[k, 1]
            mae = min(mae, lado * (peor - ent) / dist)
            if (lado > 0 and d[k, 2] <= stop) or (lado < 0 and d[k, 1] >= stop):
                if lado > 0:
                    px = stop if k == rp.K_RANGO_FIN else min(stop, d[k, 0])
                else:
                    px = stop if k == rp.K_RANGO_FIN else max(stop, d[k, 0])
                r, salio, k_sal = lado * (px - ent) / dist, True, k
                mae = min(mae, r)
                break
        if not salio:
            px = d[rp.K_SALIDA, 0]
            if not np.isfinite(px):
                continue
            r = lado * (px - ent) / dist
        spr = d[rp.K_RANGO_FIN, 4]
        filas.append((fechas[i], r, mae, (spr if np.isfinite(spr) else 0.0) / dist, lado, rp.K_RANGO_FIN, k_sal))
    return pd.DataFrame(filas, columns=["fecha", "r", "mae", "coste", "lado", "k_ent", "k_sal"])


def _semanas(dias: pd.DataFrame) -> list[np.ndarray]:
    d = dias.copy()
    d["fecha"] = pd.to_datetime(d["fecha"])
    sem = d["fecha"].dt.to_period("W")
    return [g[["r", "mae", "coste"]].to_numpy(float) for _, g in d.groupby(sem)]


def _fase(rng, semanas, riesgo, objetivo, min_dias=4, max_dias=750):
    """Una fase. Devuelve (superada, dias_con_operacion). Equity en fracción de la cuenta inicial."""
    eq, ops = 0.0, 0
    while ops < max_dias:
        for r, mae, coste in semanas[rng.integers(len(semanas))]:
            ops += 1
            neto, peor = (r - coste) * riesgo, (mae - coste) * riesgo
            if peor <= -0.05 or eq + peor <= -0.10:   # pérdida diaria / máxima con la operación abierta
                return False, ops
            eq += neto
            if eq >= objetivo and ops >= min_dias:
                return True, ops
    return False, ops


def aplicar_noticias(dias: pd.DataFrame, eventos: pd.DataFrame, ventana_min: int = 2) -> pd.DataFrame:
    """Fondeada Standard (T&C FTMO, ticket del 08-12): el beneficio de una operación abierta o cerrada a ±2 min de una
    noticia de alto impacto no cuenta. Se modela de forma prudente: esa operación pierde su ganancia (r > 0 pasa a 0)
    y conserva su pérdida. eventos: columnas fecha (aaaa-mm-dd) y hora ('HH:MM', hora de Nueva York)."""
    ev = eventos.copy()
    ev["fecha"] = pd.to_datetime(ev["fecha"]).dt.strftime("%Y-%m-%d")
    h = ev["hora"].str.split(":", expand=True).astype(int)
    ev["k"] = (h[0] - 7) * 60 + h[1]            # minuto desde las 07:00 NY, como las matrices M1
    por_dia = ev.groupby("fecha")["k"].apply(list).to_dict()
    d = dias.copy()
    fechas = pd.to_datetime(d["fecha"]).dt.strftime("%Y-%m-%d")
    cerca = [any(abs(k - e) <= ventana_min for e in por_dia.get(f, []) for k in (ke, ks))
             for f, ke, ks in zip(fechas, d["k_ent"], d["k_sal"])]
    d["noticia"] = cerca
    d.loc[d["noticia"] & (d["r"] > 0), "r"] = 0.0
    return d


def max_dias_sin_operar(dias: pd.DataFrame) -> int:
    """Hueco más largo (días naturales) entre dos operaciones de la historia. FTMO cierra la cuenta a los 30 días sin
    operar (cl. 13.2.3) y cada fase debe activarse en 30 días (cl. 5.8.4): si es > 30 la serie no es operable tal cual."""
    f = pd.to_datetime(dias["fecha"]).sort_values()
    return int(f.diff().dt.days.max()) if len(f) > 1 else 0


def cuenta_2step(dias: pd.DataFrame, riesgo: float = 0.01, cuota: float = 540.0, capital: float = 100_000,
                 meses_fondeada: int = 12, reparto: float = 0.8, n: int = 2000, semilla: int = 0,
                 dias_fondeada: pd.DataFrame | None = None) -> dict:
    """p_pasar, ev_cuota (€ por cuota) y retiro por € de cuota. Fondeada: 21 días de calendario ≈ 4 semanas/mes."""
    rng = np.random.default_rng(semilla)
    semanas = _semanas(dias)
    sem_f = _semanas(dias_fondeada) if dias_fondeada is not None else semanas
    pasa, cobros = 0, np.zeros(n)
    for i in range(n):
        if not all(_fase(rng, semanas, riesgo, obj)[0] for obj in (0.10, 0.05)):
            continue
        pasa += 1
        eq, total, devuelta = 0.0, 0.0, False
        for _ in range(meses_fondeada):
            quemada = False
            for _ in range(4):
                for r, mae, coste in sem_f[rng.integers(len(sem_f))]:
                    if (mae - coste) * riesgo <= -0.05 or eq + (mae - coste) * riesgo <= -0.10:
                        quemada = True
                        break
                    eq += (r - coste) * riesgo
                if quemada:
                    break
            if quemada:
                break
            if eq > 0:
                total += eq * capital * reparto + (0 if devuelta else cuota)
                devuelta, eq = True, 0.0
        cobros[i] = total
    ev = float(cobros.mean() - cuota)
    return {"p_pasar": pasa / n, "ev_cuota": ev, "retirado_por_cuota": float(cobros.mean() / cuota)}
