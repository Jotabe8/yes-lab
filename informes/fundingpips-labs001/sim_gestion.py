"""Variantes de gestión de una Labs001 (caso A) con ORB(−0,05R)+Centinela(1pb), noticias central en Master.
Cada variante cambia una cosa respecto a la base. Validación: bootstrap en dos mitades de la historia por separado."""
import numpy as np, pandas as pd, sys
sys.path.insert(0, "/mnt/project-files/fundingpips-labs001")
import sim_labs001 as s
o, c = s.serie_orb(0.05), s.serie_cen(0.0001)
nc = pd.read_csv(s.PF+"centinela_ops_tester_2021-2026.csv", sep=";").assign(dia=lambda x: pd.to_datetime(x.cierre.str[:10], format="%Y.%m.%d")).groupby("dia").size()
ini = max(o.index.min(), c.index.min()); fin = min(o.index.max(), c.index.max()); idx = pd.bdate_range(ini, fin)
O = o.reindex(idx).fillna(0); C = c.reindex(idx).fillna(0); NC = nc.reindex(idx).fillna(0).values
oR, oW, cR, cW = O.pnl.values, O.peor.values, C.pnl.values, C.peor.values
oRm = oR - np.where(oR != 0, 0.087*0.22, 0); cRm = cR - 0.138*0.22*NC
H = 252
def cuenta(j, rEo, rEc, rMo, rMc, freno, keep, rebuy):
    t = 0; cob = 0.0; cuota = 0; aprobo = None; compras = 0
    while t < H and compras <= rebuy:
        compras += 1; cuota += 99
        bal = 1e5; pico = bal; suelo = 97e3; paso = False
        while t < H:
            f = 0.5 if (freno and bal - suelo < freno) else 1.0
            d = j[t]; po, pc = oR[d]*rEo*1e3*f, cR[d]*rEc*1e3*f   # r en %, 1e5*r/100
            w = min(0, oW[d]*rEo*1e3*f) + min(0, cW[d]*rEc*1e3*f)
            if w <= -1000 or bal + w <= suelo: t += 1; break
            bal += po + pc; t += 1
            if bal >= 105e3: paso = True; break
            pico = max(pico, bal); suelo = min(max(suelo, pico-3000), 1e5)
        if aprobo is None: aprobo = paso
        if not paso: continue
        bal = 1e5; pico = bal; suelo = 97e3
        while t < H:
            f = 0.5 if (freno and bal - suelo < freno) else 1.0
            d = j[t]; p = (oRm[d]*rMo + cRm[d]*rMc)*1e3*f
            w = (min(0, oW[d]*rMo) + min(0, cW[d]*rMc))*1e3*f
            if w <= -1000 or bal + w <= suelo: break
            bal += p
            if bal >= 103e3 and p >= 200 and bal > keep:
                x = min(1000, bal-keep); cob += 0.85*x; bal -= x
            pico = max(pico, bal); suelo = min(max(suelo, pico-3000), 1e5); t += 1
        break
    return aprobo, cob, cuota
V = {"base 0,15/0,15": (0.15, 0.15, 0.15, 0.15, 0, 102e3, 0),
     "evaluación 0,2/0,2, Master 0,15": (0.2, 0.2, 0.15, 0.15, 0, 102e3, 0),
     "evaluación 0,15, Master 0,1/0,1": (0.15, 0.15, 0.1, 0.1, 0, 102e3, 0),
     "evaluación 0,2, Master 0,1": (0.2, 0.2, 0.1, 0.1, 0, 102e3, 0),
     "freno: mitad de riesgo a <1 % del límite": (0.15, 0.15, 0.15, 0.15, 1000, 102e3, 0),
     "freno: mitad de riesgo a <1,5 % del límite": (0.15, 0.15, 0.15, 0.15, 1500, 102e3, 0),
     "colchón: cobrar solo por encima de 103.000": (0.15, 0.15, 0.15, 0.15, 0, 103e3, 0),
     "colchón: cobrar solo por encima de 104.000": (0.15, 0.15, 0.15, 0.15, 0, 104e3, 0),
     "reparto ORB 0,1 / Centinela 0,2": (0.1, 0.2, 0.1, 0.2, 0, 102e3, 0),
     "reparto ORB 0,2 / Centinela 0,1": (0.2, 0.1, 0.2, 0.1, 0, 102e3, 0),
     "recomprar 1 vez si suspende": (0.15, 0.15, 0.15, 0.15, 0, 102e3, 1)}
def corre(lo, hi, N=4000, seed=5):
    rng = np.random.default_rng(seed); L = hi - lo; caminos = []
    for _ in range(N):
        j = []
        while len(j) < H: i = rng.integers(0, L); j.extend((lo + (np.arange(20)+i) % L).tolist())
        caminos.append(np.array(j[:H]))
    out = {}
    for n, cfg in V.items():
        r = np.array([cuenta(j, *cfg) for j in caminos], dtype=float)
        out[n] = (r[:, 0].mean(), (r[:, 1] > 0).mean(), (r[:, 1]-r[:, 2]).mean(), r[:, 2].mean())
    return out
n = len(idx); mit = n // 2
res = {"todo": corre(0, n), "1.ª mitad": corre(0, mit), "2.ª mitad": corre(mit, n)}
print(f"periodos: {idx[0].date()}–{idx[mit-1].date()} | {idx[mit].date()}–{idx[-1].date()}")
for nombre in V:
    fila = " | ".join(f"{k}: aprueba {v[nombre][0]:.0%} cobra {v[nombre][1]:.0%} neto {v[nombre][2]:+.0f}" for k, v in res.items())
    print(f"{nombre:45s} {fila}  (cuotas {res['todo'][nombre][3]:.0f} $)")
