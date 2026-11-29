"""Efecto de la regla de noticias FTMO Standard en v022 (US100) y v004 (GER40, UK100, JP225, XAUUSD). Gestión de FONDEADA.
Motor M1 con las reglas de los EAs (v022: replica.py de yes-lab sin trailing y con BE +2R; v004: sesión local, ATR/media
de 14 sesiones del EA). Salida: ops_marcadas.csv, resumen.csv y texto. No toca ningún EA."""
import numpy as np, pandas as pd
from pathlib import Path

AQUI = Path(__file__).resolve().parent
B = AQUI.parent
D = B / "data"
T = pd.Timedelta
MIN = T("1min")
pd.set_option("display.width", 250, "display.max_columns", 60, "display.max_rows", 500, "display.float_format", "{:.3f}".format)

# ---------- eventos ----------
ev = pd.read_csv(AQUI / "datos/eventos.csv", parse_dates=["utc", "ny", "servidor"])
AF = {"US100": "USD", "XAUUSD": "USD", "GER40": "EUR", "UK100": "GBP", "JP225": "JPY"}
# no programados (Fed 3 y 15-3-2020): no se pueden evitar por adelantado, solo se cuentan
ev["prog"] = ~((ev.evento == "FOMC") & (ev.ny.dt.strftime("%H:%M") != "14:00"))
FOMC = set(ev[(ev.evento == "FOMC") & ev.prog].servidor.dt.normalize())


def eventos(sim, cal):
    if cal == "oficial":  # lista FTMO: USD -> índices USA y oro; EUR/GBP solo pares de divisas; JPY ninguno
        return ev[(ev.ftmo == 1) & (ev.divisa == "USD")] if AF[sim] == "USD" else ev.iloc[:0]
    return ev[ev.divisa == AF[sim]]  # amplia: la lista larga del encargo


def lee(f, desde=None, hasta=None):
    x = pd.read_csv(D / f, usecols=["time", "open", "high", "low", "close", "spread"], parse_dates=["time"], date_format="ISO8601")
    if desde: x = x[x.time >= desde]
    if hasta: x = x[x.time < hasta]
    return x.drop_duplicates("time").set_index("time").sort_index()


def gestiona(tp, lado, ent, R, be, fin, tipofin, cierres=()):
    """Devuelve (hora de la vela de salida, tipo, R). cierres: horas de cierre forzado (la primera que llegue manda)."""
    t, o, h, l, c, s = tp
    lim, tf = fin, tipofin
    for z, nom in cierres:
        if t[0] < z < lim: lim, tf = z, nom
    stop, ben = ent - lado * R, False
    for j in range(len(t)):
        pid = 0.0 if lado == 1 else s[j]
        if t[j] >= lim: return t[j], tf, lado * (o[j] + pid - ent) / R
        ab = o[j] + pid
        adv = l[j] if lado == 1 else h[j] + pid
        if (adv - stop) * lado <= 0:
            px = stop if (j == 0 or (ab - stop) * lado > 0) else ab  # hueco: sale a la apertura
            return t[j], ("BE" if ben else "SL"), lado * (px - ent) / R
        fav = (h[j] - ent) if lado == 1 else ent - (l[j] + pid)
        if be and not ben and fav >= be * R: stop, ben = ent, True
    return t[-1] + MIN, tf + "*", lado * (c[-1] + (0 if lado == 1 else s[-1]) - ent) / R


OPS = []


def guarda(sim, riesgo, fin, lado, R, be, tp, coste, fomc=False, nfp=False):
    ent = tp[1][0] + (tp[5][0] if lado == 1 else 0)
    OPS.append(dict(sim=sim, te=tp[0][0], fin=fin, lado=lado, px=ent, R=R, be=be, tp=tp, coste=coste, riesgo=riesgo, fomc=fomc, nfp=nfp))


def camino(w):
    return (list(w.index), *(w[k].to_numpy() for k in ("open", "high", "low", "close", "spread")))


