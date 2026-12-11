"""Herramientas para la parte de la HIPÓTESIS, tomadas de cómo investigan los papers (29-11-2026).

Informe: /mnt/project-files/metodo-papers/INFORME.md. El laboratorio ya igualaba a un buen paper en la parte
estadística (placebo, nulos, SPA/PBO/DSR, libro). Le faltaba interrogar el mecanismo:

- posterior(): probabilidad de que la ventaja sea real según el origen de la idea (Harvey 2017, p-valor
  bayesianizado con el factor de Bayes mínimo exp(-t²/2)). Las previas salen de nuestro registro (fijadas a mano).
- monotonia(): prueba MR de Patton y Timmermann (2010). Si el mecanismo dice "más flujo, más efecto", el
  efecto debe crecer en todos los quintiles de la variable, no solo superar un umbral elegido.
- esperado_tras_publicar() / replica_ok() / antes_despues(): McLean y Pontiff (2016). Tras publicarse, un
  efecto rinde de media un 42 % de lo publicado; antes de adaptar, reproducir la cifra original.
- expansion(): regresión de expansión (spanning). Alfa diario de la serie nueva frente al índice comprado y
  los sistemas vivos, con Newey-West. Un sistema poco correlado puede no aportar nada.
- RIVALES: explicaciones rivales que todo resultado positivo debe descartar (P2).
"""
from __future__ import annotations

from math import exp

import numpy as np
import pandas as pd

# Previas por origen (29-11-2026). Registro v3 (103 familias) + reversión DZ: aprobadas 3 de ~60 ideas
# publicadas con mecanismo (ORB US100, ORB en juego, reversión DZ) ≈ 5 %; 0 de ~45 propias (folklore, gurú,
# minería, mecanismo propio, datos) → Laplace 1/47 ≈ 2 %. Se fijan a mano: la columna `origen` del registro no
# separa bien (el ORB US100, adaptado de Zarattini y Aziz, figura como 'mecanismo'). Revisar al cerrar cada ronda.
# 04-12-2026: tercera previa, "extension" = la MISMA regla de un sistema que ya pasó P4 (F), sin cambiar
# parámetros, en otro mercado o sitio. Registro: 10 extensiones del ORB/reversión (ORB en 11 mercados, aperturas
# ajenas, acciones en juego, GER40, cripto, Asia, en juego, reversión → Europa, ORB en 8 monedas, en juego en MCL):
# 1 llegó a F (en juego) y ~6 tenían bruto real. Con la misma definición que las otras (llegar a F), Laplace
# (1+1)/(10+2) ≈ 17 %;
# se fija en 15 % por prudencia. Pide t 2,50 para 80 % (frente a 2,94 publicada).
PREVIA = {"publicada": 0.05, "propia": 0.02, "extension": 0.15}
MIN_POSTERIOR = 0.80      # antes de P5
FACTOR_PUBLICACION = 0.42  # McLean y Pontiff (2016): −58 % tras publicarse
TOL_REPLICA = 0.25         # la réplica del paper debe quedar a ±25 % de su cifra
MIN_T_IMPLICACION = 2.0    # al menos una implicación del mecanismo con t ≥ 2 (P1)
MIN_T_ALFA = 1.64          # alfa de expansión (P4)

RIVALES = {
    "beta o deriva": "regresión de la serie diaria sobre el índice (expansion); comprar los mismos días",
    "timing de volatilidad": "nulo GARCH o de régimen (sinteticos.velas_nulo)",
    "rebote bid-ask o precio rancio": "entrar una vela después; precios bid/ask, no medios ni de Yahoo",
    "horario o DST": "resultado por mes con cambio de hora y sin él; hora servidor = NY+7",
    "régimen único": "resultado por años y sin el mejor año",
    "lookahead": "sinteticos.sin_fuga sobre la señal",
    "stop mal recorrido": "el stop se mira vela a vela con huecos (nunca max(R, -1))",
}


def posterior(t: float, origen: str | None = None, previa: float | None = None) -> float:
    """Probabilidad posterior de que el efecto sea real (cota superior: el factor de Bayes mínimo es el más
    favorable a la alternativa). `t` es el t agrupado de toda la muestra; `origen` 'publicada' o 'propia'."""
    if previa is None:
        if origen not in PREVIA:
            raise ValueError(f"origen debe ser uno de {list(PREVIA)}")
        previa = PREVIA[origen]
    if t <= 0:
        return 0.0
    momios = previa / (1 - previa) / exp(-t * t / 2)
    return float(momios / (1 + momios))


def t_para_posterior(origen: str, objetivo: float = MIN_POSTERIOR) -> float:
    """t mínimo para llegar a `objetivo` con la previa de ese origen."""
    p = PREVIA[origen]
    momios = objetivo / (1 - objetivo) / (p / (1 - p))
    return float(np.sqrt(2 * np.log(momios)))


