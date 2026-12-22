"""Prueba preregistrada: ¿mezclar Centinela con el ORB en la fondeada Palpatine 364? (PREREGISTRO.md, 22-12-2026)

Compara ORB solo al 0,5 % con ORB 0,35 % + Centinela 0,35 % en tres partes:
  A. Fidelidad: operaciones reales de Centinela frente al Strategy Tester en el mismo periodo.
  B. Periodo real: R media real de Centinela y resultado real de las dos combinaciones día a día.
  C. Simulación de la 364 (misma que fondeada-364/combos_364.py) con las series alargadas hasta la fecha
     de la prueba, desde oct-2021 y desde 2023.

Uso:
  python prueba_mezcla.py --ops ops_live.csv --tester-cen Centinela_tester.csv --hasta 2027-04-16
--tester-cen: CSV del tester de Centinela (formato PlantillaPropEA: cierre;...;apertura;precio_entrada;sl_inicial;r_bruto)
que cubra desde 2026-11-06 hasta --hasta. Sin él, A queda «sin comprobar» y C no se puede hacer.
"""
import argparse
import numpy as np, pandas as pd

PF = "/mnt/project-files/"
EUR = 1.17; BLOCK = 20; DAYS = 252; N = 12000
W = {1.0: 0.20, 0.6: 0.35, 0.4: 0.30, 0.0: 0.15}       # ventaja prudente, igual que combos_364.py
SOLO = {"ORB": 0.5}; MEZCLA = {"ORB": 0.35, "CEN": 0.35}
MIN_OPS_CEN = 40                                       # por debajo: muestra insuficiente


def dia_peor(r):
    return min(0.0, np.minimum.accumulate(np.cumsum(r.values)).min())


def cargar_reales(ruta, desde_cen):
    o = pd.read_csv(ruta, sep=";")
    o["d"] = pd.to_datetime(o.Fecha, format="%Y.%m.%d")
    orb = o[o.ea.str.startswith("ORB_US100")].groupby("d").R.median()      # una fila por día (cuentas gemelas)
    orb = pd.DataFrame({"pnl": orb, "peor": np.minimum(orb, 0)})
    c = o[o.ea.str.startswith("Centinela") & (o.d >= desde_cen)].sort_values(["d", "Hora"])
    cen = c.groupby("d").R.agg(["sum", dia_peor]).set_axis(["pnl", "peor"], axis=1)
    return orb, cen, c


def cargar_tester_cen(ruta, bp=0.0001):
    c = pd.read_csv(ruta, sep=";")
    c["R"] = c.r_bruto - 2 * bp * c.precio_entrada / (c.precio_entrada - c.sl_inicial).abs()
    c["cierre"] = pd.to_datetime(c.cierre, format="%Y.%m.%d %H:%M:%S")
    c["d"] = c.cierre.dt.normalize()
    return c


def fidelidad(reales, tester):
    """Empareja por día y hora de cierre (±10 min, hora del servidor en los dos)."""
    t = tester[(tester.d >= reales.d.min()) & (tester.d <= reales.d.max())].copy()
    r = reales.copy()
    r["cierre"] = pd.to_datetime(r.Fecha + " " + r.Hora.str[:5], format="%Y.%m.%d %H:%M")
    usados, pares = set(), []
    for _, x in r.iterrows():
        dif = (t.cierre - x.cierre).abs()
        dif = dif[(dif <= pd.Timedelta("10min")) & ~dif.index.isin(usados)]
        if len(dif):
            j = dif.idxmin(); usados.add(j); pares.append((x.R, t.loc[j, "r_bruto"]))
    p = np.array(pares) if pares else np.zeros((0, 2))
    fr, ft = len(p) / max(len(r), 1), len(p) / max(len(t), 1)
    dR = (p[:, 0] - p[:, 1]).mean() if len(p) else np.nan
    ok = fr >= 0.9 and ft >= 0.9 and abs(dR) <= 0.10
    return dict(reales=len(r), tester=len(t), emparejadas=len(p), frac_reales=fr, frac_tester=ft, dif_R_media=dR, pasa=ok)


