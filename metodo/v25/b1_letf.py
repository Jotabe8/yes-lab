"""v25 b1: rebalanceo de ETF apalancados al cierre en US100/US500 (ver PREREGISTRO.md)."""
import sys, os
import numpy as np, pandas as pd
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..")); sys.path.insert(0, os.path.join(AQUI, "..", "v9"))
os.chdir(os.path.join(AQUI, "..", "v9"))
import eventos as E
from metodo.cesta import cesta, resumen_miembros
from metodo.embudo import embudo, t_stat

M = lambda h, m: (h - 7) * 60 + m          # minuto de la rejilla 07:00 NY


def tramo(x, d, ent, sal, s, dist):
    """R bruta y horquillas (entrada, salida) de una operación con stop a 1 R mirado vela a vela."""
    e, se = x[d, ent, 0], x[d, ent, 4]
    if not np.isfinite([e, se]).all():
        return None
    stop = e - s * dist
    for m in range(ent, sal):
        mo, mh, ml = x[d, m, 0], x[d, m, 1], x[d, m, 2]
        if not np.isfinite(mo):
            continue
        if (s > 0 and mo <= stop) or (s < 0 and mo >= stop):
            return s * (mo - e) / dist, se, x[d, m, 4]
        if (s > 0 and ml <= stop) or (s < 0 and mh >= stop):
            return -1.0, se, x[d, m, 4]
    px, sx = x[d, sal, 0], x[d, sal, 4]
    if not np.isfinite(px):
        return None
    return s * (px - e) / dist, se, (sx if np.isfinite(sx) else se)


def ops_mercado(sim):
    fe, x, atr = E.cargar(sim)
    c = x[:, M(15, 59), 3]; p = x[:, M(15, 30), 0]
    r = np.full(len(fe), np.nan); r[1:] = p[1:] / c[:-1] - 1
    ar = pd.Series(np.abs(r))
    umbral = ar.shift(1).rolling(250, min_periods=200).quantile(0.67).to_numpy()
    flujo = np.abs(r) >= umbral
    mom, rev, mom_no = [], [], []
    for d in range(1, len(fe)):
        if not (np.isfinite(r[d]) and np.isfinite(umbral[d]) and np.isfinite(atr[d]) and atr[d] > 0) or r[d] == 0:
            continue
        s = np.sign(r[d])
        for dest, k, ent, sal, sg, dd in (((mom if flujo[d] else mom_no), 0.15, M(15, 31), M(15, 59), s, d),):
            o = tramo(x, dd, ent, sal, sg, k * atr[dd])
            if o:
                rb, se, sx = o; dist = k * atr[dd]
                # placebo: misma operación al revés
                oi = tramo(x, dd, ent, sal, -sg, dist)
                dest.append((fe[dd], rb, (se / 2 + sx / 2) / dist, oi[0] if oi else np.nan))
        if flujo[d] and d + 1 < len(fe) and np.isfinite(atr[d + 1]):
            dist = 0.5 * atr[d + 1]
            o = tramo(x, d + 1, M(9, 35), M(15, 25), -s, dist)
            if o:
                oi = tramo(x, d + 1, M(9, 35), M(15, 25), s, dist)
                rev.append((fe[d + 1], o[0], (o[1] / 2 + o[2] / 2) / dist, oi[0] if oi else np.nan))
    col = ["fecha", "r_bruto", "coste_r", "r_inv"]
    return [pd.DataFrame(v, columns=col).assign(fecha=lambda z: pd.to_datetime(z.fecha)) for v in (mom, rev, mom_no)]


if __name__ == "__main__":
    mie, no_flujo = {}, {}
    for sim, a in (("US100", "m1_us100_mom"), ("US500", "m2_us500_mom")):
        mom, rev, mom_no = ops_mercado(sim)
        mie[a] = mom; mie[a.replace("mom", "rev").replace("m1", "m3").replace("m2", "m4")] = rev
        no_flujo[sim] = mom_no
    ops, origen = cesta(mie, preregistro=list(mie), origenes={k: "publicada" for k in mie})
    inv = pd.concat([m.r_inv for m in mie.values()], ignore_index=True).to_numpy()
    bru = ops.r_bruto.to_numpy()
    rng = np.random.default_rng(0)
    def placebo(sd):
        g = np.random.default_rng(sd).random(len(bru)) < 0.5
        return np.where(g, bru, np.nan_to_num(inv))
    # implicación: momentum días de flujo − resto de días
    mf = pd.concat([mie["m1_us100_mom"], mie["m2_us500_mom"]]); mn = pd.concat(no_flujo.values())
    a, b = mf.r_bruto.to_numpy(), mn.r_bruto.to_numpy()
    t_imp = (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    out = []
    out.append(f"Momentum 15:31-15:59 bruto: días de flujo {a.mean():+.4f} R (n {len(a)}, t {t_stat(a):+.2f}) | "
               f"resto {b.mean():+.4f} R (n {len(b)}, t {t_stat(b):+.2f}) | diferencia t {t_imp:+.2f}")
    out.append("\nMiembros (bruto / neto, solo para leer):")
    rm = resumen_miembros(ops)
    for k, g in ops.groupby("miembro"):
        out.append(f"  {k:14s} n {len(g):5d}  bruto {g.r_bruto.mean():+.4f}  coste {g.coste_r.mean():.4f}  "
                   f"neto {rm.loc[k,'r_neta']:+.4f} (t {rm.loc[k,'t']:+.2f})  "
                   f"OOS neto {(g.r_bruto-g.coste_r)[g.fecha>='2023-01-01'].mean():+.4f}")
    res = embudo(ops[["fecha", "r_bruto", "coste_r"]], n_pruebas=2, corte_oos="2023-01-01", placebo=placebo,
                 origen=origen, riesgo=0.01 / len(mie), implicaciones={"flujo − resto (momentum)": t_imp},
                 familia="flujo ETF apalancados índices US", regla={"v": "v25 b1 cesta 4"})
    out.append("\n" + str(res))
    txt = "\n".join(out); print(txt)
    open(os.path.join(AQUI, "b1_salida.txt"), "w").write(txt + "\n")
