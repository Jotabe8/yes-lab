# Prueba A del PREREGISTRO.md: reversión DZ hacia atrás (1985-2002 decide; S&P 1970-85 informativo).
# Usa las funciones de darwinex/reversion_dz/reversion.py sin cambios. Uso: python prueba_a_reversion.py <dir_yahoo_largo>
import sys, numpy as np, pandas as pd
src = open('../../darwinex/reversion_dz/reversion.py').read().split('def corte')[0]
R = {}; sys_argv = sys.argv; sys.argv = [sys.argv[0], sys_argv[1]]; exec(src, R); sys.argv = sys_argv
US, ops, placebo, carga, t = R['US'], R['ops'], R['placebo'], R['carga'], R['t']
rng = np.random.default_rng(17)
# coste en % del precio = media 2003-22 del coste en puntos / precio
pct = {k: (c / carga(n).loc['2003':'2022'].Close).mean() for k, (n, c) in US.items()}
print('coste % precio 2003-22:', {k: f'{v*100:.4f}' for k, v in pct.items()})
def bloque(a, b, mercados):
    tot, plac, pos = [], [], 0
    for k in mercados:
        d = carga(US[k][0]).loc[a:b]
        if len(d) < 300: continue
        o = ops(d, 0.0).assign(m=k); o['coste_r'] = pct[k] * d.Close.loc[o.fecha].values / d.ATR.loc[o.fecha].values
        p = placebo(d, o, rng); plac.append(p * len(o)); tot.append(o); pos += o.r_bruto.mean() > 0
        n = o.r_bruto - o.coste_r
        print(f'  {k} {d.index[0].date()}→{d.index[-1].date()}: n={len(o)} bruto {o.r_bruto.mean():+.3f} t {t(o.r_bruto):.2f} | coste {o.coste_r.mean():.3f} | neto {n.mean():+.3f} t {t(n):.2f} | placebo p95 {np.percentile(p,95):+.3f}')
    a_ = pd.concat(tot); pl = np.sum(plac, axis=0) / len(a_); n = a_.r_bruto - a_.coste_r; n2 = a_.r_bruto - 2 * a_.coste_r
    print(f'  JUNTOS n={len(a_)} bruto {a_.r_bruto.mean():+.3f} | neto {n.mean():+.3f} t {t(n):.2f} | ×2 {n2.mean():+.3f} | placebo media {pl.mean():+.3f} p95 {np.percentile(pl,95):+.3f} | mercados bruto>0 {pos}/{len(tot)}')
    return a_, n, n2, pl, pos, len(tot)
print('\n=== DECIDE: 1985-10 → 2002-12 ===')
a, n, n2, pl, pos, nm = bloque('1985-10', '2002', US)
c = [t(n) >= 2 and n.mean() > 0, a.r_bruto.mean() > np.percentile(pl, 95), pos >= 3, n2.mean() > 0]
print('criterios 1-4:', c, '→', 'PASA' if all(c) else 'NO PASA')
an = n.groupby(a.fecha.dt.year).sum(); print('años netos +:', f'{(an>0).sum()}/{len(an)}', ' '.join(f'{y}:{v:+.1f}' for y, v in an.items()))
for x, y in (('1985-10', '1993'), ('1994', '2002')):
    s = a[(a.fecha >= x) & (a.fecha <= y + '-12-31')]; m = s.r_bruto - s.coste_r; print(f'  {x}-{y}: n={len(s)} neto {m.mean():+.3f} t {t(m):.2f}')
print('\n=== Colas sin stop (1985-2002) ===')
w = a.assign(n=n).nsmallest(5, 'n'); print('5 peores:', ', '.join(f'{d.date()} {m} {v:+.1f} R' for d, m, v in w[['fecha', 'm', 'n']].values))
g = a.assign(n=n).groupby('fecha').n.sum().sort_index(); cum = g.cumsum(); print(f'peor racha (suma de mercados, R): {(cum.cummax()-cum).max():.1f}; peor día de señal {g.min():+.1f} R')
print(f'con la demo (0,30 % por ATR = por R): peor op {n.min()*0.30:+.1f} %, peor día de señal {g.min()*0.30:+.1f} %')
print('\n=== Informativo: S&P 1970-01 → 1985-09 (H/L dudosos) ===')
bloque('1970', '1985-09', {'ES': US['ES']})
print('\n=== Referencia con los mismos datos y coste en %: 2003-2025 ===')
bloque('2003', '2025', US)

# Añadido tras ver los datos (INFORMATIVO, no decide): Yahoo antiguo tiene C = máximo del día en el 16-21 % de las
# sesiones del Russell antes de 2003 y en el 10 % del S&P 1985-93 (máximos/mínimos reconstruidos). Repetimos solo con
# los tramos que parecen limpios (C = máximo ≤ 7 %): NDX 1985-2002, DJI 1992-2002, S&P 1994-2002.
print('\n=== Informativo tras revisar calidad de datos: solo tramos limpios ===')
lim = []
for k, a_, b_ in (('NQ', '1985-10', '2002'), ('YM', '1992', '2002'), ('ES', '1994', '2002')):
    x = bloque(a_, b_, {k: US[k]})[0]; lim.append(x)
x = pd.concat(lim); m = x.r_bruto - x.coste_r
print(f'  LIMPIOS JUNTOS n={len(x)} neto {m.mean():+.3f} t {t(m):.2f}')
