"""Dos Labs001 compradas el 22-12; la 2.ª empieza a operar k días hábiles después (máx. ~20 por la regla de 30 días).
Series prudentes (ORB −0,05 R, Centinela 1 pb) y recorte central de noticias en Master. Ventana común 2021-10 a 2026-09."""
import numpy as np, pandas as pd, sys
sys.path.insert(0, "/mnt/project-files/fundingpips-labs001")
import sim_labs001 as s
from sim_dos_cuentas import cuenta, H   # reutiliza reglas caso A
o, c = s.serie_orb(0.05), s.serie_cen(0.0001)
nc = pd.read_csv(s.PF+"centinela_ops_tester_2021-2026.csv", sep=";").assign(dia=lambda x: pd.to_datetime(x.cierre.str[:10], format="%Y.%m.%d")).groupby("dia").size()
o2 = o.copy(); o2.pnl -= 0.087*0.22
c2 = c.copy(); c2.pnl -= 0.138*0.22*nc.reindex(c.index).values
def cal(serie_o, serie_c, wo, wc): return s.calendario([serie_o, serie_c], [wo, wc])
CONF = {"ORB+Cen 0,15/0,15": (0.0015, 1, 1), "Cen 0,25": (0.0025, 0, 1), "ORB 0,25": (0.0025, 1, 0)}
arr = {}
for n, (r, wo, wc) in CONF.items():
    (pe, we), (pm, wm) = cal(o, c, wo, wc), cal(o2, c2, wo, wc)
    arr[n] = [x*r*1e5 for x in (pe, we, pm, wm)]
L = len(arr["Cen 0,25"][0]); rng = np.random.default_rng(11)
for a1, a2 in [("ORB+Cen 0,15/0,15", "ORB+Cen 0,15/0,15"), ("ORB+Cen 0,15/0,15", "Cen 0,25"), ("ORB 0,25", "Cen 0,25")]:
    for k in [0, 10, 20]:
        res = []
        for _ in range(4000):
            j = []
            while len(j) < H + k: i = rng.integers(0, L); j.extend(((np.arange(20)+i) % L).tolist())
            j = np.array(j[:H+k])
            c1 = cuenta(*[x[j][:H] for x in arr[a1]]); c2_ = cuenta(*[x[j][k:k+H] for x in arr[a2]])
            res.append((c1, c2_))
        R = np.array(res); tot = R.sum(1) - 198
        print(f"{a1} | {a2} | retraso {k:2d}: alguna cobra {np.mean(R.max(1)>0):.0%}, las dos {np.mean(R.min(1)>0):.0%}, neto medio {tot.mean():.0f} $, pierde todo {np.mean(R.max(1)==0):.0%}", flush=True)
