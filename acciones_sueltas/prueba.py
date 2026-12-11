"""P1 acciones sueltas: reversión IBS (A) y decil 5 días (B). Ver PREREGISTRO.md."""
import io, sys, json, time, urllib.request, concurrent.futures as cf
import numpy as np, pandas as pd

UA = {"User-Agent": "Mozilla/5.0"}
def bajar(sym):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=11y&interval=1d&events=div,splits"
    for _ in range(3):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))["result" if False else "chart"]["result"][0]
            q = d["indicators"]["quote"][0]; adj = d["indicators"]["adjclose"][0]["adjclose"]
            idx = pd.to_datetime(d["timestamp"], unit="s").normalize()
            df = pd.DataFrame({"o": q["open"], "h": q["high"], "l": q["low"], "c": q["close"], "a": adj}, index=idx)
            f = df["a"] / df["c"]
            return sym, pd.DataFrame({"o": df.o*f, "h": df.h*f, "l": df.l*f, "c": df.a}).dropna()
        except Exception:
            time.sleep(1)
    return sym, None

csv = urllib.request.urlopen("https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv").read().decode()
syms = [s.replace(".", "-") for s in pd.read_csv(io.StringIO(csv))["Symbol"]]
with cf.ThreadPoolExecutor(16) as ex:
    res = dict(ex.map(bajar, syms))
res = {k: v for k, v in res.items() if v is not None and len(v) > 1500}
print("acciones con datos:", len(res), "de", len(syms))
C = pd.DataFrame({k: v.c for k, v in res.items()}); H = pd.DataFrame({k: v.h for k, v in res.items()}); L = pd.DataFrame({k: v.l for k, v in res.items()})
C = C[C.index >= "2016-01-01"]; H = H.loc[C.index]; L = L.loc[C.index]

ibs = (C - L) / (H - L).replace(0, np.nan)
sigA = ibs < 0.2
r5 = C / C.shift(5) - 1
sigB = r5.rank(axis=1, pct=True) <= 0.10
ret = {"A": C.shift(-1) / C - 1, "B": C.shift(-5) / C - 1}
noches = {"A": 1, "B": 5}
COSTE, FIN = 6.0, 1.5  # pb

def resumen(sig, R, n, mult=1.0, rng=None, reps=200, ini=None, fin=None):
    m = (C.index >= ini) & (C.index <= fin)
    s = sig[m]; r = R[m] * 1e4
    coste = (COSTE + FIN * n) * mult
    valid = s & r.notna()
    dia = r.where(valid).mean(axis=1)           # media por día de las señales
    nd = valid.sum(axis=1)
    ops = int(nd.sum()); dias = dia.dropna()
    # placebo: mismo nº de señales por día, acciones al azar entre las que tienen retorno
    pl = np.zeros(reps); ok = r.notna().values; rv = r.values; ndv = nd.values
    for k in range(reps):
        tot = 0.0; cnt = 0
        for i in np.where(ndv > 0)[0]:
            cand = np.where(ok[i])[0]
            pick = rng.choice(cand, size=min(ndv[i], len(cand)), replace=False)
            tot += rv[i, pick].sum(); cnt += len(pick)
        pl[k] = tot / cnt
    bruto = float(r.where(valid).stack().mean()); pm = pl.mean()
    # t por días del exceso (dia - media placebo diaria aprox = pm)
    exc_d = dias - pm
    t = exc_d.mean() / (exc_d.std() / np.sqrt(len(exc_d)))
    años = (pd.Timestamp(fin) - pd.Timestamp(ini)).days / 365.25
    return dict(ops=ops, ops_año=round(ops / años), bruto_pb=round(bruto, 2), placebo_pb=round(pm, 2), placebo_p95=round(np.percentile(pl, 95), 2),
                exceso_bruto=round(bruto - pm, 2), coste=round(coste, 1), exceso_neto=round(bruto - pm - coste, 2),
                neto_vs_cero=round(bruto - coste, 2), t_exceso=round(t, 2))

rng = np.random.default_rng(1)
for ventana, (ini, fin) in {"AJUSTE 2016-2022": ("2016-01-01", "2022-12-31")}.items():
    print("\n==", ventana)
    for nombre, sig in (("A", sigA), ("B", sigB)):
        for mult in (1.0, 2.0):
            print(nombre, f"coste x{mult:g}", resumen(sig, ret[nombre], noches[nombre], mult, rng, 100, ini, fin))
if len(sys.argv) > 1 and sys.argv[1] == "oos":
    print("\n== FUERA DE MUESTRA 2023-2026 (abierto una vez)")
    for nombre, sig in (("A", sigA), ("B", sigB)):
        for mult in (1.0, 2.0):
            print(nombre, f"coste x{mult:g}", resumen(sig, ret[nombre], noches[nombre], mult, rng, 100, "2023-01-01", "2026-12-04"))