# ---------- US100 v022 ----------
def us100():
    src = (B / "black_friday_ea/v022_v004/ORB_US100_AGR_v022.mq5").read_text(encoding="utf8", errors="ignore")
    import re
    FEST = set(pd.to_datetime(re.findall(r"\d{4}\.\d\d\.\d\d", src.split("US_HOLIDAYS[] = {")[1].split("};")[0]), format="%Y.%m.%d"))
    f = pd.concat([lee("US100_cash_M1_FTMO.csv"), lee("US100_cash_M1_FTMO_2026-09-01_2026-10-29.csv"), lee("US100_cash_M1_FTMO_hasta_nov.csv")])
    f = f[~f.index.duplicated(keep="last")].sort_index()
    g = f.groupby(f.index.normalize()).agg(h=("high", "max"), l=("low", "min"), c=("close", "last"), n=("open", "size"))
    g = g[(g.n > 60) | (g.index < "2021-09-01")].copy()
    pc = g.c.shift(1)
    tr = np.maximum(g.h - g.l, np.maximum((g.h - pc).abs(), (g.l - pc).abs()))
    g["atr"] = tr.rolling(14).mean()
    x = (g.atr / g.c).to_numpy()
    pct = np.full(len(x), np.nan)
    for i in range(266, len(x)): pct[i] = 100 * (x[i - 252:i] < x[i]).mean()
    d = pd.DataFrame({"atr": g.atr.shift(1), "pct": pd.Series(pct, g.index).shift(1)})
    v = pd.concat([lee("US100_M1_DUKA_2018_2022.csv", hasta="2021-09-01"), f[f.index >= "2021-09-01"]])
    v["spread"] = v.spread * 0.01
    m0 = v.index.hour * 60 + v.index.minute
    v = v[(m0 >= 990) & (m0 <= 1350)]
    ult = None
    for dia, w in v.groupby(v.index.normalize()):
        if dia not in d.index or not np.isfinite(d.at[dia, "pct"]) or dia in FEST: continue
        m = w.index.hour * 60 + w.index.minute
        rg = w[m < 1000]
        if len(rg) < 8 or m[0] > 992: continue
        H, L = rg.high.max(), rg.low.min()
        cu = rg.close.iloc[-1] - rg.open.iloc[0]
        if H - L <= 0 or abs(cu) < .1 * (H - L): continue
        e = w[m >= 1000]
        if not len(e) or (e.index[0] - dia) > T("16:45:00"): continue
        mult = 1.0
        if d.at[dia, "pct"] > 90:
            if ult is not None and (dia - ult).days >= 21: mult = .25
            else: continue
        ult = dia
        guarda("US100", 1.5 * mult, dia + T("22:30:00"), 1 if cu > 0 else -1, .15 * d.at[dia, "atr"], 2, camino(e), 0.0, fomc=dia in FOMC)


# ---------- V2 v004 ----------
HORQ = {"GER40": .00514, "UK100": .00791, "JP225": .01554, "XAUUSD": .00989}  # horquilla FTMO medida (% del precio)
NFP = set(pd.read_csv(B / "segundo_sistema_v13/nfp_fechas.csv").fecha)
ESP = {"GER40": ("Europe/Berlin", 540, 1045, [("DEUIDXEUR_M1_DUKA.csv", None, "2021-10-01"), ("GER40_M1_FTMO.csv", "2021-10-01", None)]),
       "UK100": ("Europe/London", 480, 985, [("GBRIDXGBP_M1_DUKA.csv", None, None)]),
       "JP225": ("Asia/Tokyo", 540, 925, [("JPNIDXJPY_M1_DUKA.csv", None, None)]),
       "XAUUSD": ("America/New_York", 500, 805, [("XAUUSD_M1_DUKA.csv", None, None)])}


def v2(sim):
    tz, a0, s0, fs = ESP[sim]
    v = pd.concat([lee(*f) for f in fs])
    v = v[~v.index.duplicated()].sort_index()
    u = (v.index - T("7h")).tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT")
    v, u = v[~u.isna()].copy(), u[~u.isna()]
    loc = u.tz_convert(tz).tz_localize(None)
    v["dl"] = loc.normalize()
    v["m"] = loc.hour * 60 + loc.minute
    v["spread"] = 0.0  # bid puro: el coste se resta aparte (como esperado_python + eval_v2)
    v = v[(v.m >= a0) & (v.m <= s0 + 5) & (loc.dayofweek < 5)]
    hist = []
    for dl, w in v.groupby("dl"):
        sal = 895 if sim == "JP225" and dl < pd.Timestamp("2024-11-05") else s0
        ss = w[w.m < sal]
        rg = ss[ss.m < a0 + 10]
        prev = hist[-15:]
        if len(ss) >= 60 and len(rg) >= 7:
            hist.append((ss.high.max(), ss.low.min(), ss.close.iloc[-1], rg.high.max() - rg.low.min()))
        if len(prev) < 15 or len(rg) < 7: continue
        H, L = rg.high.max(), rg.low.min()
        cu = rg.close.iloc[-1] - rg.open.iloc[0]
        if H - L <= 0 or abs(cu) < .1 * (H - L): continue
        tr = [max(prev[i][0] - prev[i][1], abs(prev[i][0] - prev[i - 1][2]), abs(prev[i][1] - prev[i - 1][2])) for i in range(1, 15)]
        atr, med = np.mean(tr), np.mean([p[3] for p in prev[1:]])
        if (H - L) / med < 1.5: continue
        e = w[w.m >= a0 + 10]
        if not len(e) or e.m.iloc[0] >= a0 + 12: continue
        R = .15 * atr
        guarda(sim, .5, e.index[0] + T(minutes=int(sal - e.m.iloc[0])), 1 if cu > 0 else -1, R, 0, camino(e),
               HORQ[sim] / 100 * e.open.iloc[0] / R + .03, nfp=sim == "XAUUSD" and dl.strftime("%Y-%m-%d") in NFP)


