"""
Comprueba que el ORB_US100 v0.16 se ejecuta en demo/real igual que en el backtest.

Uso:
    python analizar_forward.py ORB_live_v16.csv [ORB_backtest_v16.csv]

- ORB_live_v16.csv: lo escribe el EA en demo/real (MetaTrader\\Common\\Files).
- ORB_backtest_v16.csv: backtest de las MISMAS fechas que el forward
  (US100.cash, datos de FTMO, mismos parametros). Opcional pero recomendado.

Por que no se decide con el profit factor (backtest del 27/09/2026):
con 30 % de aciertos y desviacion de 2,3 R por operacion, un sistema con el
edge real da PF >= 1,15 en 40 operaciones solo el 61 % de las veces, y uno
sin edge el 35 %. 40-60 operaciones no distinguen un sistema bueno de uno
malo. La evidencia del edge es el backtest (628 ops, t = 2,5). El forward
sirve para comprobar que la EJECUCION es igual que en el backtest.

Puertas:
    - Coincidencia operacion a operacion con el backtest >= 90 % (mismo dia y lado)
    - Slippage medio (entrada + salida por stop) < 10 % del stop
    - Comision real por lote: se informa; si no es ~0 hay que recalcular el backtest
"""
import sys
import pandas as pd

SLIP_GATE, MATCH_GATE = 10.0, 90.0


def load(path):
    df = pd.read_csv(path, sep=";", encoding="latin-1")
    df.columns = [c.strip() for c in df.columns]
    for c in df.columns:
        if c not in ("Fecha", "Hora", "Simbolo", "Lado", "Salida"):
            df[c] = pd.to_numeric(df[c], errors="coerce")
    df["dt"] = pd.to_datetime(df["Fecha"] + " " + df["Hora"], format="%Y.%m.%d %H:%M")
    return df


def f(x, d=2, pct=False):
    return f"{x:.{d}f}".replace(".", ",") + (" %" if pct else "")


def pf(s):
    g, l = s[s > 0].sum(), -s[s < 0].sum()
    return g / l if l > 0 else float("inf")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    lv = load(sys.argv[1])
    n = len(lv)
    slip = lv["SlipPctStop"].mean()
    comm_lot = lv["Comision"].sum() / lv["Lotes"].sum() if lv["Lotes"].sum() else 0
    out = [f"# Forward ORB_US100 v0.16 ({lv['dt'].min().date()} a {lv['dt'].max().date()})", ""]
    out += ["| Metrica | Valor |", "| --- | --- |",
            f"| Operaciones | {n} |",
            f"| R medio por operacion | {f(lv['R'].mean(), 3)} (backtest +0,23) |",
            f"| Profit factor (solo informativo) | {f(pf(lv['PnL_neto']))} |",
            f"| Aciertos | {f((lv['PnL_neto'] > 0).mean() * 100, 1, True)} (backtest 31 %) |",
            f"| Slippage medio / maximo (% del stop) | {f(slip, 2, True)} / {f(lv['SlipPctStop'].max(), 2, True)} |",
            f"| Comision real por lote | {f(comm_lot)} |"]
    gates = [("Slippage medio < 10 % del stop", slip < SLIP_GATE, f(slip, 2, True))]

    if len(sys.argv) > 2:
        bt = load(sys.argv[2])
        bt = bt[(bt["dt"] >= lv["dt"].min().normalize()) & (bt["dt"] <= lv["dt"].max().normalize() + pd.Timedelta(days=1))]
        m = lv.merge(bt, on="Fecha", how="outer", suffixes=("_live", "_bt"), indicator=True)
        both = m[m["_merge"] == "both"]
        same_side = (both["Lado_live"] == both["Lado_bt"]).sum()
        same_exit = (both["Salida_live"] == both["Salida_bt"]).sum()
        total = len(m)
        match = same_side / total * 100 if total else 0
        out += ["", "## Comparacion con el backtest de las mismas fechas", "",
                f"- Dias con operacion en alguno de los dos: {total}",
                f"- Mismo dia y mismo lado: {same_side} ({f(match, 1, True)})",
                f"- Mismo tipo de salida (SL / cierre EA): {same_exit} de {len(both)}",
                f"- Solo en demo: {(m['_merge'] == 'left_only').sum()} · solo en backtest: {(m['_merge'] == 'right_only').sum()}",
                f"- Diferencia media de R (demo - backtest): {f((both['R_live'] - both['R_bt']).mean(), 3)}",
                "", "| Fecha | Lado demo | Lado bt | Salida demo | Salida bt | R demo | R bt |", "| --- | --- | --- | --- | --- | --- | --- |"]
        for _, r in m.sort_values("Fecha").iterrows():
            out.append(f"| {r['Fecha']} | {r.get('Lado_live', '')} | {r.get('Lado_bt', '')} | {r.get('Salida_live', '')} | {r.get('Salida_bt', '')} | {r.get('R_live', '')} | {r.get('R_bt', '')} |")
        gates.append(("Coincidencia con el backtest >= 90 %", match >= MATCH_GATE, f(match, 1, True)))
    else:
        out += ["", "Sin backtest de las mismas fechas: no se puede comprobar la coincidencia operacion a operacion."]

    out += ["", "## Puertas", ""]
    for name, ok, val in gates:
        out.append(f"- {'OK' if ok else 'NO'} · {name}: {val}")
    if abs(comm_lot) > 0.5:
        out.append(f"- AVISO · Comision real de {f(comm_lot)} por lote: recalcular el backtest con ella antes de comprar.")
    ok = all(g[1] for g in gates) and len(gates) > 1
    out += ["", "**Veredicto:** " + ("APTO: la ejecucion reproduce el backtest." if ok else
            "PENDIENTE: falta el backtest de las mismas fechas." if len(gates) == 1 and gates[0][1] else
            "REVISAR: la ejecucion no reproduce el backtest; ver la puerta que falla.")]
    text = "\n".join(out)
    print(text)
    with open("informe_forward.md", "w", encoding="utf-8") as fh:
        fh.write(text + "\n")


if __name__ == "__main__":
    main()
