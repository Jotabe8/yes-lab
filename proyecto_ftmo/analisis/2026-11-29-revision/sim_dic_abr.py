"""Monte Carlo 1-12-2026 -> 30-04-2027 (~104 sesiones). Misma mecanica que segundo_sistema_v13/sim_v2_combinado.py
(bloques de 20 dias de 2022-26, US100 de v018_test_base.csv recentrado a la ventaja supuesta, V2 con R neta real).
Cambios: cuota 62 EUR (Standard), escenarios a/b/c y la 1-Step real al 1 % sumada aparte. Unidades: EUR ~ $ (1:1)."""
import pandas as pd, numpy as np
from pathlib import Path
B = Path(__file__).resolve().parent.parent
p = pd.read_csv(B / 'segundo_sistema_v13/esperado_python.csv'); p = p[(p.en_juego == 1) & (p.sim != 'USOIL')].copy()
h = {'GER40': 0.00514, 'UK100': 0.00791, 'JP225': 0.01554, 'XAUUSD': 0.00989}
p['rn'] = p.r - (p.sim.map(h) / 100 * p.px / p.dist + 0.03)
nfp = set(pd.read_csv(B / 'segundo_sistema_v13/nfp_fechas.csv').fecha)
p = p[~((p.sim == 'XAUUSD') & p.fecha.isin(nfp))]
u = pd.read_csv(B / 'ea_v019/v018_test_base.csv', sep=';'); u['fecha'] = pd.to_datetime(u.Fecha, format='%Y.%m.%d').dt.strftime('%Y-%m-%d')
days = [d.strftime('%Y-%m-%d') for d in pd.bdate_range('2022-01-03', '2026-11-05')]
U = u.groupby('fecha').R.sum().reindex(days).fillna(0).values
V = p.groupby('fecha').rn.apply(list).reindex(days)
V = [x if isinstance(x, list) else [] for x in V]
umean = u.R.mean()
rng = np.random.default_rng(29)
T, N, CUOTA = 104, 6000, 62.0


def camino():
    idx = []
    while len(idx) < T:
        s = rng.integers(0, len(days) - 20); idx += list(range(s, s + 20))
    return idx[:T]


def run(cfg, ua, uf, vadj, idxs):
    """cfg: cuentas 2-Step (rUS_reto, rUS_fond, rV2_reto, rV2_fond). Devuelve neto EUR por camino."""
    out = []
    for idx in idxs:
        accs = [dict(f=1, b=0.0, d=0, last=0) for _ in cfg]
        cost = CUOTA * len(cfg); wd = 0.0
        for t, i in enumerate(idx):
            for a, c in zip(accs, cfg):
                fz = a['f'] == 3
                ru, rv = (c[1], c[3]) if fz else (c[0], c[2])
                x = 0.0; tr = False
                if U[i] != 0 and ru > 0: x += ru * (U[i] - umean + (uf if fz else ua)); tr = True
                if V[i] and rv > 0:
                    x += sum(rv * (r + vadj) for r in V[i]); tr = True
                x = max(x, -4.0)
                a['b'] += x; a['d'] += tr
                if a['b'] <= -10: cost += CUOTA; a.update(f=1, b=0.0, d=0, last=t); continue
                if a['f'] == 1 and a['b'] >= 10 and a['d'] >= 4: a.update(f=2, b=0.0, d=0)
                elif a['f'] == 2 and a['b'] >= 5 and a['d'] >= 4: a.update(f=3, b=0.0, d=0, last=t); wd += CUOTA   # FTMO devuelve la cuota con el 1.er retiro
                elif fz and t - a['last'] >= 10 and a['b'] > 0: wd += a['b'] / 100 * 10000 * 0.8; a['b'] = 0.0; a['last'] = t
        out.append(wd - cost)
    return np.array(out)


def onestep(ua, uf, idxs):
    """1-Step real: +2,83 % hoy, suelo -6,24 % (9.376 $), objetivo +10 %, reto al 1 %, fondeada 1,5 % y 90 %. Sin recompra."""
    out = []
    for idx in idxs:
        b, f, last, wd = 2.83, 0, 0, 0.0
        for t, i in enumerate(idx):
            if f == -1: break
            r = U[i] - umean + (uf if f else ua) if U[i] != 0 else 0.0
            b += (1.5 if f else 1.0) * r
            if not f and b <= -6.24: f = -1; break
            if not f and b >= 10: f, b, last = 1, 0.0, t
            elif f and b <= -10: f = -1
            elif f and t - last >= 10 and b > 0: wd += b / 100 * 10000 * 0.9; b = 0.0; last = t
        out.append(wd)          # la cuota ya esta pagada
    return np.array(out)


ESC = {'a) 3 cuentas US100 + V2 (lo actual)': [(2, 1.5, .5, .5)] * 3,
       'b) 2 cuentas solo US100 + 1 solo V2 (1,5 %/1 %)': [(2, 1.5, 0, 0)] * 2 + [(0, 0, 1.5, 1.0)],
       'c) 3 cuentas solo US100': [(2, 1.5, 0, 0)] * 3}
CASOS = {'base (US100 +0,07/+0,15)': (0.07, 0.15, 0.0), 'pesimista (US100 +0,04/+0,10, V2 -0,05)': (0.04, 0.10, -0.05),
         'sin ventaja (US100 0, V2 0)': (0.0, 0.0, None)}
idxs = [camino() for _ in range(N)]
filas = []
for cn, (ua, uf, va) in CASOS.items():
    vadj = -p.rn.mean() if va is None else va
    one = onestep(ua, uf, idxs)
    for en, cfg in ESC.items():
        z = run(cfg, ua, uf, vadj, idxs) + one
        q = np.percentile(z, [1, 10, 50, 90, 99])
        filas.append(dict(caso=cn, escenario=en, P_neto_pos=(z > 0).mean() * 100, media=z.mean(), p1=q[0], p10=q[1], mediana=q[2], p90=q[3], p99=q[4]))
    filas.append(dict(caso=cn, escenario='   (solo la 1-Step real)', P_neto_pos=(one > 0).mean() * 100, media=one.mean(), p1=np.percentile(one, 1),
                      p10=np.percentile(one, 10), mediana=np.median(one), p90=np.percentile(one, 90), p99=np.percentile(one, 99)))
r = pd.DataFrame(filas)
pd.set_option('display.width', 220); pd.set_option('display.float_format', '{:.0f}'.format)
print(r.to_string(index=False))
r.to_csv(Path(__file__).with_suffix('.csv'), index=False)
# 1-Step real: 14 operaciones
x = np.array([-1.009, -1.060, 2.391, -0.963, -0.938, 2.338, -1.026, -1.020, 0.301, -0.975, -0.097, 2.242, 2.990, -0.934])
sd = u.R.std(); se = sd / np.sqrt(14)
from math import erf, sqrt
pz = lambda z: 0.5 * (1 + erf(z / sqrt(2)))
print(f"\n1-Step real: media {x.mean():+.3f} R | sd historica {sd:.2f} | IC95 {x.mean()-1.96*se:+.2f} a {x.mean()+1.96*se:+.2f}")
for m in (0.07, 0.175, 0.0):
    print(f"  P(media de 14 >= {x.mean():+.2f} | ventaja real {m:+.3f}) = {1-pz((x.mean()-m)/se):.2f}")
bo = np.array([rng.choice(u.R.values - umean + 0.07, 14).mean() for _ in range(20000)])
print(f"  bootstrap (ventaja +0,07, R reales del tester): P = {(bo >= x.mean()).mean():.2f}")
