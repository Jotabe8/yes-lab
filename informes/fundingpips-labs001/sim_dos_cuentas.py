"""Dos Labs001 con ORB(-0,05R)+Centinela(1pb) al 0,15 % cada uno, caso A, noticias central en Master.
La 2.ª arranca k días hábiles después (0 = mismo día). Cada cuenta tiene 12 meses desde su compra."""
import numpy as np, sys
sys.path.insert(0, "/mnt/project-files/fundingpips-labs001")
import sim_labs001 as s, sim_honesto as h
(pe, we), (pm, wm) = h.series(*h.NOT["central"])
L = len(pe); H = 252; r = 0.0015
def cuenta(p1, w1, p2, w2):
    t = 0; bal = 1e5; pico = bal; suelo = 97e3; paso = False; cob = 0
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
                x = min(1000, bal-102e3); cob += 0.85*x; bal -= x
            pico = max(pico, bal); suelo = min(max(suelo, pico-3000), 1e5); t += 1
    return cob
rng = np.random.default_rng(7); kk = r*1e5
for k in [0, 21, 42, 63, 126]:
    res = []
    for _ in range(4000):
        n = H + k; j = []
        while len(j) < n: i = rng.integers(0, L); j.extend(((np.arange(20)+i) % L).tolist())
        j = np.array(j[:n])
        a = [pe[j]*kk, we[j]*kk, pm[j]*kk, wm[j]*kk]
        c1 = cuenta(*[x[:H] for x in a]); c2 = cuenta(*[x[k:k+H] for x in a])
        res.append((c1, c2))
    a = np.array(res); tot = a.sum(1) - 198
    print(f"retraso {k:3d} días hábiles: alguna cobra {np.mean(a.max(1)>0):.0%}, las dos {np.mean(a.min(1)>0):.0%}, "
          f"neto medio total {tot.mean():.0f} $, pierde las dos cuotas {np.mean(a.max(1)==0):.0%}, p90 {np.percentile(tot,90):.0f}", flush=True)
