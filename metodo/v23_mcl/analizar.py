"""v23 · ORB en juego (V2) en MCL / MGC con coste CME. Preregistro: PREREGISTRO.md. Uso: python -m metodo.v23_mcl.analizar"""
import glob, os
import numpy as np, pandas as pd
from metodo.embudo import embudo, t_agrupado, t_requerido
from metodo.hipotesis import monotonia

D = os.path.dirname(__file__); V13 = os.path.join(D, "..", "v13")
MULT = {"USOIL": 100.0, "XAUUSD": 10.0}          # MCL 100 barriles, MGC 10 onzas
COSTE_USD = 4.0                                    # comisión 2 $ + 2 ticks (1 $ cada uno) por contrato
out = []
def p(*a): s = " ".join(str(x) for x in a); out.append(s); print(s)

df = pd.concat([pd.read_csv(f) for f in glob.glob(f"{V13}/datos/*.csv")])
df["fecha"] = pd.to_datetime(df.fecha)
df = df[(df.fecha >= "2012-03-01") & df.sim.isin(MULT) & df.lado.notna()].copy()
ev = pd.read_csv("/mnt/project-files/busqueda-v9/eventos.csv", parse_dates=["fecha"])
dato = set(ev[ev.evento.isin(["NFP", "CPI"])].fecha)
df = df[~((df.sim == "XAUUSD") & df.fecha.isin(dato))]
df["usd_r"] = df.dist * df.sim.map(MULT)          # $ por contrato que vale 1 R
df["c"] = COSTE_USD / df.usd_r
df["neto"] = df.r - df.c; df["n2"] = df.r - 2 * df.c; df["nc"] = df.r_contra - df.c
df["semana"] = df.fecha.dt.to_period("W").astype(str)
ej_all = df[df.rrango >= 1.5].copy()
v018 = pd.read_csv(f"{V13}/serie_v018_be.csv", parse_dates=["d"]).set_index("d").R.rename("v018")
rng = np.random.default_rng(23)

def resumen(nom, x):
    p(f"{nom:28s} n {len(x):5d} | bruto {x.r.mean():+.3f} | coste {x.c.mean():.3f} R | neto {x.neto.mean():+.3f} "
      f"(t sem {t_agrupado(x.neto.values, x.semana.values):5.2f}) | x2 {x.n2.mean():+.3f} | contra {x.nc.mean():+.3f}")

def evaluar(nombre, sims):
    p(f"\n===== {nombre} =====")
    todos = df[df.sim.isin(sims)]; ej = ej_all[ej_all.sim.isin(sims)]
    resumen("incondicional", todos); resumen("EN JUEGO", ej)
    for s in sims:
        resumen(f"  {s}", ej[ej.sim == s])
    resumen("  2012-03 → 2019-06", ej[ej.fecha < "2019-07-01"]); resumen("  2019-07 → 2026-11", ej[ej.fecha >= "2019-07-01"])
    resumen("  2023-26 (ya visto en v13)", ej[ej.fecha >= "2023-01-01"])
    p("  neto por año:", ej.groupby(ej.fecha.dt.year).neto.mean().round(2).to_dict())
    p("  coste medio en $/op por contrato: stop medio", round(ej.usd_r.mean(), 1), "$ → coste", round(ej.c.mean(), 3), "R")
    mono = monotonia(todos.rrango.values, todos.neto.values, grupos=todos.semana.values)
    p(f"  Predicción 1 dosis (quintiles de rango relativo, todos los días ORB): medias {mono['medias']} p {mono['p']:.3f} → {'SÍ' if mono['monotono'] else 'NO'}")
    p(f"  Predicción 2 lado contrario < 0: {ej.nc.mean():+.3f} → {'SÍ' if ej.nc.mean() < 0 else 'NO'}")
    m2 = ej[ej.fecha >= "2019-07-01"]
    p(f"  Predicción 3 2.ª mitad > 0 y x2 > 0: {m2.neto.mean():+.3f} / {ej.n2.mean():+.3f} → {'SÍ' if m2.neto.mean() > 0 and ej.n2.mean() > 0 else 'NO'}")
    grupos = {s: todos[todos.sim == s].r.values for s in sims}; tam = ej.groupby("sim").size().to_dict()
    plac = lambda s: np.concatenate([np.random.default_rng(s).choice(grupos[k], tam.get(k, 0), replace=False) for k in sims])
    ops = pd.DataFrame({"fecha": ej.fecha.values, "r_bruto": ej.r.values, "coste_r": ej.c.values})
    fac = pd.DataFrame({"v018": v018})
    t_mono = 2.0 if mono["monotono"] else 0.0
    res = embudo(ops, n_pruebas=4, corte_oos="2023-01-01", placebo=plac, n_placebo=500, origen="publicada",
                 implicaciones={"dosis (MR)": t_mono, "lado contrario": -t_agrupado(ej.nc.values, ej.semana.values)},
                 factores=fac)
    p(str(res))
    j = pd.concat([ej.groupby("fecha").neto.sum(), v018], axis=1, sort=True).fillna(0)
    p(f"  corr diaria con ORB US100 v018: {j.corr().iloc[0,1]:+.3f}")
    return ej

ej1 = evaluar("H1 MCL solo", ["USOIL"])
ej2 = evaluar("H2 MCL + MGC (oro sin NFP/IPC)", ["USOIL", "XAUUSD"])
for nom, ej in (("H1", ej1), ("H2", ej2)):
    n = ej.neto.values; t_op = n.mean() / (n.std(ddof=1) / np.sqrt(len(n))); t_s = t_agrupado(n, ej.semana.values)
    se = n.std(ddof=1) / np.sqrt(len(n)) * max(1.0, t_op / t_s if t_s > 0 else 1.0)
    rec = (t_requerido(4) - 1.645) * se
    p(f"{nom}: media neta {n.mean():+.3f} R, recorte {rec:.3f} → recortada {n.mean() - rec:+.3f} R/op")
    ej[["fecha", "sim", "r", "c", "usd_r", "rrango"]].assign(recorte=rec).to_csv(f"{D}/ops_{nom}.csv", index=False, float_format="%.6g")
open(f"{D}/salida.txt", "w").write("\n".join(out) + "\n")