def base(o, extra=(), fomc=True):
    cz = [(z, "NOTICIA") for z in extra]
    if o["sim"] == "US100" and fomc and o["fomc"]: cz.append((o["te"].normalize() + T("20:55:00"), "FOMC"))
    h, tipo, r = gestiona(o["tp"], o["lado"], o["px"], o["R"], o["be"], o["fin"], "HORA", cz)
    return h, tipo, r - o["coste"]


us100()
for s in ESP: v2(s)
d = pd.DataFrame([{k: v for k, v in o.items() if k != "tp"} for o in OPS])
d["tx"], d["tipo"], d["r"] = zip(*[base(o) for o in OPS])
print("Ops generadas:", d.sim.value_counts().to_dict())

# ---------- validación frente a las réplicas/tester ya validados ----------
print("\n== Validación ==")


def par(nom, r, ref):
    j = r.merge(ref, on="fecha")
    n1 = r[(r.fecha >= ref.fecha.min()) & (r.fecha <= ref.fecha.max())]
    ref = ref[(ref.fecha >= r.fecha.min()) & (ref.fecha <= r.fecha.max())]
    s = f" | salida a ±2 min {((j.tx_x - j.tx_y).abs() <= T('2min')).mean():.1%}" if "tx_y" in j else ""
    print(f"{nom}: mías {len(n1)} ref {len(ref)} comunes {len(j)} | mismo lado {(j.lado_x == j.lado_y).mean():.1%} | corr R {j.r_x.corr(j.r_y):.3f} | media R mía/ref {j.r_x.mean():+.3f}/{j.r_y.mean():+.3f}{s}")


def floc(sim, te): return (te - T("7h")).dt.tz_localize("America/New_York").dt.tz_convert(ESP[sim][0]).dt.strftime("%Y-%m-%d")


esp = pd.read_csv(B / "segundo_sistema_v13/esperado_python.csv")
esp = esp[esp.en_juego == 1]
for s in ESP:
    x = d[d.sim == s].copy()
    x["fecha"] = floc(s, x.te)
    x["r"] += x.coste
    par(s + " vs esperado_python", x[["fecha", "lado", "r"]], esp[esp.sim == s][["fecha", "lado", "r"]])
    f = {"GER40": "GER40_FTMO", "XAUUSD": "XAUUSD_FTMO", "UK100": "UK100_DUKA", "JP225": "JP225_DUKA"}[s]
    q = pd.read_csv(B / f"black_friday_ea/v022_v004/ORB_EnJuego_v004_{f}_ops.csv", sep=";", encoding="latin-1")
    q["te"] = pd.to_datetime(q.apertura, format="%Y.%m.%d %H:%M:%S")
    q["tx"] = pd.to_datetime(q.cierre, format="%Y.%m.%d %H:%M:%S").dt.floor("min")
    q["fecha"] = floc(s, q.te)
    q["lado"] = q.tipo.map({"cierra_largo": 1, "cierra_corto": -1})
    q["r"] = q.r_bruto
    par(s + " vs tester v004", x[~x.nfp][["fecha", "lado", "r", "tx"]], q[["fecha", "lado", "r", "tx"]])
t = pd.read_csv(B / "black_friday_ea/v022_v004/tester_v022_1a15_historial.csv", sep=";", encoding="latin-1")
t["tx"] = pd.to_datetime(t.Fecha + " " + t.Hora, format="%Y.%m.%d %H:%M")
t["fecha"] = t.tx.dt.strftime("%Y-%m-%d")
t["lado"] = t.Lado.map({"LONG": 1, "SHORT": -1})
t["r"] = t.R
x = d[d.sim == "US100"].copy()
x["fecha"] = x.te.dt.strftime("%Y-%m-%d")
par("US100 vs tester v022 (tester con trailing del reto: la R y la salida no tienen por qué coincidir)", x[["fecha", "lado", "r", "tx"]], t[["fecha", "lado", "r", "tx"]])

