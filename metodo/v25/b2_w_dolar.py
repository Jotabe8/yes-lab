"""v25 b2: patrón en W del dólar en los fixings (ver PREREGISTRO.md). Datos: M1 Dukascopy del PC (hora NY+7)."""
import sys, os
import numpy as np, pandas as pd
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", ".."))
from metodo.cesta import cesta, resumen_miembros
from metodo.embudo import embudo, t_stat

DATOS = sys.argv[1] if len(sys.argv) > 1 else "/mnt/user-data/uploads/Prop Firm Challenges/data"
USD = {"EURUSD": -1, "GBPUSD": -1, "USDJPY": 1, "XAUUSD": -1}     # signo de "comprar dólar"
COM = {"EURUSD": 0.5e-4, "GBPUSD": 0.5e-4, "USDJPY": 0.5e-4, "XAUUSD": 0.3e-4}
# pata: (zona, inicio, fin, +1 comprar dólar / -1 vender)
PATAS = {"T_pre": ("Asia/Tokyo", "07:55", "09:54", 1), "T_post": ("Asia/Tokyo", "09:56", "11:55", -1),
         "E_pre": ("Europe/Berlin", "12:15", "14:14", 1), "L_pre": ("Europe/London", "14:00", "15:59", 1),
         "L_post": ("Europe/London", "16:01", "18:00", -1)}
K = 0.25


def cargar(sim):
    d = pd.read_csv(f"{DATOS}/{sim}_M1_DUKA.csv", parse_dates=["time"])
    ny = (d.time - pd.Timedelta(hours=7)).dt.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT")
    ok = ny.notna(); d = d[ok]; ny = ny[ok]
    utc = ny.dt.tz_convert("UTC").dt.tz_localize(None).to_numpy().astype("datetime64[m]").astype(np.int64)
    h = d.spread.to_numpy() / 2
    o, hi, lo = d.open.to_numpy() + h, d.high.to_numpy() + h, d.low.to_numpy() + h
    sp = d.spread.to_numpy()
    dia = d.time.dt.date            # día FX (cierre 17:00 NY = 00:00 del archivo)
    g = pd.DataFrame({"h": hi, "l": lo, "c": d.close.to_numpy() + h, "dia": dia.to_numpy()}).groupby("dia")
    di = pd.DataFrame({"h": g.h.max(), "l": g.l.min(), "c": g.c.last(), "n": g.h.size()})
    di = di[di.n > 600]
    tr = pd.concat([di.h - di.l, (di.h - di.c.shift()).abs(), (di.l - di.c.shift()).abs()], axis=1).max(axis=1)
    atr = tr.rolling(14).mean().shift(1)
    return utc, o, hi, lo, sp, atr


def operar(utc, o, hi, lo, sp, i0, i1, s, dist):
    e = o[i0]; stop = e - s * dist
    hh, ll = hi[i0:i1], lo[i0:i1]
    malo = np.where((ll <= stop) if s > 0 else (hh >= stop))[0]
    if len(malo):
        j = i0 + malo[0]
        px = o[j] if ((s > 0 and o[j] <= stop) or (s < 0 and o[j] >= stop)) else stop
        return s * (px - e) / dist, sp[j]
    return s * (o[i1] - e) / dist, sp[i1]


