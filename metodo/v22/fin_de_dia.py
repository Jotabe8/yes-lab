"""v22 · Reversión de fin de día a nivel de índice (preregistro metodo/v22/PREREGISTRO.md).
Uso: fin_de_dia.py SIM dir_velas año salida.csv. M1 bid/ask Dukascopy -> precio medio, hora local."""
import sys, glob, os
from datetime import date
import numpy as np, pandas as pd

# zona, cierre de la sesión al contado (minutos locales) según la fecha
MERC = {
    "GER40": ("Europe/Berlin", lambda f: 17 * 60 + 30),
    "UK100": ("Europe/London", lambda f: 16 * 60 + 30),
    "JP225": ("Asia/Tokyo", lambda f: 15 * 60 if f < date(2024, 11, 5) else 15 * 60 + 30),
    "US100": ("America/New_York", lambda f: 16 * 60),
    "US500": ("America/New_York", lambda f: 16 * 60),
}

def cargar(d, lado, tz):
    fs = [f for f in sorted(glob.glob(f"{d}/*-m1-{lado}-*.csv")) if os.path.getsize(f) > 0]
    df = pd.concat([pd.read_csv(f) for f in fs]).drop_duplicates("timestamp").sort_values("timestamp")
    df.index = pd.DatetimeIndex(pd.to_datetime(df.timestamp, unit="ms", utc=True)).tz_convert(tz)
    return df[["open", "high", "low", "close"]]

def tramo(g, lado, ent, dist):
    """R de una operación con stop a dist, vela a vela, huecos a la apertura de la vela; salida al cierre del tramo."""
    stop = ent - lado * dist
    lo, hi, op = g.low.values, g.high.values, g.open.values
    for i in range(len(lo)):
        if lado == 1 and lo[i] <= stop: return ((stop if i == 0 else min(stop, op[i])) - ent) / dist
        if lado == -1 and hi[i] >= stop: return (ent - (stop if i == 0 else max(stop, op[i]))) / dist
    return lado * (g.close.values[-1] - ent) / dist

def precio_en(g, t, minuto):
    """Apertura de la vela de ese minuto (o la primera posterior dentro de 3 min)."""
    s = g[(t >= minuto) & (t < minuto + 3)]
    return s.open.iloc[0] if len(s) else np.nan

if __name__ == "__main__":
    sim, d, anio, salida = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    tz, cierre = MERC[sim]
    b, a = cargar(d, "bid", tz), cargar(d, "ask", tz)
    idx = b.index.intersection(a.index); b, a = b.loc[idx], a.loc[idx]
    m = (b + a) / 2
    fechas = np.array(m.index.date)
    dias, grupos = [], {}
    for f, g in m.groupby(fechas):
        if f.weekday() >= 5: continue
        t = g.index.hour * 60 + g.index.minute
        tc = cierre(f)
        ses = g[(t >= tc - 8 * 60) & (t < tc)]
        fin = g[(t >= tc - 30) & (t < tc)]
        if len(ses) < 120 or len(fin) < 20: continue
        grupos[f] = g
        dias.append(dict(fecha=f, h=ses.high.max(), l=ses.low.min(), c=fin.close.iloc[-1]))
    dd = pd.DataFrame(dias).set_index("fecha")
    pc = dd.c.shift(1)
    dd["c_prev"] = pc
    dd["atr"] = pd.concat([dd.h - dd.l, (dd.h - pc).abs(), (dd.l - pc).abs()], axis=1).max(axis=1).rolling(14).mean().shift(1)
    filas = []
    for f, g in grupos.items():
        if f.year != anio or not np.isfinite(dd.atr[f]) or not np.isfinite(dd.c_prev[f]): continue
        t = g.index.hour * 60 + g.index.minute
        tc, c0, dist = cierre(f), dd.c_prev[f], 0.15 * dd.atr[f]
        fila = dict(fecha=f, sim=sim, atr=dd.atr[f], dist=dist)
        # principal: señal cierre de ayer -> Tc-60; se salta Tc-60..Tc-30; se opera Tc-30 -> Tc
        for nom, sig_fin, ent_ini in (("", tc - 60, tc - 30), ("_p", tc - 210, tc - 180)):
            p_sig, p_ent = precio_en(g, t, sig_fin), precio_en(g, t, ent_ini)
            tr = g[(t >= ent_ini) & (t < ent_ini + 30)]
            if not (np.isfinite(p_sig) and np.isfinite(p_ent)) or len(tr) < 20 or p_sig == c0: continue
            rod = p_sig / c0 - 1
            lado = -1 if rod > 0 else 1  # contra el recorrido del día
            fila.update({f"rod{nom}": rod, f"px{nom}": p_ent, f"lado{nom}": lado,
                         f"r{nom}": tramo(tr, lado, p_ent, dist), f"r_sigue{nom}": tramo(tr, -lado, p_ent, dist)})
        filas.append(fila)
    pd.DataFrame(filas).to_csv(salida, index=False, float_format="%.6g")
    print(sim, anio, len(filas))