# ---------- reglas ----------
d = d[~d.nfp].drop(columns=["R", "px", "be"])  # la v004 ya no opera el oro en NFP
AN = {s: (g.te.max() - g.te.min()).days / 365.25 for s, g in d.groupby("sim")}
print("\nAños de muestra:", {k: round(v, 2) for k, v in AN.items()}, d.groupby("sim").te.agg(["min", "max"]).to_string(), sep="\n")


def dentro(h, ts, des=0):  # h = minuto de la ejecución (vela M1); ventana [ev-2, ev+2)
    return [e for e in ts if e - 2 * MIN <= h < e + 2 * MIN]


filas, det = [], []
for cal in ("oficial", "amplia"):
    for s in ["US100", "GER40", "UK100", "JP225", "XAUUSD"]:
        E = eventos(s, cal)
        nombre = E.groupby("servidor").evento.agg("+".join).to_dict()
        por = {}
        for z in E.itertuples(): por.setdefault(z.servidor.normalize(), []).append((z.servidor, z.prog))
        q = d[d.sim == s]
        out = []
        for i, r0 in q.iterrows():
            o = OPS[i]
            evs = por.get(o["te"].normalize(), [])
            T0 = sorted({a for a, _ in evs})
            TP = sorted({a for a, p in evs if p})
            de, dx = dentro(o["te"], T0), dentro(r0.tx, T0)
            noabre = bool(dentro(o["te"], TP))
            ano = any(o["te"] - 2 * MIN <= e <= o["fin"] + 2 * MIN for e in TP)
            if noabre: hb, tb, rb = o["te"], "NOABRE", 0.0
            else: hb, tb, rb = base(o, [e - 3 * MIN for e in TP])
            out.append(dict(i=i, en=bool(de), sal=bool(dx), ano=ano, noabre=noabre, hb=hb, tb=tb, rb=rb,
                            vb=tb != "NOABRE" and bool(dentro(hb, T0)), vence=bool(T0 and any(o["te"] < e < r0.tx for e in T0)),
                            ev="+".join(sorted({nombre[e] for e in de + dx}))))
        q = q.join(pd.DataFrame(out).set_index("i"))
        q["afec"] = q.en | q.sal
        q["cal"] = cal
        det.append(q)
        n, N, w = len(q), AN[s], q.riesgo / q.riesgo.max()
        R0, Ra, Rb, Rc = (q.r * w).sum(), (q.r * w)[~q.ano].sum(), (q.rb * w).sum(), (q.r * w)[~q.noabre].sum()
        vc = q[~q.noabre & q.sal]
        filas.append(dict(cal=cal, sim=s, ops=n, anios=N, ops_anio=n / N, R_op=R0 / n, R_anio=R0 / N, t=q.r.mean() / q.r.std() * n ** .5,
            afectadas=int(q.afec.sum()), afec_pct=100 * q.afec.mean(), dias_calendario_pct=100 * q.afec.sum() / (N * 261),
            entra_dentro=int(q.en.sum()), sale_dentro=int(q.sal.sum()), abierta_durante_evento=int(q.vence.sum()),
            R_afec=q.r[q.afec].mean(), R_resto=q.r[~q.afec].mean(),
            a_quita=int(q.ano.sum()), a_R_de_quitadas=q.r[q.ano].mean(), a_coste_op=(R0 - Ra) / n, a_coste_anio=(R0 - Ra) / N,
            b_no_abre=int((q.tb == "NOABRE").sum()), b_cierra=int((q.tb == "NOTICIA").sum()), b_coste_op=(R0 - Rb) / n, b_coste_anio=(R0 - Rb) / N, b_infracciones=int(q.vb.sum()),
            c_no_abre=int(q.noabre.sum()), c_coste_op=(R0 - Rc) / n, c_coste_anio=(R0 - Rc) / N, c_infracciones=len(vc), c_infr_anio=len(vc) / N,
            c_tipos=str(vc.tipo.value_counts().to_dict()), riesgo_pct=q.riesgo.max()))
res, det = pd.DataFrame(filas), pd.concat(det)
res.to_csv(AQUI / "resumen.csv", index=False, float_format="%.4f")
det.drop(columns=["fin", "nfp"]).to_csv(AQUI / "ops_marcadas.csv", index=False, float_format="%.4f")
for cal in ("oficial", "amplia"):
    print(f"\n##### CALENDARIO {cal.upper()}")
    print(res[res.cal == cal].drop(columns="cal").set_index("sim").T.to_string())
