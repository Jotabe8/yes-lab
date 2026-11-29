"""US100, actas del FOMC: posiciones abiertas a las 20:57 y movimiento 20:58-21:02 en R (informativo, a posteriori).
Usa el motor de analisis.py (se ejecuta entero: tarda unos 3 min)."""
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("analisis.py", encoding="utf8").read().replace("Path(__file__).resolve().parent", "Path('.').resolve()"))
A = sorted(act)
print("Abiertas a 20:57 en días de actas:")
for i, r in b.iterrows():
    o = OPS[i]; t = pd.DatetimeIndex(o["tp"][0]); k = t.searchsorted(t[0].normalize() + T("20:57:00"))
    px = o["tp"][1][k]; R = o["R"]; L = o["lado"]
    fav = max((o["tp"][2][:k] - o["px"]).max() if L == 1 else (o["px"] - o["tp"][3][:k]).max(), 0) / R
    dist = L * (px - o["px"]) / R + (0 if fav >= 2 else 1)
    w = slice(k + 1, k + 5); adv = (px - o["tp"][3][w].min() if L == 1 else o["tp"][2][w].max() - px) / R
    print(t[0].date(), f"R ahora {L*(px-o['px'])/R:+.2f} | distancia al stop {dist:.2f} R | peor movimiento 20:58-21:02 {adv:.2f} R | final {r.r:+.2f} {r.tipo} | riesgo {r.riesgo}")
v = pd.concat([lee("US100_M1_DUKA_2018_2022.csv", hasta="2021-09-01"), lee("US100_cash_M1_FTMO.csv", desde="2021-09-01"), lee("US100_cash_M1_FTMO_2026-09-01_2026-10-29.csv")])
v = v[~v.index.duplicated()].sort_index()
dd = v.groupby(v.index.normalize()).agg(h=("high", "max"), l=("low", "min"))
R = (.15 * (dd.h - dd.l).rolling(14).mean().shift(1))
def mov(dias):
    z = []
    for x in dias:
        w = v[x + T("20:57:00"):x + T("21:01:59")]
        if len(w) < 4 or x not in R.index: continue
        p = w.open.iloc[0]; z.append(max(w.high.iloc[1:].max() - p, p - w.low.iloc[1:].min()) / R[x])
    return pd.Series(z).describe(percentiles=[.5, .9, .95]).round(2).to_dict()
print("Movimiento máximo (peor lado) 20:58-21:02 desde 20:57, en R (ATR aprox. por rango):")
print(" actas", mov(A)); print(" FOMC ", mov(sorted(FOMC)))
# lo mismo: regla d = cerrar a las 20:57 solo si el stop está a menos de X R
for X in (0.5, 1, 1.5, 2, 99):
    c = 0; n = 0
    for i, r in b.iterrows():
        o = OPS[i]; t = pd.DatetimeIndex(o["tp"][0]); k = t.searchsorted(t[0].normalize() + T("20:57:00")); px = o["tp"][1][k]; L = o["lado"]
        fav = max((o["tp"][2][:k] - o["px"]).max() if L == 1 else (o["px"] - o["tp"][3][:k]).max(), 0) / o["R"]
        if L * (px - o["px"]) / o["R"] + (0 if fav >= 2 else 1) < X: c += r.r - r.rb; n += 1
    print(f"cerrar si el stop está a < {X} R: {n} cierres, coste {c:+.2f} R en total = {c/AN['US100']:+.2f} R/año")
# placebo: coste de cerrar a las 20:57 un día cualquiera
e = []
for i, r in u.iterrows():
    if OPS[i]["fomc"]: continue
    h, tp_, rr = base(OPS[i], [OPS[i]["te"].normalize() + T("20:57:00")])
    if tp_ == "NOTICIA": e.append(r.r - rr)
e = pd.Series(e); print(f"Placebo, cerrar a 20:57 cualquier día: n {len(e)}, coste {e.mean():+.3f} R por cierre (t {e.mean()/e.std()*len(e)**.5:.2f})")
