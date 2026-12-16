# Prueba B del PREREGISTRO.md: ORB en juego V2 en HK50/AUS200/EU50/FRA40 con el motor de metodo/v13/orb_en_juego.py.
# Datos: M1 Dukascopy del PC (data/<INS>_M1_DUKA.csv, hora servidor = NY+7, bid + columna spread en puntos).
# Uso: python prueba_b_v2.py <dir_datos> [GER40]   (GER40 = control: debe reproducir metodo/v13/datos/GER40_*.csv)
import sys, os
from datetime import date
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../v13'))
from orb_en_juego import tramo
MERC = {  # instrumento, zona, apertura y salida en minutos locales
    'HK50': ('HKGIDXHKD', 'Asia/Hong_Kong', 9 * 60 + 30, 15 * 60 + 55),
    'AUS200': ('AUSIDXAUD', 'Australia/Sydney', 10 * 60, 15 * 60 + 55),
    'EU50': ('EUSIDXEUR', 'Europe/Berlin', 9 * 60, 17 * 60 + 25),
    'FRA40': ('FRAIDXEUR', 'Europe/Paris', 9 * 60, 17 * 60 + 25),
    'GER40': ('DEUIDXEUR', 'Europe/Berlin', 9 * 60, 17 * 60 + 25),
}
def cargar(d, ins, tz):
    x = pd.read_csv(f'{d}/{ins}_M1_DUKA.csv')
    ny = pd.DatetimeIndex(pd.to_datetime(x.time) - pd.Timedelta(hours=7)).tz_localize('America/New_York', ambiguous='NaT', nonexistent='NaT')
    x.index = ny; x = x[x.index.notna()]; x.index = x.index.tz_convert(tz)
    h = x.spread / 2
    return pd.DataFrame({'open': x.open + h, 'high': x.high + h, 'low': x.low + h, 'close': x.close + h})
def correr(sim, d):
    ins, tz, a0, fin = MERC[sim]; m = cargar(d, ins, tz); fechas = np.array(m.index.date); dias = []
    for f, g in m.groupby(fechas):
        if f.weekday() >= 5: continue
        t = g.index.hour * 60 + g.index.minute
        ses = g[(t >= a0) & (t < fin)]; rg = g[(t >= a0) & (t < a0 + 10)]
        if len(ses) < 60 or len(rg) < 7: continue
        dias.append(dict(fecha=f, h=ses.high.max(), l=ses.low.min(), c=ses.close.iloc[-1], rh=rg.high.max(), rl=rg.low.min()))
    dd = pd.DataFrame(dias).set_index('fecha'); pc = dd.c.shift(1)
    dd['atr'] = pd.concat([dd.h - dd.l, (dd.h - pc).abs(), (dd.l - pc).abs()], axis=1).max(axis=1).rolling(14).mean().shift(1)
    rango = dd.rh - dd.rl; dd['rrango'] = rango / rango.rolling(14).mean().shift(1)
    filas = []
    for f, g in m.groupby(fechas):
        if f not in dd.index or not np.isfinite(dd.atr[f]): continue
        t = g.index.hour * 60 + g.index.minute; dist = 0.15 * dd.atr[f]
        fila = dict(fecha=f, sim=sim, atr=dd.atr[f], dist=dist, rrango=dd.rrango[f])
        rg = g[(t >= a0) & (t < a0 + 10)]; O, C, H, L = rg.open.iloc[0], rg.close.iloc[-1], rg.high.max(), rg.low.min()
        post = g[(t >= a0 + 10) & (t < fin)]
        if H - L > 0 and abs(C - O) >= 0.1 * (H - L) and len(post) >= 10:
            lado = 1 if C > O else -1; ent = post.open.iloc[0]
            fila.update(lado=lado, px=ent, r=tramo(post, lado, ent, dist), r_contra=tramo(post, -lado, ent, dist))
        filas.append(fila)
    return pd.DataFrame(filas)
if __name__ == '__main__':
    d = sys.argv[1]; sims = sys.argv[2:] or ['HK50', 'AUS200', 'EU50', 'FRA40']
    for s in sims:
        o = correr(s, d); o.to_csv(f'ops_{s}.csv', index=False, float_format='%.6g'); print(s, len(o), o.lado.notna().sum())
