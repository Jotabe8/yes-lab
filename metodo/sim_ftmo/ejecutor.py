"""Ejecutor del embudo (D del motor mejor): un comando, un veredicto PASA / DESCARTA con las razones.

Orden: 1) preregistro válido (si no, ni se mira); 2) embudo P0-P4 (`metodo.embudo.embudo`) con origen y nº de pruebas
sacados del preregistro; 3) walk-forward; 4) simulador FTMO nuevo: la EV por cuota con la serie real debe ser > 0 y
superar a la misma serie con media 0; 5) hueco máximo sin operar ≤ 30 días. P5 (Strategy Tester) y P6 (incubación)
siguen siendo de Jorge: el ejecutor solo dice "listo para escribir el EA".

    from metodo.sim_ftmo.ejecutor import correr
    v = correr("idea/PREREGISTRO.md", ops, corte_oos="2023-01-01", dias=dias)   # ops: fecha, r_bruto, coste_r
    print(v)
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from metodo.cesta import cesta
from metodo.embudo import embudo
from metodo.sim_ftmo import preregistro, simulador, walk_forward as wf


@dataclass
class Veredicto:
    pasa: bool
    motivos: list = field(default_factory=list)   # (puerta, ok, detalle)
    texto_embudo: str = ""

    def __str__(self) -> str:
        filas = [f"{'OK ' if ok else 'NO '} {n:<26} {d}" for n, ok, d in self.motivos]
        filas.append("VEREDICTO: " + ("PASA: listo para escribir el EA (queda P5 y P6)" if self.pasa else "DESCARTAR"))
        return "\n".join(filas)


def correr(ruta_prereg, ops: pd.DataFrame, corte_oos: str, dias: pd.DataFrame | None = None,
           variantes: dict | None = None, riesgo: float = 0.01, cuota: float = 540.0, n_sim: int = 1000,
           miembros: dict | None = None, implicaciones: dict | None = None, **kw_embudo) -> Veredicto:
    """ops: fecha, r_bruto, coste_r. dias: fecha, r, mae, coste (si falta, se usa mae = min(r, 0)).
    variantes: {nombre: ops} para el walk-forward (si falta, la regla fija es su única variante).
    Si el preregistro trae `## Cesta`, `miembros` = {nombre: ops} debe tener exactamente esos nombres: se juzgan juntos
    (metodo.cesta), con la previa más baja y el riesgo repartido. Si trae `## Historia`, su t va al embudo como
    t_historia. `implicaciones` = {nombre: t}: solo valen los nombres escritos en Predicciones del preregistro."""
    ficha, fallos = preregistro.comprobar(ruta_prereg)
    if fallos:
        return Veredicto(False, [("preregistro", False, "; ".join(fallos))])
    motivos = [("preregistro", True, f"origen {ficha['origen']}, {ficha['n_variantes']} variantes")]

    origen, riesgo_op = ficha["origen"], riesgo
    if ficha["miembros"]:
        try:
            ops, origen = cesta(miembros or {}, list(ficha["miembros"]), ficha["miembros"])
        except ValueError as e:
            return Veredicto(False, motivos + [("cesta", False, str(e))])
        riesgo_op = riesgo / len(ficha["miembros"])
        motivos.append(("cesta", True, f"{len(ficha['miembros'])} miembros, origen más bajo: {origen}"))
    if ficha["t_historia"] is not None:
        kw_embudo.setdefault("t_historia", ficha["t_historia"])
    if implicaciones:
        extra = sorted(set(implicaciones) - set(ficha["nombres_predicciones"]))
        if extra:
            return Veredicto(False, motivos + [("implicaciones", False,
                             f"no están preregistradas como '- nombre: ...' en Predicciones: {extra}")])
        kw_embudo["implicaciones"] = implicaciones

    res = embudo(ops, n_pruebas=max(ficha["n_variantes"], 1), corte_oos=corte_oos, riesgo=riesgo_op, cuota=cuota,
                 origen=origen, **kw_embudo)
    motivos.append(("embudo P0-P4", res.pasa, "ver texto del embudo"))

    w = wf.walk_forward(variantes or {"regla": ops})
    motivos.append(("walk-forward", w["pasa"], f"OOS {w['media']:+.3f} R/op, t {w['t']:.2f}, "
                    f"{w['años_positivos']:.0%} de años positivos ({w['n']} ops)"))

    if dias is None:
        dias = pd.DataFrame({"fecha": ops["fecha"], "r": ops["r_bruto"], "mae": np.minimum(ops["r_bruto"], 0),
                             "coste": ops["coste_r"]})
    real = simulador.cuenta_2step(dias, riesgo=riesgo, cuota=cuota, n=n_sim)
    sin = dias.assign(r=dias["r"] - (dias["r"] - dias["coste"]).mean(), mae=lambda d: np.minimum(d["r"], 0))
    ctl = simulador.cuenta_2step(sin, riesgo=riesgo, cuota=cuota, n=n_sim)
    motivos.append(("simulador FTMO", real["ev_cuota"] > max(0.0, ctl["ev_cuota"]),
                    f"p pasar {real['p_pasar']:.0%}, EV {real['ev_cuota']:+.0f} €, retirado/cuota "
                    f"{real['retirado_por_cuota']:.2f}; control sin edge {ctl['ev_cuota']:+.0f} €"))

    hueco = simulador.max_dias_sin_operar(dias)
    motivos.append(("actividad ≤ 30 días", hueco <= 30, f"hueco máximo {hueco} días naturales sin operar"))
    return Veredicto(all(ok for _, ok, _ in motivos), motivos, str(res))
