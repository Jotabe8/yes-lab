"""Simulación FundingPips Labs001 (100K, 99 $) con las series de nuestros EAs.
Reglas (fuentes secundarias, web oficial bloqueada desde la nube, 22-12-2026):
 - Evaluación: objetivo +5 %, pérdida diaria 1 % (intradía), pérdida máx 3 % que sube con el saldo al cierre del día.
 - Master: mismas pérdidas; cobro si saldo >= 103 % y beneficio del día >= 200 $; retira min(1000, saldo-102 %); 85 %.
 - Caso A: el límite deja de subir al llegar a 100.000 (se queda ahí para siempre).
 - Caso B: el límite nunca se fija; sube con cada máximo de cierre y no baja tras cobrar.
Bootstrap por bloques de 20 días hábiles; horizonte 12 meses (252 días hábiles) desde la compra.
"""
import numpy as np, pandas as pd, sys
PF = "/mnt/project-files/"
rng = np.random.default_rng(22122026)

def serie_orb(estres=0.0):
    d = pd.read_csv(PF+"cuentas-3000/serie_v018_be.csv", parse_dates=["d"])
    s = pd.DataFrame({"pnl": d.R.values - estres, "peor": np.minimum(0, d.R.values - estres)}, index=d.d)
    return s
def serie_cen(bp=0.0):
    c = pd.read_csv(PF+"centinela_ops_tester_2021-2026.csv", sep=";")
    r = c.r_bruto - 2*bp*c.precio_entrada/(c.precio_entrada-c.sl_inicial).abs()
    c["R"] = r; c["dia"] = pd.to_datetime(c.cierre.str[:10], format="%Y.%m.%d")
    g = c.groupby("dia").R
    pnl = g.sum(); peor = g.apply(lambda x: min(0, np.minimum.accumulate(np.cumsum(x.values)).min()))
    return pd.DataFrame({"pnl": pnl, "peor": peor})
def serie_v2():
    e = pd.read_csv(PF+"retiros-2027/serie_enjuego.csv", parse_dates=["fecha"]).set_index("fecha")
    return pd.DataFrame({"pnl": e.R, "peor": np.minimum(0, e.peor)})

def calendario(series, pesos):
    ini = max(s.index.min() for s in series); fin = min(s.index.max() for s in series)
    idx = pd.bdate_range(ini, fin)
    pnl = np.zeros(len(idx)); peor = np.zeros(len(idx))
    for s, w in zip(series, pesos):
        s = s.reindex(idx).fillna(0)
        peor += np.minimum(0, s.peor.values*w) if len(series) > 1 else s.peor.values*w
        pnl += s.pnl.values*w
    # combinación: peor del día = suma de peores (conservador)
    return pnl, np.minimum(peor, np.minimum(pnl, 0))

def camino(pnl, peor, n, bloque=20):
    L = len(pnl); out = []
    while len(out) < n:
        i = rng.integers(0, L); out.extend(((np.arange(bloque)+i) % L).tolist())
    j = np.array(out[:n]); return pnl[j], peor[j]

def simula(pnl, peor, riesgo, caso, N=4000, H=252, recompra=True):
    """Devuelve métricas por compra. riesgo en fracción (0.005 = 0,5 %)."""
    aprob = []; dias_ap = []; cobros = []; cuotas = []; netos = []; vivas = []
    for _ in range(N):
        p, w = camino(pnl, peor, H)
        p = p*riesgo*100_000; w = w*riesgo*100_000
        t = 0; cuota = 0; cobrado = 0.0; aprobo_alguna = False; primera = True; viva_fin = False
        while t < H:
            # --- evaluación ---
            cuota += 99; bal = 100_000.0; pico = bal; suelo = 97_000.0; paso = False
            while t < H:
                if w[t] <= -1000 or bal + w[t] <= suelo: t += 1; break
                bal += p[t]; t += 1
                if bal >= 105_000: paso = True; break
                pico = max(pico, bal); suelo = max(suelo, pico-3000)
                if caso == "A": suelo = min(suelo, 100_000)
            if primera:
                aprob.append(paso); dias_ap.append(t if paso else np.nan); primera = False
            if not paso:
                if recompra: continue
                break
            aprobo_alguna = True
            # --- Master ---
            bal = 100_000.0; pico = bal; suelo = 97_000.0; viva = True
            while t < H:
                if w[t] <= -1000 or bal + w[t] <= suelo: viva = False; t += 1; break
                bal += p[t]
                if bal >= 103_000 and p[t] >= 200:
                    x = min(1000, bal-102_000); cobrado += 0.85*x
                    pico = max(pico, bal); bal -= x
                pico = max(pico, bal)
                if caso == "A": suelo = min(max(suelo, pico-3000), 100_000)
                else: suelo = max(suelo, pico-3000)
                t += 1
            if viva: viva_fin = True; break
            if not recompra: break
        cobros.append(cobrado); cuotas.append(cuota); netos.append(cobrado - cuota); vivas.append(viva_fin)
    netos = np.array(netos)
    return dict(p_aprobar=np.mean(aprob), dias_med=np.nanmedian(dias_ap), p_cobrar=np.mean(np.array(cobros) > 0),
                cobro_med=np.mean(cobros), cuota_med=np.mean(cuotas), neto_med=netos.mean(),
                neto_p10=np.percentile(netos, 10), neto_p50=np.percentile(netos, 50), neto_p90=np.percentile(netos, 90),
                viva_12m=np.mean(vivas))

if __name__ == "__main__":
    sist = {
        "ORB US100 v018": ([serie_orb()], [1]),
        "ORB US100 estres -0,05R": ([serie_orb(0.05)], [1]),
        "Centinela": ([serie_cen()], [1]),
        "Centinela desliz 1pb": ([serie_cen(0.0001)], [1]),
        "V2 en juego (4 indices)": ([serie_v2()], [1]),
        "ORB + Centinela (misma cuenta)": ([serie_orb(), serie_cen()], [1, 1]),
    }
    filas = []
    for nombre, (ss, ws) in sist.items():
        pnl, peor = calendario(ss, ws)
        for r in [0.0025, 0.004, 0.005, 0.006, 0.0075, 0.009]:
            for caso in ["A", "B"]:
              for rc in [False, True]:
                m = simula(pnl, peor, r, caso, recompra=rc)
                m.update(sistema=nombre, riesgo_pct=r*100, caso=caso, recompra=rc); filas.append(m)
                print(nombre, r*100, caso, rc, {k: round(v, 3) for k, v in m.items() if isinstance(v, float)}, flush=True)
    pd.DataFrame(filas).to_csv(PF+"fundingpips-labs001/resultados.csv", index=False)
