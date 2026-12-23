"""ORB (−0,05 R) + Centinela (1 pb) en la misma cuenta, caso A (límite fijo en 100K, confirmado 22-12),
con recorte por noticias solo en Master: central (≈22 % de días con noticia fuerte a las 10:00 ET) y techo (todos los días)."""
import numpy as np, pandas as pd, sys
sys.path.insert(0, "/mnt/project-files/fundingpips-labs001")
import sim_labs001 as s
NOT = {"sin noticias": (0, 0), "central": (0.087*0.22, 0.138*0.22), "techo": (0.087, 0.138)}  # R/op perdida ORB, Centinela

def series(rec_orb, rec_cen):
    o = s.serie_orb(0.05); c = s.serie_cen(0.0001)
    o2 = o.copy(); o2.pnl -= rec_orb
    c2 = c.copy(); c2.pnl -= rec_cen * s.pd.read_csv(s.PF+"centinela_ops_tester_2021-2026.csv", sep=";").assign(
        dia=lambda x: pd.to_datetime(x.cierre.str[:10], format="%Y.%m.%d")).groupby("dia").size().reindex(c.index).values
    return s.calendario([o, c], [1, 1]), s.calendario([o2, c2], [1, 1])

def simula(ev, ma, r, N=4000, H=252):
    (pe, we), (pm, wm) = ev, ma; L = len(pe); res = []
    for _ in range(N):
        j = []
        while len(j) < H: i = s.rng.integers(0, L); j.extend(((np.arange(20)+i) % L).tolist())
        j = np.array(j[:H]); k = r*100_000
        p1, w1, p2, w2 = pe[j]*k, we[j]*k, pm[j]*k, wm[j]*k
        t = 0; bal = 1e5; pico = bal; suelo = 97e3; paso = False; cob = 0; ncob = 0
        while t < H:
            if w1[t] <= -1000 or bal + w1[t] <= suelo: t += 1; break
            bal += p1[t]; t += 1
            if bal >= 105e3: paso = True; break
            pico = max(pico, bal); suelo = min(max(suelo, pico-3000), 1e5)
        if paso:
            bal = 1e5; pico = bal; suelo = 97e3
            while t < H:
                if w2[t] <= -1000 or bal + w2[t] <= suelo: break
                bal += p2[t]
                if bal >= 103e3 and p2[t] >= 200:
                    x = min(1000, bal-102e3); cob += 0.85*x; ncob += 1; bal -= x
                pico = max(pico, bal); suelo = min(max(suelo, pico-3000), 1e5); t += 1
        res.append((paso, cob, ncob))
    a = np.array(res, dtype=float)
    return dict(aprueba=a[:, 0].mean(), cobra=(a[:, 1] > 0).mean(), cobro_med=a[:, 1].mean(), neto=a[:, 1].mean()-99,
                cobros_si_cobra=a[a[:, 1] > 0, 2].mean(), p75_neto=np.percentile(a[:, 1]-99, 75), p90_neto=np.percentile(a[:, 1]-99, 90))

for nom, (ro, rc) in NOT.items():
    ev, ma = series(ro, rc)
    for r in [0.001, 0.0015, 0.002, 0.0025]:
        m = simula(ev, ma, r)
        print(nom, r*100, {k: round(v, 2) for k, v in m.items()}, flush=True)