of, am = det[det.cal == "oficial"], det[det.cal == "amplia"]
print("\nTipos de salida (gestión fondeada):\n", of.groupby(["sim", "tipo"]).r.agg(["count", "mean"]).to_string())
for nom, z in (("oficial", of), ("amplia", am)):
    print(f"\nAfectadas, calendario {nom}, por evento:\n", z[z.afec].groupby(["sim", "ev"]).agg(n=("r", "size"), R=("r", "mean"), suma=("r", "sum"), entra=("en", "sum"), sale=("sal", "sum")).to_string())
print("\nOperaciones afectadas fuera de la entrada (oficial):\n", of[of.sal & ~of.en][["sim", "te", "tx", "tipo", "r", "ev"]].to_string())

u = of[of.sim == "US100"]
act = set(eventos("US100", "oficial").query("evento=='ActasFOMC'").servidor.dt.normalize())
z = u[u.te.dt.normalize().isin(act)]
b = z[z.tb == "NOTICIA"]
dr = b.r - b.rb
print(f"\nUS100 en días de actas: {len(z)} ops, R media {z.r.mean():+.3f}; abiertas a las 20:57: {len(b)}; aguantar {b.r.mean():+.3f} vs cerrar {b.rb.mean():+.3f}; dif {dr.mean():+.3f} (t {dr.mean()/dr.std()*len(b)**.5:.2f}, suma {dr.sum():+.1f} R)")
ix = [i for i in u.index if OPS[i]["fomc"]]
f = pd.DataFrame([base(OPS[i], fomc=False) for i in ix], columns=["h", "tipo", "r"], index=ix)
f["v"] = [bool(dentro(h, [h.normalize() + T("21:00:00")])) for h in f.h]
df = f.r - u.r.loc[ix]
print(f"US100 en días FOMC: {len(f)} ops; con cierre 20:55 R {u.r.loc[ix].mean():+.3f}; sin cierre {f.r.mean():+.3f}; coste del cierre ya puesto {df.mean():+.3f} R/op-día (t {df.mean()/df.std()*len(f)**.5:.2f}) = {df.sum()/AN['US100']:+.2f} R/año; sin él, ejecuciones en 21:00±2: {int(f.v.sum())} {f[f.v].tipo.value_counts().to_dict()}")
gx = of[of.sim == "XAUUSD"]
print("\nOro según entre dentro o no:\n", gx.groupby("en").r.agg(["size", "mean", "sum", "std"]).to_string())
gq = gx[gx.en]
print("Oro afectado, por año:", gq.groupby(gq.te.dt.year).r.agg(["size", "sum"]).round(1).to_dict())
print("\nDesde 2022 (US100 y oro, datos recientes):")
for s in ("US100", "XAUUSD"):
    z = of[(of.sim == s) & (of.te >= "2022-01-01")]
    N, w = (z.te.max() - z.te.min()).days / 365.25, z.riesgo / z.riesgo.max()
    print(f"  {s}: {len(z)} ops, R/op {z.r.mean():+.3f}; afectadas {int(z.afec.sum())}; coste R/año: a {(z.r*w)[z.ano].sum()/N:+.2f}, b {((z.r-z.rb)*w).sum()/N:+.2f}, c {(z.r*w)[z.noabre].sum()/N:+.2f}")
# oro con ticks FTMO (tester v004): entradas en IPC / PIB avance
q = pd.read_csv(B / "black_friday_ea/v022_v004/ORB_EnJuego_v004_XAUUSD_FTMO_ops.csv", sep=";", encoding="latin-1")
q["te"] = pd.to_datetime(q.apertura, format="%Y.%m.%d %H:%M:%S")
q["tx"] = pd.to_datetime(q.cierre, format="%Y.%m.%d %H:%M:%S")
E = eventos("XAUUSD", "oficial")
q["ev"] = q.te.dt.floor("min").map(E.groupby("servidor").evento.agg("+".join).to_dict()).fillna("")
q["seg"] = (q.tx - q.te).dt.total_seconds()
print("\nOro en el tester v004 con ticks FTMO (2023-09 a 2026-11):\n", q.groupby("ev").r_bruto.agg(["size", "mean", "sum"]).to_string())
print(q[q.ev != ""][["te", "tx", "ev", "r_bruto", "seg"]].to_string())
E2 = eventos("US100", "oficial")
t["v"] = [bool(dentro(h, E2[E2.servidor.dt.normalize() == h.normalize()].servidor)) for h in t.tx]
print("US100 en el tester v022 (trailing): salidas en ventana oficial:", t[t.v][["tx", "Salida", "R"]].to_string())
