"""v21: H1 roll de índices (energía), H2 clima en granos (jul-ago), H3 RB lunes en sesión. Ver PREREGISTRO.md."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from metodo.embudo import embudo, t_agrupado  # noqa: E402

DATOS = RAIZ / "datos_diversificadora"
CORTE = "2023-01-01"
SPEC = {  # tick, $/tick, mult, ticks de deslizamiento total
    "CL": (0.01, 10, 1000, 1), "BZ": (0.01, 10, 1000, 1), "HO": (0.0001, 4.2, 42000, 1),
    "RB": (0.0001, 4.2, 42000, 1), "NG": (0.001, 10, 10000, 1), "GC": (0.1, 10, 100, 1),
    "SI": (0.005, 25, 5000, 1), "HG": (0.0005, 12.5, 25000, 1), "ZC": (0.25, 12.5, 50, 2),
    "ZS": (0.25, 12.5, 50, 2), "KE": (0.25, 12.5, 50, 2), "ZM": (0.1, 10, 100, 2),
    "ZL": (0.01, 6, 600, 2), "LE": (0.025, 10, 400, 2), "HE": (0.025, 10, 400, 2),
}


def sesiones(m: str, semilla: int | None = None) -> pd.DataFrame:
    d = pd.read_csv(DATOS / f"{m}.csv", parse_dates=["Date"]).rename(columns=str.lower)
    d = d.rename(columns={"date": "fecha"}).dropna()
    d = d[(d.fecha >= "2001-01-01") & (d[["open", "high", "low", "close"]] > 0).all(axis=1)]
    d = d[d.high >= d.low].reset_index(drop=True)
    d["atr"] = (d.high - d.low).rolling(20).mean().shift()
    d = d[~np.isclose(d.open, d.close.shift()) & d.atr.notna() & (d.atr > 0)].reset_index(drop=True)
    if semilla is not None:  # motor: velas barajadas entre días y centradas (nada que ganar)
        rng = np.random.default_rng(semilla)
        rel = d[["high", "low", "close"]].sub(d.open, axis=0).div(d.atr, axis=0)
        rel = rel.iloc[rng.permutation(len(rel))].reset_index(drop=True)
        rel["close"] -= np.nanmean(rel.close)
        for c in ("high", "low", "close"):
            d[c] = d.open + rel[c] * d.atr
        d["high"] = d[["high", "close", "open"]].max(axis=1)
        d["low"] = d[["low", "close", "open"]].min(axis=1)
    tick, vt, mult, slip = SPEC[m]
    d["coste_r"] = (5 + slip * vt) / (d.atr * mult)
    # corto con stop a 1 ATR
    toca = d.high >= d.open + d.atr
    d["r_corto"] = np.where(toca, -1.0, (d.open - d.close) / d.atr)
    d["mercado"] = m
    mes = d.fecha.dt.to_period("M")
    d["nhabil"] = d.groupby(mes).cumcount() + 1
    d["año"] = d.fecha.dt.year
    return d


def senal(d, h):
    if h == "H1":
        return d.nhabil.between(5, 9), d.nhabil.between(12, 20)
    if h == "H2":
        jj = d.fecha.dt.month.isin([7, 8])
        return jj, ~jj
    lun = d.fecha.dt.dayofweek == 0
    return lun, ~lun


HIP = {"H1": (["CL", "BZ", "HO", "RB", "NG"], ["GC", "SI", "HG", "ZC", "ZS", "KE", "LE", "HE"]),
       "H2": (["ZC", "ZS", "ZM", "ZL"], ["KE"]),
       "H3": (["RB", "HO", "CL", "BZ"], [])}


def ops_de(h, mercados, semilla=None):
    out, pool = [], []
    for m in mercados:
        d = sesiones(m, semilla)
        s, p = senal(d, h)
        out.append(d[s]); pool.append(d[p])
    return pd.concat(out), pd.concat(pool)


def placebo_fn(ops, pool):
    ajuste = ops[ops.fecha < CORTE]
    pool = pool[pool.fecha < CORTE]
    cuenta = ajuste.groupby(["mercado", "año"]).size()
    grupos = {k: g.r_corto.to_numpy() for k, g in pool.groupby(["mercado", "año"])}

    def f(s):
        rng = np.random.default_rng(s)
        r = [rng.choice(grupos[k], n, replace=len(grupos[k]) < n) for k, n in cuenta.items() if k in grupos]
        return np.concatenate(r)
    return f


def informe(h):
    princ, rep = HIP[h]
    ops, pool = ops_de(h, princ)
    print(f"\n===== {h}: principales {princ} =====")
    tabla = pd.DataFrame({"fecha": ops.fecha, "r_bruto": ops.r_corto, "coste_r": ops.coste_r})
    res = embudo(tabla, n_pruebas=3, corte_oos=CORTE, placebo=placebo_fn(ops, pool),
                 paseo=lambda s: ops_de(h, princ, semilla=s + 1)[0].query("fecha < @CORTE").r_corto.to_numpy(),
                 familia="v21-futuros", regla={"h": h, "mercados": princ})
    print(res)
    aj = ops[ops.fecha < CORTE]
    oos = ops[ops.fecha >= CORTE]
    print("\nPor mercado (ajuste 2001-22 | fuera 2023-26), R/op:")
    for m in princ + rep:
        o, _ = ops_de(h, [m])
        a, b = o[o.fecha < CORTE], o[o.fecha >= CORTE]
        na, nb = a.r_corto - a.coste_r, b.r_corto - b.coste_r
        tag = "" if m in princ else " (réplica)"
        print(f"  {m}{tag}: n {len(a)} bruto {a.r_corto.mean():+.3f} coste {a.coste_r.mean():.3f} neto {na.mean():+.3f} "
              f"t {t_agrupado(na.to_numpy(), a.fecha.dt.to_period('W').astype(str).to_numpy()):.2f} | "
              f"n {len(b)} neto {nb.mean():+.3f}")
    # comparación directa con las sesiones del placebo (ajuste)
    pa = pool[pool.fecha < CORTE]
    print(f"\nSesiones de la regla (ajuste) bruto {aj.r_corto.mean():+.3f} vs resto {pa.r_corto.mean():+.3f}; "
          f"fuera {oos.r_corto.mean():+.3f} vs {pool[pool.fecha >= CORTE].r_corto.mean():+.3f}")
    return ops


if __name__ == "__main__":
    for h in ("H1", "H2", "H3"):
        informe(h)