def real_combo(orb, cen):
    idx = pd.bdate_range(cen.index.min(), max(orb.index.max(), cen.index.max()))
    out = {}
    for nom, pz in [("ORB 0,5 %", SOLO), ("ORB 0,35 + Cen 0,35", MEZCLA)]:
        s = sum(w * {"ORB": orb, "CEN": cen}[n].pnl.reindex(idx).fillna(0) for n, w in pz.items())
        eq = s.cumsum(); out[nom] = dict(resultado_pct=eq.iloc[-1], peor_caida_pct=(eq - eq.cummax().clip(lower=0)).min())
    return out


def series_bt(orb_real, cen_ext, hasta):
    o = pd.read_csv(PF + "dos-orb/serie_v018_be.csv", parse_dates=["d"]).set_index("d")
    o = pd.DataFrame({"pnl": o.Rbe - 0.05}); o["peor"] = np.minimum(o.pnl, 0)
    o = pd.concat([o, orb_real[orb_real.index > o.index.max()]])                    # real desde oct-2026
    c = pd.read_csv(PF + "centinela-fondeada/centinela_ops_tester_2021-2026.csv", sep=";")
    c["R"] = c.r_bruto - 2 * 0.0001 * c.precio_entrada / (c.precio_entrada - c.sl_inicial).abs()
    c["d"] = pd.to_datetime(c.cierre.str[:10], format="%Y.%m.%d")
    c = c.groupby("d").R.agg(["sum", dia_peor]).set_axis(["pnl", "peor"], axis=1)
    c = pd.concat([c, cen_ext[cen_ext.index > c.index.max()]])
    return o[o.index <= hasta], c[c.index <= hasta]


