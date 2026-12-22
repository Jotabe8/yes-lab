"""Coste de la ventana de noticias de Centinela v004 frente a v003 (22-12-2026).
Parte de las 854 ops del tester (v002 con filtro FTMO = v003 sin cortes) y aplica las reglas de la v004:
- con posición: se cierra en el minuto T-(V+1) de cada noticia (precio = apertura de esa vela M1);
- no se abre si el minuto de entrada cae en [T-10, T+V+3] (día perdido: solo vale la 1.ª señal).
Uso: python coste_noticias.py <ops_tester.csv> <calendario.csv> <carpeta data M1>"""
import sys, csv, numpy as np, pandas as pd
from pathlib import Path
ops = pd.read_csv(sys.argv[1], sep=';', parse_dates=['apertura', 'cierre'])
cal = pd.read_csv(sys.argv[2], sep=';')
D = Path(sys.argv[3])
def lee(n):
    d = pd.read_csv(D / n, usecols=['time', 'open'], parse_dates=['time']).set_index('time')
    return d[~d.index.duplicated()].sort_index().open
a = lee('US100_M1_DUKA_2018_2022.csv'); b = lee('US100_cash_M1_FTMO.csv'); c = lee('US100_cash_M1_FTMO_hasta_nov.csv')
m1 = pd.concat([a[a.index < '2023-01-01'], b[(b.index >= '2023-01-01') & (b.index < '2026-09-28')], c[c.index >= '2026-09-28']])
cal['t'] = pd.to_datetime(cal.fecha_ny + ' ' + cal.hora_ny) + pd.Timedelta(hours=7)   # hora servidor NY+7
cal = cal[(cal.hora_ny >= '09:30') & (cal.hora_ny <= '16:00')]
fed = cal[cal.titulo.isin(['Federal Funds Rate', 'FOMC Meeting Minutes'])].drop_duplicates('t').t
alto = cal[(cal.impacto == 'high') & cal.instrumento.str.contains('USD')].drop_duplicates('t').t
def precio(t):
    i = m1.index.searchsorted(t)
    return m1.iloc[i] if i < len(m1) and m1.index[i] - t < pd.Timedelta(minutes=5) else np.nan
def aplica(eventos, V):
    ev = np.sort(eventos.values)
    out = []; quitadas = cortadas = 0
    for o in ops.itertuples():
        dia = ev[(ev >= np.datetime64(o.apertura.normalize())) & (ev < np.datetime64(o.apertura.normalize() + pd.Timedelta(days=1)))]
        ent = o.apertura.floor('min')
        if any((ent >= t - pd.Timedelta(minutes=10)) and (ent <= t + pd.Timedelta(minutes=V + 3)) for t in pd.to_datetime(dia)):
            quitadas += 1; continue
        r = o.r_bruto; px = o.precio_entrada; riesgo = abs(px - o.sl_inicial); largo = o.tipo == 'cierra_largo'
        for t in sorted(pd.to_datetime(dia)):
            cm = t - pd.Timedelta(minutes=V + 1)
            if o.apertura < cm < o.cierre:
                p = precio(cm)
                if not np.isnan(p): r = ((p - px) if largo else (px - p)) / riesgo; cortadas += 1
                break
        out.append((o.apertura, r, px, riesgo))
    return pd.DataFrame(out, columns=['fecha', 'r', 'px', 'riesgo']), quitadas, cortadas
def tsem(r, f):
    m = r.mean(); g = pd.DatetimeIndex(f).to_period('W').astype(str)
    return m / (np.sqrt((pd.Series(r - m).groupby(g).sum() ** 2).sum()) / len(r))
def dd(r): e = np.cumsum(r); return float((np.maximum.accumulate(np.r_[0, e])[1:] - e).max())
anios = (ops.apertura.max() - ops.apertura.min()).days / 365.25
def linea(nombre, o, q=0, k=0, pb=0):
    r = o.r - 2 * pb * 1e-4 * o.px / o.riesgo
    d23 = o.fecha >= '2023-01-01'; a23 = (o.fecha.max() - pd.Timestamp('2023-01-01')).days / 365.25
    print(f"{nombre:44s} ops {len(o):4d} (quitadas {q:3d}, cortadas {k:3d}) | media {r.mean():+.3f} R | R/año {r.sum()/anios:+6.1f} | desde 2023 {r[d23].sum()/a23:+6.1f} | t {tsem(r.values, o.fecha):+.2f} | peor racha {dd(r.values):5.1f} R")
base = pd.DataFrame({'fecha': ops.apertura, 'r': ops.r_bruto, 'px': ops.precio_entrada, 'riesgo': (ops.precio_entrada - ops.sl_inicial).abs()})
for pb in (0, 1):
    print(f"\n=== deslizamiento {pb} pb por lado ===")
    linea('v003 (tester, Fed y actas ±2 min)', base, pb=pb)
    o, q, k = aplica(fed, 2); linea('v004 FTMO: Fed y actas, V=2 (debe = v003)', o, q, k, pb)
    o, q, k = aplica(fed, 5); linea('v004 FundingPips: Fed y actas, V=5', o, q, k, pb)
    o, q, k = aplica(pd.concat([fed, alto]), 5); linea('v004 FundingPips: todo USD alto impacto, V=5', o, q, k, pb)

# Alternativa sin cerrar antes: solo se bloquean entradas; si la op sale dentro de ±V y gana, FundingPips anula ese beneficio
def solo_entradas(eventos, V):
    ev = pd.to_datetime(np.sort(eventos.values)); out = []; q = k = 0
    for o in ops.itertuples():
        ent = o.apertura.floor('min'); dia = ev[ev.normalize() == o.apertura.normalize()]
        if any((ent >= t - pd.Timedelta(minutes=10)) and (ent <= t + pd.Timedelta(minutes=V + 3)) for t in dia): q += 1; continue
        r = o.r_bruto
        if r > 0 and any(abs(o.cierre - t) <= pd.Timedelta(minutes=V) for t in dia): r = 0; k += 1
        out.append((o.apertura, r, o.precio_entrada, abs(o.precio_entrada - o.sl_inicial)))
    return pd.DataFrame(out, columns=['fecha', 'r', 'px', 'riesgo']), q, k
print("\n=== alternativa FundingPips: no cerrar antes (cortadas = ganancias anuladas) ===")
o, q, k = solo_entradas(pd.concat([fed, alto]), 5); linea('solo bloquear entradas, todo USD alto, V=5', o, q, k, 0); linea('  ídem con 1 pb', o, q, k, 1)