def monotonia(x, r, n_grupos: int = 5, grupos=None, reps: int = 1000, semilla: int = 0,
              creciente: bool = True) -> dict:
    """Prueba MR (Patton-Timmermann 2010): H0 'no es estrictamente monótono' contra H1 'la R media crece en
    todos los saltos entre cuantiles de x'. Ojo: incluye la zona donde el
    mecanismo predice efecto nulo; si la predicción es 'crece y luego se aplana', preregistrar el rango. Estadístico J = mín de las diferencias entre cuantiles vecinos;
    p por bootstrap centrado, remuestreando `grupos` (p. ej. semanas) para respetar la dependencia.
    Devuelve medias por cuantil, J y p (p ≤ 0,05: monótono)."""
    x, r = np.asarray(x, float), np.asarray(r, float)
    if not creciente:
        r = -r
    grupos = np.arange(len(r)) if grupos is None else np.asarray(grupos)
    cortes = np.quantile(x, np.linspace(0, 1, n_grupos + 1)[1:-1])
    q = np.searchsorted(cortes, x, side="right")
    # sumas y cuentas por (grupo, cuantil): el bootstrap remuestrea grupos enteros sin tocar las filas
    _, g = np.unique(grupos, return_inverse=True)
    G = g.max() + 1
    suma = np.zeros((G, n_grupos))
    cuenta = np.zeros((G, n_grupos))
    np.add.at(suma, (g, q), r)
    np.add.at(cuenta, (g, q), 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        m = suma.sum(0) / cuenta.sum(0)
    d = np.diff(m)
    J = float(np.min(d))
    rng = np.random.default_rng(semilla)
    w = rng.multinomial(G, np.full(G, 1 / G), size=reps)          # veces que sale cada grupo
    with np.errstate(invalid="ignore", divide="ignore"):
        mb = (w @ suma) / (w @ cuenta)
    db = np.diff(mb, axis=1)
    ok = np.all(np.isfinite(db), axis=1)
    Js = np.min(db[ok] - d, axis=1)
    p = float(np.mean(Js >= J)) if ok.any() else 1.0
    signo = 1 if creciente else -1
    # J se da en la dirección probada (> 0 = todos los saltos van en el sentido predicho). Con J ≤ 0 no hay
    # monotonía aunque p sea bajo: p mide lo lejos que está J del peor caso del nulo, no su signo.
    return {"medias": (signo * m).round(4).tolist(), "J": J, "p": p, "monotono": J > 0 and p <= 0.05}


def t_tras_publicar(fechas, r, fecha_publicacion: str | None = None, agrupar: str = "W") -> dict:
    """Evidencia del mecanismo con historia diaria LARGA (04-12-2026, auditoría del embudo).

    `r`: resultado diario de la misma regla aproximada con datos diarios de décadas (p. ej. cierre a cierre del
    S&P 500 desde 1950). Solo cuenta lo posterior a `fecha_publicacion` (las anomalías de calendario daban t 5-7
    antes de publicarse y ≈ 0 después). t con error de clúster por `agrupar`. Se pasa a embudo(t_historia=)."""
    from metodo.embudo import t_agrupado
    f = pd.to_datetime(pd.Series(fechas)).reset_index(drop=True)
    r = np.asarray(r, float)
    m = np.ones(len(r), bool) if fecha_publicacion is None else (f >= pd.Timestamp(fecha_publicacion)).to_numpy()
    if m.sum() < 30:
        return {"t": 0.0, "n": int(m.sum()), "años": 0.0}
    g = f[m].dt.to_period(agrupar).astype(str).to_numpy()
    años = (f[m].iloc[-1] - f[m].iloc[0]).days / 365.25
    return {"t": float(t_agrupado(r[m], g)), "n": int(m.sum()), "años": float(años), "media": float(r[m].mean())}


def esperado_tras_publicar(efecto_publicado: float, factor: float = FACTOR_PUBLICACION) -> float:
    """Efecto que cabe esperar fuera de la muestra del paper (McLean y Pontiff 2016)."""
    return efecto_publicado * factor


def replica_ok(nuestro: float, paper: float, tol: float = TOL_REPLICA) -> bool:
    """La réplica en el mercado y periodo del paper queda a ±tol de su cifra (mismo signo)."""
    return paper != 0 and nuestro * paper > 0 and abs(nuestro / paper - 1) <= tol


def antes_despues(fechas, r, fecha_publicacion: str) -> dict:
    """R media y t antes y después de la fecha de publicación del paper; ratio después/antes."""
    from metodo.embudo import t_stat
    f = pd.to_datetime(pd.Series(fechas)).to_numpy()
    r = np.asarray(r, float)
    tras = f >= np.datetime64(pd.Timestamp(fecha_publicacion))
    a, b = r[~tras], r[tras]
    ma = a.mean() if len(a) else np.nan
    mb = b.mean() if len(b) else np.nan
    return {"antes": float(ma), "n_antes": int(len(a)), "despues": float(mb), "n_despues": int(len(b)),
            "t_despues": t_stat(b) if len(b) > 2 else 0.0,
            "ratio": float(mb / ma) if len(a) and len(b) and ma != 0 else np.nan}


def expansion(r_dia: pd.Series, factores: pd.DataFrame, lags: int = 5) -> dict:
    """Alfa diario de `r_dia` (R netas por día, 0 sin operar) sobre `factores` (rendimientos diarios del índice
    comprado y de los sistemas vivos), con errores Newey-West. Une por fecha; días sin dato en un factor = 0."""
    df = pd.concat([r_dia.rename("_y"), factores], axis=1).fillna(0.0)
    y = df.pop("_y").to_numpy()
    X = np.column_stack([np.ones(len(y)), df.to_numpy()])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b
    n = len(y)
    XtX_inv = np.linalg.inv(X.T @ X)
    S = (X * e[:, None]).T @ (X * e[:, None])
    for l in range(1, lags + 1):
        w = 1 - l / (lags + 1)
        G = (X[l:] * e[l:, None]).T @ (X[:-l] * e[:-l, None])
        S += w * (G + G.T)
    V = XtX_inv @ S @ XtX_inv
    se = np.sqrt(np.diag(V))
    r2 = 1 - e.var() / y.var() if y.var() > 0 else 0.0
    return {"alfa": float(b[0]), "t_alfa": float(b[0] / se[0]) if se[0] > 0 else 0.0,
            "betas": dict(zip(df.columns, b[1:].round(4).tolist())), "r2": float(r2), "n_dias": n}