def sim(S, idx, pesos, k, seed=7):
    pnl = np.zeros(len(idx)); peor = np.zeros(len(idx))
    for n, w in pesos.items():
        x = S[n].pnl.values; act = x != 0; m = x[act].mean()
        xs = np.where(act, x - (1 - k) * m, 0)
        pnl += xs * w; peor += np.minimum(np.minimum(S[n].peor.values, xs), 0) * w
    rng = np.random.default_rng(seed); st = rng.integers(0, len(idx) - BLOCK, (N, DAYS // BLOCK + 1))
    I = (st[:, :, None] + np.arange(BLOCK)).reshape(N, -1)[:, :DAYS]
    bal = np.zeros(N); peak = np.zeros(N); best = np.zeros(N); pos = np.zeros(N); since = np.zeros(N); alive = np.ones(N, bool)
    pay = np.zeros(N); dead = np.full(N, DAYS)
    for t in range(DAYS):
        j = I[:, t]; p = np.where(alive, pnl[j], 0); pw = np.where(alive, peor[j], 0)
        fail = alive & ((pw <= -3) | (bal + pw <= peak - 9.5)); bal += p
        fail |= alive & (bal <= peak - 9.5); dead = np.where(fail & (dead == DAYS), t, dead); alive &= ~fail
        best = np.maximum(best, p); pos += np.maximum(p, 0); peak = np.maximum(peak, bal); since = np.where(alive, since + 1, 0)
        can = alive & (since >= 10) & (bal > 0) & (best <= 0.5 * np.maximum(pos, 1e-9))
        pay += np.where(can, bal * 100 * 0.9 / EUR, 0)
        for a in (bal, peak, best, pos, since): a[can] = 0
    return (dead < 252).mean(), pay


def combo(S, idx, pesos):
    m12 = 0; pays = []
    for k, w in W.items():
        d, p = sim(S, idx, pesos, k); m12 += w * d; pays.append((w, p))
    allp = np.concatenate([p for _, p in pays]); wt = np.concatenate([np.full(len(p), w / len(p)) for w, p in pays])
    o_ = np.argsort(allp); cw = np.cumsum(wt[o_])
    return dict(pierde_12m=m12, tipico_eur=allp[o_][np.searchsorted(cw, 0.5)])


def main():
    a = argparse.ArgumentParser(); a.add_argument("--ops", default=PF + "operaciones-live/ops_live.csv")
    a.add_argument("--tester-cen"); a.add_argument("--hasta", required=True); a.add_argument("--desde-cen", default="2026-12-21")
    g = a.parse_args(); hasta = pd.Timestamp(g.hasta)
    orb_r, cen_r, cen_ops = cargar_reales(g.ops, pd.Timestamp(g.desde_cen))
    cen_ops = cen_ops[cen_ops.d <= hasta]
    n = len(cen_ops); print(f"Centinela real: {n} ops desde {g.desde_cen}; ORB real: {int((orb_r.pnl != 0).sum())} días")
    res = {}
    # A
    if g.tester_cen:
        tc = cargar_tester_cen(g.tester_cen); fa = fidelidad(cen_ops, tc); res["A"] = fa["pasa"]
        print("A fidelidad:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in fa.items()})
    else:
        tc = None; res["A"] = None; print("A fidelidad: SIN COMPROBAR (falta el CSV del tester)")
    # B
    if n:
        rm = cen_ops.R.mean()
        rc = real_combo(orb_r[(orb_r.index >= pd.Timestamp(g.desde_cen)) & (orb_r.index <= hasta)], cen_r[cen_r.index <= hasta])
        s, m = rc["ORB 0,5 %"], rc["ORB 0,35 + Cen 0,35"]
        res["B"] = bool(rm > 0 and m["resultado_pct"] >= s["resultado_pct"] and m["peor_caida_pct"] >= s["peor_caida_pct"])
        print(f"B real: R media Centinela {rm:+.3f} (error típico ±{cen_ops.R.std() / n ** .5:.2f}); {rc}")
    else:
        res["B"] = None; print("B real: sin operaciones reales de Centinela")
    # C
    if tc is not None:
        gap = tc[tc.d < pd.Timestamp(g.desde_cen)].groupby("d").R.agg(["sum", dia_peor]).set_axis(["pnl", "peor"], axis=1)
        o, c = series_bt(orb_r, pd.concat([gap, cen_r]), hasta)
        ok_c = True
        for ini in ["2021-10-04", "2023-01-01"]:
            fin = min(o.index.max(), c.index.max()); idx = pd.bdate_range(max(pd.Timestamp(ini), c.index.min()), fin)
            S = {"ORB": o.reindex(idx).fillna(0), "CEN": c.reindex(idx).fillna(0)}
            rs, rx = combo(S, idx, SOLO), combo(S, idx, MEZCLA)
            ok = rx["tipico_eur"] >= 1.10 * rs["tipico_eur"] and rx["pierde_12m"] <= rs["pierde_12m"] + 0.02
            ok_c &= ok
            print(f"C desde {ini} (hasta {fin.date()}): ORB solo {rs} | mezcla {rx} | pasa {ok}")
        res["C"] = ok_c
    else:
        res["C"] = None; print("C simulación: SIN HACER (falta el CSV del tester para cubrir nov-dic 2026)")
    # Veredicto preregistrado
    if n < MIN_OPS_CEN: v = "MUESTRA INSUFICIENTE: seguir con ORB solo y repetir a las 100 ops de Centinela"
    elif res["A"] is False: v = "NO MEZCLAR: lo real no coincide con el tester; revisar Centinela antes de nada"
    elif all(res[k] is True for k in "ABC"): v = "MEJORA NOTABLE: se puede proponer a Jorge mezclar (decide él)"
    elif res["A"] is None or res["C"] is None: v = "INCOMPLETA: falta el tester; no se recomienda mezclar hasta completarla"
    elif res["B"] is False and res["C"] is False: v = "NO MEZCLAR: ni lo real ni la simulación muestran mejora"
    else: v = "EN DUDA: seguir con ORB solo y repetir a las 100 ops de Centinela, con los mismos umbrales"
    print("Resultado:", res, "->", v)


if __name__ == "__main__":
    main()
