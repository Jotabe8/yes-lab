"""Escalonado (cuentas que arrancan en las sesiones 0, 10 y 21) frente a las 3 a la vez. Reutiliza sim_dic_abr.py."""
import io, contextlib, numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()): exec(open('sim_dic_abr.py', encoding='utf8').read())
def run2(cfg, starts, ua, uf, vadj, idxs):
    out = []; gasto = []
    for idx in idxs:
        accs = [dict(f=0, b=0.0, d=0, last=0) for _ in cfg]; cost = 0.0; wd = 0.0; mx = 0.0
        for t, i in enumerate(idx):
            for a, c, s in zip(accs, cfg, starts):
                if t < s: continue
                if a['f'] == 0: a['f'] = 1; cost += CUOTA
                fz = a['f'] == 3; ru, rv = (c[1], c[3]) if fz else (c[0], c[2])
                x = 0.0; tr = False
                if U[i] != 0: x += ru * (U[i] - umean + (uf if fz else ua)); tr = True
                if V[i]: x += sum(rv * (r + vadj) for r in V[i]); tr = True
                x = max(x, -4.0); a['b'] += x; a['d'] += tr
                if a['b'] <= -10: cost += CUOTA; a.update(f=1, b=0.0, d=0, last=t); continue
                if a['f'] == 1 and a['b'] >= 10 and a['d'] >= 4: a.update(f=2, b=0.0, d=0)
                elif a['f'] == 2 and a['b'] >= 5 and a['d'] >= 4: a.update(f=3, b=0.0, d=0, last=t); wd += CUOTA
                elif fz and t - a['last'] >= 10 and a['b'] > 0: wd += a['b'] / 100 * 10000 * 0.8; a['b'] = 0.0; a['last'] = t
            mx = max(mx, cost - wd)
        out.append(wd - cost); gasto.append(mx)
    return np.array(out), np.array(gasto)
cfg = [(2, 1.5, .5, .5)] * 3
for cn, (ua, uf, va) in CASOS.items():
    vadj = -p.rn.mean() if va is None else va
    one = onestep(ua, uf, idxs)
    for nom, st in (('3 a la vez', (0, 0, 0)), ('escalonado 0/10/21', (0, 10, 21))):
        z, g = run2(cfg, st, ua, uf, vadj, idxs); z = z + one
        q = np.percentile(z, [1, 10, 50, 90]); 
        print(f"{cn:42s} {nom:20s} P(+) {100*(z>0).mean():4.0f}% | mediana {q[2]:6.0f} | p10 {q[1]:6.0f} | p1 {q[0]:6.0f} | p90 {q[3]:6.0f} | bolsillo maximo p50 {np.median(g):4.0f} p90 {np.percentile(g,90):4.0f}")
