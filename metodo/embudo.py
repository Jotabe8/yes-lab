"""Embudo de pruebas para cribar ideas de EA en minutos (ver metodo/METODO.md).

Entrada mínima: una serie de operaciones con su fecha de cierre y su resultado en R
(bruto, antes de costes) y el coste de ida y vuelta de cada operación en R.

    import pandas as pd
    from metodo.embudo import embudo
    ops = pd.DataFrame({"fecha": fechas, "r_bruto": r, "coste_r": coste})
    embudo(ops, n_pruebas=12, corte_oos="2023-01-01", placebo=lambda s: sim(seed=s))

`placebo(semilla)` debe devolver las R brutas de la misma estrategia con la dirección
(o la hora de entrada) aleatoria y las mismas salidas; si no se pasa, se omite esa puerta.

`paseo(semilla)` debe devolver las R brutas del MISMO backtest corrido sobre velas de paseo
aleatorio (`metodo.sinteticos.velas_paseo`). Si sale ventaja ahí, la fabrica el motor.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from statistics import NormalDist

import numpy as np
import pandas as pd

from metodo.robustez import dsr, min_trl, pbo, psr, spa
from metodo.sinteticos import prueba_motor
from metodo.hipotesis import (FACTOR_PUBLICACION, MIN_POSTERIOR, MIN_T_ALFA, MIN_T_IMPLICACION, PREVIA, RIVALES,
                              antes_despues, esperado_tras_publicar, expansion, posterior, t_para_posterior)

# Umbrales de las puertas. Cambiarlos aquí, nunca a mitad de una prueba.
MIN_OPS_AÑO = 40          # menos operaciones no sirven para pasar un reto en semanas
MAX_COSTE_R = 0.10        # coste medio por operación en R
MIN_T_CONFIRMA = 1.0      # con t_historia=, t mínimo de la propia serie para usar la historia larga (04-12-2026)
MIN_BRUTO_VS_COSTE = 3.0  # el bruto debe ser al menos 3 veces el coste
MIN_AÑOS_POSITIVOS = 0.6  # fracción de años con neto > 0
MIN_DOBLE_COSTE = 0.0     # neto con costes al doble debe seguir > 0
MIN_T_OOS = 1.0           # t mínimo del fuera de muestra (calibrado en pruebas/calibrar_puertas.py, 04-12-2026)
MAX_P_SPA = 0.05          # p-valor SPA (solo aviso: calibrado 11-11-2026, el ORB real da p 0,09-0,12
                          # con 43 variantes; el SPA tiene poca potencia con muchas variantes malas)
MAX_PBO = 0.5             # PBO por encima: elegir la mejor variante no sirve fuera de muestra
AVISO_PBO = 0.2           # entre 0,2 y 0,5: sospechoso (aviso)


def t_stat(r: np.ndarray) -> float:
    r = np.asarray(r, float)
    if len(r) < 2 or r.std(ddof=1) == 0:
        return 0.0
    return float(r.mean() / r.std(ddof=1) * np.sqrt(len(r)))


def t_agrupado(r: np.ndarray, grupos) -> float:
    """t de la media con error estándar robusto por grupos (semana, fecha...).

    Operaciones del mismo grupo (varios mercados correlacionados que se disparan el mismo día o
    la misma semana) no son independientes: contarlas como tales infla el t. Error estándar de
    clúster: sqrt(sum_g (S_g - n_g*m)^2) / N, con S_g la suma de R del grupo. Con un grupo por
    operación coincide con t_stat. Calibrado 17-11-2026: reversión DZ (ES/NQ/RTY/YM) t 9,42 por
    operación → 5,67 por semana.
    """
    r = np.asarray(r, float)
    g = pd.Series(np.asarray(grupos))
    if len(r) < 2 or g.nunique() < 2:
        return 0.0
    m = r.mean()
    dev = pd.Series(r - m).groupby(g.to_numpy()).sum().to_numpy()
    se = np.sqrt(np.sum(dev ** 2)) / len(r)
    return float(m / se) if se > 0 else 0.0


def t_requerido(n_pruebas: int, alfa: float = 0.05) -> float:
    """t mínimo (una cola) tras corregir por el número de variantes probadas (Bonferroni).

    1 prueba → 1,64; 10 → 2,58; 100 → 3,29; 1.000 → 3,89. Contar TODAS las variantes
    miradas (parámetros, mercados, horarios), no solo la que se presenta.
    """
    return NormalDist().inv_cdf(1 - alfa / max(1, n_pruebas))


def drawdown_max(r: np.ndarray) -> float:
    eq = np.cumsum(r)
    return float(np.max(np.maximum.accumulate(np.r_[0, eq])[1:] - eq, initial=0.0))


def montecarlo_dd(r: np.ndarray, n: int = 5000, semilla: int = 0) -> dict:
    """Remuestrea el orden de las operaciones; devuelve percentiles del DD máximo en R."""
    rng = np.random.default_rng(semilla)
    r = np.asarray(r, float)
    dds = np.array([drawdown_max(rng.permutation(r)) for _ in range(n)])
    return {"dd_p50": float(np.percentile(dds, 50)), "dd_p95": float(np.percentile(dds, 95))}


def ftmo_2step(r_dia: np.ndarray, riesgo: float = 0.01, cuota: float = 540.0,
               capital: float = 100_000, meses_fondeada: int = 12, reparto: float = 0.8,
               n: int = 4000, semilla: int = 0) -> dict:
    """EV aproximado por cuota de un 2-Step FTMO remuestreando DÍAS de R (no operaciones).

    Reto: +10 %, verificación: +5 %, sin límite de tiempo, pérdida diaria 5 % y total 10 %
    estáticas. Fondeada: retiro mensual del beneficio por encima del inicial, 80 %, cuota
    devuelta con el primer retiro. Es una criba rápida: el simulador de referencia es
    cartera/equilibrio.py en el PC de Jorge.
    """
    rng = np.random.default_rng(semilla)
    r_dia = np.asarray(r_dia, float)
    pasa, cobros = 0, np.zeros(n)
    for i in range(n):
        ok = True
        for objetivo in (0.10, 0.05):
            eq, dias = 0.0, 0
            while True:
                d = rng.choice(r_dia) * riesgo
                dias += 1
                if d <= -0.05 or eq + d <= -0.10 or dias > 750:
                    ok = False
                    break
                eq += d
                if eq >= objetivo and dias >= 4:
                    break
            if not ok:
                break
        if not ok:
            continue
        pasa += 1
        eq, total, devuelta = 0.0, 0.0, False
        for _ in range(meses_fondeada):
            quemada = False
            for _ in range(21):
                d = rng.choice(r_dia) * riesgo
                if d <= -0.05 or eq + d <= -0.10:
                    quemada = True
                    break
                eq += d
            if quemada:
                break
            if eq > 0:
                total += eq * capital * reparto + (0 if devuelta else cuota)
                devuelta, eq = True, 0.0
        cobros[i] = total
    return {"p_pasar": pasa / n, "ev_cuota": float(cobros.mean() - cuota)}


@dataclass
class Resultado:
    puertas: list = field(default_factory=list)  # (nombre, ok, detalle, bloquea)

    def add(self, nombre, ok, detalle, bloquea=True):
        self.puertas.append((nombre, bool(ok), detalle, bloquea))

    @property
    def pasa(self):
        return all(ok for _, ok, _, bloquea in self.puertas if bloquea)

    def __str__(self):
        filas = [f"{'OK ' if ok else ('NO ' if b else 'ojo')} {n:<28} {d}" for n, ok, d, b in self.puertas]
        filas.append("VEREDICTO: " + ("sigue al siguiente paso" if self.pasa else "DESCARTAR"))
        return "\n".join(filas)


def embudo(ops: pd.DataFrame, n_pruebas: int, corte_oos: str, placebo=None,
           n_placebo: int = 200, riesgo: float = 0.01, cuota: float = 540.0,
           ev_control: float | None = None, variantes: pd.DataFrame | None = None,
           paseo=None, n_paseo: int = 20, agrupar: str | None = "W",
           familia: str | None = None, regla: dict | None = None,
           origen: str | None = None, implicaciones: dict | None = None,
           efecto_publicado: float | None = None, fecha_publicacion: str | None = None,
           factores: pd.DataFrame | None = None, rivales: dict | None = None,
           t_historia: float | None = None) -> Resultado:
    """Aplica las puertas P0-P4 de METODO.md y devuelve el veredicto.

    ops: columnas fecha (datetime), r_bruto (R antes de costes), coste_r (R por operación).
    ev_control: EV/cuota de un control externo (opcional). Siempre se compara además con la
    misma serie con media 0, simulada igual. La EV se calcula con la media recortada en
    (t_requerido - 1,64) errores estándar: lo que queda tras descontar la suerte de buscar.
    paseo: función semilla -> R brutas del mismo backtest sobre velas de paseo aleatorio
    (metodo.sinteticos.velas_paseo). Puerta P1 "motor sin sesgo": R media ≈ 0.
    variantes: matriz días × variantes con los R NETOS diarios de TODAS las variantes miradas
    (ver robustez.matriz_diaria). Si se pasa, P3 añade SPA/StepM, PBO y Deflated Sharpe.
    agrupar: frecuencia de pandas para el t robusto por grupos ("W" = semana, "D" = día, None =
    por operación). Todas las puertas de t y el recorte de la EV usan el t agrupado: así una
    cartera de mercados correlacionados no cuenta como independientes sus operaciones del mismo día.
    familia/regla: si se pasa `familia`, la prueba se apunta en el libro de pruebas
    (metodo/libro_pruebas.py) y n_pruebas pasa a ser el máximo entre el dado y el del libro.

    Hipótesis (29-11-2026, metodo/hipotesis.py, cómo investigan los papers):
    origen: 'publicada' o 'propia'. P4 exige probabilidad posterior ≥ 80 % (Harvey 2017) con el t agrupado.
    implicaciones: {nombre: t} de las predicciones del mecanismo preregistradas en P0 (dosis-respuesta,
    ventana, mercado donde debe ser mayor...). P1 exige al menos una con t ≥ 2.
    efecto_publicado: R/op del paper en su mercado. P0 exige efecto × 0,42 (McLean-Pontiff) ≥ 3 × coste.
    fecha_publicacion: P3 añade (aviso) el resultado antes y después de publicarse.
    factores: DataFrame diario (índice comprado, sistemas vivos). P4 exige alfa de expansión con t ≥ 1,64.
    rivales: {explicación rival: True si se descartó}; claves de hipotesis.RIVALES. Aviso con las pendientes.

    Auditoría del embudo (04-12-2026):
    origen='extension': la misma regla de un sistema que ya pasó P4, en otro mercado (previa 15 %, t 2,50).
    t_historia: t de la misma regla con historia diaria larga TRAS publicarse (hipotesis.t_tras_publicar).
    La posterior usa el mayor de t_historia y el t propio, solo si aquí el neto es > 0 con t ≥ 1.
    Para cestas preregistradas de varias ventajas pequeñas, ver metodo/cesta.py.
    """
    ops = ops.sort_values("fecha").reset_index(drop=True)
    ops["fecha"] = pd.to_datetime(ops["fecha"])
    neto = (ops.r_bruto - ops.coste_r).to_numpy()
    neto2 = (ops.r_bruto - 2 * ops.coste_r).to_numpy()
    años = (ops.fecha.iloc[-1] - ops.fecha.iloc[0]).days / 365.25 or 1
    res = Resultado()
    grupos = (ops.fecha.dt.to_period(agrupar).astype(str).to_numpy() if agrupar
              else np.arange(len(ops)))

    def tg(mascara=None):
        if mascara is None:
            return t_agrupado(neto, grupos)
        return t_agrupado(neto[mascara], grupos[mascara])

    if familia is not None:
        from metodo.libro_pruebas import apuntar, contar
        apuntar(familia, regla or {}, ops.assign(r_neto=neto))
        n_libro = contar(familia)
        if n_libro > n_pruebas:
            res.add("libro de pruebas", True, f"n_pruebas {n_pruebas} → {n_libro} (libro de '{familia}')",
                    bloquea=False)
            n_pruebas = n_libro

    else:
        # v17 (20-11-2026): el libro no se había usado ni una vez desde el PR #52. Sin él, n_pruebas se cuenta a mano
        # y en la cohorte de 4.284 reglas reales el recorte con n=10 prometía t 2,6 fuera y salió 0,9; con el N real
        # de lo mirado (4.284) prometía 1,0. Aviso, no bloquea.
        res.add("libro de pruebas", False, f"sin familia=: n_pruebas {n_pruebas} contado a mano; contar TODO lo mirado "
                "(cada casilla de un mapa, mercado y parámetro)", bloquea=False)

    # P0-P1: frecuencia y coste
    ops_año = len(ops) / años
    res.add("frecuencia", ops_año >= MIN_OPS_AÑO, f"{ops_año:.0f} ops/año (mín {MIN_OPS_AÑO})")
    coste = ops.coste_r.mean()
    bruto = ops.r_bruto.mean()
    res.add("coste en R", coste <= MAX_COSTE_R, f"{coste:.3f} R/op (máx {MAX_COSTE_R})")
    res.add("bruto vs coste", bruto >= MIN_BRUTO_VS_COSTE * coste,
            f"bruto {bruto:+.3f} R = {bruto / coste if coste else np.inf:.1f}× coste")

    if efecto_publicado is not None:
        esp = esperado_tras_publicar(efecto_publicado)
        res.add("publicado tras recorte", esp >= MIN_BRUTO_VS_COSTE * coste,
                f"{efecto_publicado:+.3f} × {FACTOR_PUBLICACION} = {esp:+.3f} R vs 3× coste {MIN_BRUTO_VS_COSTE * coste:.3f}")

    # P1: placebo con las mismas salidas
    if placebo is not None:
        medias = np.array([np.mean(placebo(s)) for s in range(n_placebo)])
        p95 = float(np.percentile(medias, 95))
        res.add("supera placebo p95", bruto > p95, f"bruto {bruto:+.3f} vs p95 {p95:+.3f}")

    # P1: el motor no fabrica ventaja en un paseo aleatorio (mismo código, velas sintéticas)
    if paseo is not None:
        pm = prueba_motor([paseo(s) for s in range(n_paseo)], coste_r=coste)
        res.add("motor en paseo aleatorio", pm["pasa"], pm["detalle"])

    # P1: predicciones del mecanismo, además del dinero
    if implicaciones:
        mejor = max(implicaciones.items(), key=lambda kv: kv[1])
        res.add("implicaciones del mecanismo", mejor[1] >= MIN_T_IMPLICACION,
                ", ".join(f"{k} t {v:.2f}" for k, v in implicaciones.items()) + f" (mín una ≥ {MIN_T_IMPLICACION})")
    else:
        res.add("implicaciones del mecanismo", False, "sin implicaciones=: preregistrar ≥ 2 predicciones del "
                "mecanismo además del dinero", bloquea=False)

    # P2: neto, costes al doble, estabilidad por años
    dentro = ops.fecha < pd.Timestamp(corte_oos)
    res.add("neto ajuste > 0", neto[dentro].mean() > 0,
            f"{neto[dentro].mean():+.3f} R/op, t {tg(dentro.to_numpy()):.2f} (por op {t_stat(neto[dentro]):.2f})")
    res.add("coste ×2 > 0", neto2.mean() > MIN_DOBLE_COSTE, f"{neto2.mean():+.3f} R/op")
    por_año = pd.Series(neto).groupby(ops.fecha.dt.year).sum()
    frac = (por_año > 0).mean()
    res.add("años positivos", frac >= MIN_AÑOS_POSITIVOS,
            f"{(por_año > 0).sum()}/{len(por_año)} años")

    hechas = rivales or {}
    pend = [k for k in RIVALES if not hechas.get(k)]
    res.add("explicaciones rivales", not pend, "pendientes: " + ", ".join(pend) if pend else "todas descartadas",
            bloquea=False)

    # P3: fuera de muestra con t corregido por número de pruebas
    oos = neto[~dentro]
    t_oos = tg((~dentro).to_numpy()) if len(oos) > 1 else 0.0
    t_req = t_requerido(n_pruebas)
    t_tot, t_op = tg(), t_stat(neto)
    res.add("fuera de muestra", len(oos) > 30 and oos.mean() > 0 and t_oos >= MIN_T_OOS,
            f"{oos.mean() if len(oos) else 0:+.3f} R/op, n {len(oos)}, t {t_oos:.2f}")
    res.add("t total corregido", t_tot >= t_req,
            f"t {t_tot:.2f} (por op {t_op:.2f}) vs {t_req:.2f} ({n_pruebas} pruebas); aviso, lo decide la EV recortada",
            bloquea=False)

    if fecha_publicacion is not None:
        ad = antes_despues(ops.fecha, neto, fecha_publicacion)
        res.add("antes / después de publicar", ad["n_despues"] > 30 and ad["despues"] > 0,
                f"antes {ad['antes']:+.3f} R (n {ad['n_antes']}), después {ad['despues']:+.3f} R "
                f"(n {ad['n_despues']}, t {ad['t_despues']:.2f}), ratio {ad['ratio']:.2f} vs {FACTOR_PUBLICACION} esperado",
                bloquea=False)

    # P3 (robustez): PSR y operaciones mínimas siempre; SPA, PBO y DSR si hay matriz de variantes
    trl = min_trl(neto)
    if t_tot > 0 and t_op > t_tot:       # con operaciones agrupadas hacen falta más
        trl *= (t_op / t_tot) ** 2
    res.add("PSR / ops mínimas", psr(neto) >= 0.95,
            f"PSR {psr(neto):.1%}; hacen falta {trl:.0f} ops ({trl / ops_año * 12:.0f} meses) para fiarse"
            if np.isfinite(trl) else f"PSR {psr(neto):.1%}; Sharpe ≤ 0", bloquea=False)
    if variantes is not None and variantes.shape[1] >= 2:
        sp = spa(variantes)
        aviso = "" if variantes.shape[1] >= n_pruebas else f" (ojo: matriz con {variantes.shape[1]} < {n_pruebas} pruebas)"
        res.add("SPA mejor de N", sp["p_spa"] <= MAX_P_SPA,
                f"p {sp['p_spa']:.3f} con {sp['n_variantes']} variantes; mejor {sp['mejor']} "
                f"{sp['media_mejor']:+.3f} R/día; StepM: {', '.join(sp['superiores']) or 'ninguna'}{aviso}",
                bloquea=False)
        # v17: la media de TODAS las variantes predice el fuera de la familia mucho mejor que su mejor variante
        # (Spearman 0,40-0,60 frente a 0,02-0,42 en 102 familias reales, dos cortes). Aviso: una ventaja estrecha
        # y real (el ORB US100 dentro de "ORB en todos los mercados") puede tener media ≈ 0.
        tv = variantes.apply(lambda c: t_stat(c.to_numpy()))
        res.add("media de la familia", tv.mean() > 0,
                f"t medio de las {len(tv)} variantes {tv.mean():+.2f} ({(tv > 0).mean():.0%} > 0) vs mejor {tv.max():+.2f}",
                bloquea=False)
        pb = pbo(variantes)
        res.add("PBO (CSCV)", pb["pbo"] <= MAX_PBO,
                f"{pb['pbo']:.0%} ({'bien' if pb['pbo'] <= AVISO_PBO else 'sospechoso' if pb['pbo'] <= MAX_PBO else 'sobreajuste'}); "
                f"Sharpe/día de la elegida {pb['metrica_in_mejor']:.3f} dentro → {pb['metrica_oos_mejor']:.3f} fuera")
        # DSR en la MISMA unidad que la matriz (días del calendario común, 0 sin operar). Antes se pasaba la
        # serie por operación contra la varianza de Sharpe diarios: con estrategias que no operan cada día
        # el listón quedaba ~sqrt(fracción de días operados) más bajo (auditoría v4, 13-11-2026).
        neto_dia = (pd.Series(neto, index=ops.fecha.dt.normalize()).groupby(level=0).sum()
                    .reindex(variantes.index).fillna(0.0).to_numpy())
        d = dsr(neto_dia, n_pruebas, matriz=variantes)
        res.add("Deflated Sharpe", d >= 0.95, f"{d:.1%} (≥ 95 % deseable, en días)", bloquea=False)

    # P4: Monte Carlo y EV por cuota con la media recortada por el número de pruebas (haircut),
    # frente al control: la misma serie con media 0 (misma frecuencia y volatilidad, sin edge).
    mc = montecarlo_dd(neto)
    se = neto.std(ddof=1) / np.sqrt(len(neto))
    if t_tot > 0 and t_op > t_tot:       # error estándar efectivo con operaciones agrupadas
        se *= t_op / t_tot
    recorte = (t_req - NormalDist().inv_cdf(0.95)) * se
    dias = pd.Series(neto).groupby(ops.fecha.dt.date)
    n_dia = dias.size().to_numpy()
    r_dia = dias.sum().to_numpy() - recorte * n_dia
    r_ctl = dias.sum().to_numpy() - neto.mean() * n_dia
    ev = ftmo_2step(r_dia, riesgo=riesgo, cuota=cuota)
    ctl = ftmo_2step(r_ctl, riesgo=riesgo, cuota=cuota)
    umbral = max(ctl["ev_cuota"], ev_control if ev_control is not None else -np.inf)
    res.add("EV/cuota 2-Step recortada", ev["ev_cuota"] > umbral,
            f"{ev['ev_cuota']:+.0f} € con {neto.mean() - recorte:+.3f} R/op (p pasar {ev['p_pasar']:.0%})"
            f" vs control sin edge {ctl['ev_cuota']:+.0f} €, DD p95 {mc['dd_p95']:.1f} R")

    # P4: lo que aporta frente a lo que ya tenemos (regresión de expansión, no solo correlación)
    if factores is not None:
        r_d = pd.Series(neto, index=ops.fecha.dt.normalize()).groupby(level=0).sum()
        f = factores.copy()
        f.index = pd.to_datetime(f.index).normalize()
        f = f.reindex(r_d.index.union(f.index)).fillna(0.0)
        ex = expansion(r_d.reindex(f.index).fillna(0.0), f)
        res.add("alfa de expansión", ex["alfa"] > 0 and ex["t_alfa"] >= MIN_T_ALFA,
                f"alfa {ex['alfa']:+.4f} R/día, t {ex['t_alfa']:.2f} (NW), betas {ex['betas']}, R² {ex['r2']:.2f}")

    # P4: probabilidad posterior según el origen de la idea (Harvey 2017)
    if origen is not None:
        t_post, fuente = t_tot, "t"
        if t_historia is not None:
            confirma = neto.mean() > 0 and t_tot >= MIN_T_CONFIRMA
            res.add("historia larga confirmada aquí", confirma,
                    f"t historia {t_historia:.2f}; aquí neto {neto.mean():+.3f} R/op con t {t_tot:.2f} "
                    f"(mín {MIN_T_CONFIRMA})")
            if confirma and t_historia > t_tot:
                t_post, fuente = t_historia, "t historia"
        pp = posterior(t_post, origen)
        res.add("posterior por origen", pp >= MIN_POSTERIOR,
                f"{pp:.0%} con {fuente} {t_post:.2f} y previa {PREVIA[origen]:.0%} ({origen}); hace falta t "
                f"{t_para_posterior(origen):.2f} para {MIN_POSTERIOR:.0%}")
    else:
        res.add("posterior por origen", False, "sin origen=: 'publicada' (previa 5 %), 'propia' (2 %) o "
                "'extension' (15 %)", bloquea=False)
    return res
