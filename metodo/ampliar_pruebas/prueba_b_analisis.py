# Análisis preregistrado de la prueba B (PREREGISTRO.md). Decide el bruto; neto con horquilla FTMO solo informativo.
import numpy as np, pandas as pd
COSTE = {'HK50': 0.0269, 'AUS200': 0.0115, 'EU50': 0.0268, 'FRA40': 0.0203}
M = list(COSTE); rng = np.random.default_rng(13)
def t(x): x = np.asarray(x, float); return x.mean() / x.std(ddof=1) * np.sqrt(len(x))
df = pd.concat([pd.read_csv(f'ops_{s}.csv', parse_dates=['fecha']) for s in M])
sen = df[df.lado.notna()].copy(); sen['c'] = sen.sim.map(COSTE) / 100 * sen.px / sen.dist; sen['n'] = sen.r - sen.c
ej = sen[sen.rrango >= 1.5]
def linea(nom, x): print(f'{nom:28s} n {len(x):5d} | bruto {x.r.mean():+.3f} (t {t(x.r):5.2f}) | coste {x.c.mean():.3f} | neto {x.n.mean():+.3f} | contra {x.r_contra.mean():+.3f}')
linea('Incondicional 4 mercados', sen); linea('EN JUEGO 4 mercados', ej)
for s in M: linea(f'  {s} en juego', ej[ej.sim == s]); linea(f'  {s} incondicional', sen[sen.sim == s])
linea('Independientes HK50+AUS200', ej[ej.sim.isin(['HK50', 'AUS200'])]); linea('Ligados EU50+FRA40', ej[ej.sim.isin(['EU50', 'FRA40'])])
print('Por año bruto:', ej.groupby(ej.fecha.dt.year).r.mean().round(3).to_dict())
tam = ej.groupby('sim').size(); gr = {s: sen[sen.sim == s].r.values for s in M}
med = [np.concatenate([rng.choice(gr[s], tam[s], replace=False) for s in M]).mean() for _ in range(2000)]
p95 = np.percentile(med, 95); pos = sum(ej[ej.sim == s].r.mean() > 0 for s in M)
crit = {'1 bruto > 0 con t ≥ 2': ej.r.mean() > 0 and t(ej.r) >= 2, f'2 placebo de días (p95 {p95:+.3f})': ej.r.mean() > p95,
        f'3 mercados bruto > 0 ({pos}/4)': pos >= 3, '4 lado contrario bruto < 0': ej.r_contra.mean() < 0}
for k, b in crit.items(): print(f"  {'SÍ' if b else 'NO'}  {k}")
print('VEREDICTO:', 'PASA' if all(crit.values()) else 'NO PASA')