def ops_pata(sim, datos, zona, ini, fin, lado, desplazar=0):
    utc, o, hi, lo, sp, atr = datos
    fechas = pd.bdate_range("2018-01-03", "2026-10-21")
    filas = []
    for f in fechas:
        a = pd.Timestamp(f"{f.date()} {ini}", tz=zona) + pd.Timedelta(hours=desplazar)
        b = pd.Timestamp(f"{f.date()} {fin}", tz=zona) + pd.Timedelta(hours=desplazar)
        ma, mb = [int(t.tz_convert("UTC").tz_localize(None).to_datetime64().astype("datetime64[m]").astype(np.int64))
                  for t in (a, b)]
        i0, i1 = np.searchsorted(utc, ma), np.searchsorted(utc, mb)
        if i0 >= len(utc) or i1 >= len(utc) or utc[i0] - ma > 2 or utc[i1] - mb > 5 or i1 - i0 < 60:
            continue
        # ATR del día FX de la entrada (días anteriores): día FX = fecha NY+7 de la entrada
        dfx = (pd.Timestamp(utc[i0], unit="m").tz_localize("UTC").tz_convert("America/New_York")
               + pd.Timedelta(hours=7)).date()
        at = atr.get(dfx, np.nan)
        if not np.isfinite(at) or at <= 0:
            continue
        s = USD[sim] * lado; dist = K * at
        rb, sx = operar(utc, o, hi, lo, sp, i0, i1, s, dist)
        ri, _ = operar(utc, o, hi, lo, sp, i0, i1, -s, dist)
        coste = (sp[i0] / 2 + sx / 2 + COM[sim] * o[i0]) / dist
        filas.append((f, rb, coste, ri, s * (o[i1] - o[i0]) / o[i0] * 1e4))
    return pd.DataFrame(filas, columns=["fecha", "r_bruto", "coste_r", "r_inv", "pb"])


if __name__ == "__main__":
    datos = {s: cargar(s) for s in USD}
    mie, desp = {}, {}
    for p, (z, a, b, l) in PATAS.items():
        mie[p] = pd.concat([ops_pata(s, datos[s], z, a, b, l).assign(sim=s) for s in USD], ignore_index=True)
        desp[p] = pd.concat([ops_pata(s, datos[s], z, a, b, l, desplazar=3).assign(sim=s) for s in USD],
                            ignore_index=True)
    out = ["Patas (bruto en pb del precio y en R; neto en R; solo para leer):"]
    for p in PATAS:
        g, h = mie[p], desp[p]
        n = g.r_bruto - g.coste_r
        out.append(f"  {p:7s} n {len(g):5d} bruto {g.pb.mean():+.2f} pb (t {t_stat(g.pb.to_numpy()):+.2f}) "
                   f"{g.r_bruto.mean():+.4f} R  coste {g.coste_r.mean():.4f} R  neto {n.mean():+.4f} "
                   f"(t {t_stat(n.to_numpy()):+.2f})  OOS neto {n[g.fecha >= '2023-01-01'].mean():+.4f} | "
                   f"desplazada 3 h bruto {h.pb.mean():+.2f} pb")
        for s, gs in g.groupby("sim"):
            out.append(f"      {s}: bruto {gs.pb.mean():+.2f} pb  neto {(gs.r_bruto-gs.coste_r).mean():+.4f} R")
    # implicación: fix − desplazada 3 h, todas las patas juntas en pb
    a = pd.concat([mie[p].pb for p in PATAS]).to_numpy(); b = pd.concat([desp[p].pb for p in PATAS]).to_numpy()
    t_imp = (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    out.append(f"\nImplicación fix − desplazada 3 h: {a.mean():+.2f} − {b.mean():+.2f} pb, t {t_imp:+.2f}")
    ops, origen = cesta({k: v for k, v in mie.items()}, preregistro=list(PATAS),
                        origenes={k: "publicada" for k in PATAS})
    bru = ops.r_bruto.to_numpy(); inv = pd.concat([m.r_inv for m in mie.values()], ignore_index=True).to_numpy()
    placebo = lambda sd: np.where(np.random.default_rng(sd).random(len(bru)) < 0.5, bru, inv)
    res = embudo(ops[["fecha", "r_bruto", "coste_r"]], n_pruebas=2, corte_oos="2023-01-01", placebo=placebo,
                 origen=origen, riesgo=0.01 / len(PATAS), implicaciones={"fix − desplazada 3 h": t_imp},
                 familia="fixes de divisa", regla={"v": "v25 b2 W 5 patas"})
    out.append("\n" + str(res))
    txt = "\n".join(out); print(txt)
    open(os.path.join(AQUI, "b2_salida.txt"), "w").write(txt + "\n")
