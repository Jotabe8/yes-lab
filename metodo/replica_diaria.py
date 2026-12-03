"""Cruce diario de cada cuenta real con su réplica del Strategy Tester (fidelidad, REGLA_PARADA_V2 §1).

La réplica la hace `ea/vivo/pc/replica_lab.ps1` cada noche en el MT5 de laboratorio (nunca en el de una cuenta):
el mismo EA y el mismo .set de `ea/vivo/cuentas.csv`, con ticks reales, sobre los últimos días. Deja en la carpeta
de réplica un CSV por cuenta, EA y símbolo (`<login>_<ea>_<símbolo>.csv`, mismo formato que el CSV real del EA) y
`periodo.txt` (`desde;hasta`, fechas del test).

Por cada día del periodo (desde el arranque de la cuenta) compara la cuenta real con la réplica:
  DUPLICADA     la cuenta hizo más operaciones que la réplica (p. ej. dos MT5 abiertos en la misma cuenta)
  FALTA EN REAL la réplica opera y la cuenta no (EA quitado, terminal cerrado, fallo en silencio)
  SOBRA EN REAL la cuenta opera y la réplica no (EA o .set equivocado, filtro distinto)
  LADO DISTINTO o R DISTINTA (|ΔR| > 0,15 R)
y sobre los últimos 10 días con operación aplica la regla: 2 o más días desparejados, o ΔR medio > 0,15 R → REVISAR.
Los precios del laboratorio (servidor de prueba de FTMO) no son idénticos a los de la cuenta: por eso la tolerancia.

    python -m metodo.replica_diaria --real estado_mt5/csv --replica estado_mt5/replica
"""
from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

import pandas as pd

from metodo.comparar_ops import cargar_mt5
from metodo.inventario import VIVO, leer_cuentas

MAX_DR = 0.15          # |R real − R réplica| tolerada por operación (REGLA_PARADA_V2)
VENTANA = 10           # días con operación que mira la regla de desparejados
MAX_DESPAREJADOS = 2   # 2 o más de 10 → revisar


def cargar(ruta: Path) -> pd.DataFrame:
    """cargar_mt5 quitando filas repetidas de la misma posición: con dos MT5 abiertos en la misma cuenta, los dos
    escriben el cierre de cada posición en el mismo CSV (UK100 del 03-12: 2 posiciones, 4 filas)."""
    with open(ruta, "rb") as f:
        cod = "utf-16" if f.read(2) in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    crudo = pd.read_csv(ruta, sep=";", encoding=cod, dtype=str)
    limpio = crudo.drop_duplicates(subset=["posicion"] if "posicion" in crudo.columns else None)
    if len(limpio) == len(crudo):
        return cargar_mt5(str(ruta))
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t) / "ops.csv"
        limpio.to_csv(tmp, sep=";", index=False)
        return cargar_mt5(str(tmp))


def comparar_dias(real: pd.DataFrame, replica: pd.DataFrame, desde, hasta) -> pd.DataFrame:
    """Una fila por día con operación en la cuenta o en la réplica: n_real, n_rep, lados, R y el veredicto."""
    desde, hasta = pd.Timestamp(desde).normalize(), pd.Timestamp(hasta).normalize()
    filas = []
    dias_r = {d: g.sort_values("hora") for d, g in real.groupby(real.hora.dt.normalize())}
    dias_m = {d: g.sort_values("hora") for d, g in replica.groupby(replica.hora.dt.normalize())}
    for d in sorted(set(dias_r) | set(dias_m)):
        if not (desde <= d <= hasta):
            continue
        r = dias_r.get(d, real.iloc[0:0])
        m = dias_m.get(d, replica.iloc[0:0])
        fila = {"dia": d.date(), "n_real": len(r), "n_rep": len(m), "r_real": None, "r_rep": None, "dr": None}
        if len(r) and len(m):
            fila.update(r_real=float(r.r.iloc[0]), r_rep=float(m.r.iloc[0]), dr=float(r.r.iloc[0] - m.r.iloc[0]))
        if len(r) > 1 and len(r) > len(m):
            v = "DUPLICADA"
        elif len(m) and not len(r):
            v = "FALTA EN REAL"
        elif len(r) and not len(m):
            v = "SOBRA EN REAL"
        elif r.lado.iloc[0] != m.lado.iloc[0]:
            v = "LADO DISTINTO"
        elif abs(fila["dr"]) > MAX_DR:
            v = "R DISTINTA"
        else:
            v = "ok"
        fila["veredicto"] = v
        filas.append(fila)
    return pd.DataFrame(filas, columns=["dia", "n_real", "n_rep", "r_real", "r_rep", "dr", "veredicto"])


def regla(dias: pd.DataFrame) -> tuple[str, str]:
    """('SEGUIR' | 'REVISAR', explicación) con los últimos VENTANA días con operación."""
    u = dias.tail(VENTANA)
    if u.empty:
        return "SEGUIR", "sin operaciones en el periodo"
    desp = int(u.veredicto.isin(["DUPLICADA", "FALTA EN REAL", "SOBRA EN REAL", "LADO DISTINTO"]).sum())
    dr = u.dr.dropna()
    dr_media = float(dr.mean()) if len(dr) else 0.0
    texto = f"últimos {len(u)} días con operación: {desp} desparejados, ΔR medio {dr_media:+.3f}"
    if desp >= MAX_DESPAREJADOS or abs(dr_media) > MAX_DR:
        return "REVISAR", texto
    return "SEGUIR", texto


def informe(dir_real: Path, dir_replica: Path, vivo: Path = VIVO) -> tuple[list[str], bool]:
    """Líneas para el informe diario y si hay algo que revisar."""
    lineas, alerta = [], False
    per = dir_replica / "periodo.txt"
    if not per.exists():
        return ["réplica: no hay periodo.txt (la réplica del laboratorio no se ha ejecutado)"], True
    desde_rep, hasta = per.read_text(encoding="utf-8-sig").strip().split(";")[:2]
    lineas.append(f"réplica del laboratorio: {desde_rep} a {hasta}")
    for c in leer_cuentas(vivo):
        if not c["login"].isdigit():
            continue
        nombre = f"{c['cuenta']} | {c['ea']} {c['simbolo']}"
        f_rep = dir_replica / f"{c['login']}_{c['ea']}_{c['simbolo']}.csv"
        if not f_rep.exists():
            lineas.append(f"{nombre}: sin réplica")
            alerta = True
            continue
        f_real = dir_real / c["csv_real"]
        vacio = pd.DataFrame({"hora": pd.to_datetime([]), "lado": [], "r": []})
        real = cargar(f_real) if f_real.exists() else vacio
        rep = cargar(f_rep) if f_rep.stat().st_size else vacio
        desde = max(pd.Timestamp(c["desde"]), pd.Timestamp(desde_rep))
        dias = comparar_dias(real, rep, desde, hasta)
        estado, texto = regla(dias)
        malos = dias[dias.veredicto != "ok"]
        lineas.append(f"{nombre}: {len(dias) - len(malos)} de {len(dias)} días cuadran | {texto} -> {estado}")
        for _, d in malos.iterrows():
            extra = f", R real {d.r_real:+.2f} vs réplica {d.r_rep:+.2f}" if d.dr is not None and pd.notna(d.dr) else ""
            lineas.append(f"  {d.dia}: {d.veredicto} (real {d.n_real} ops, réplica {d.n_rep}{extra})")
        alerta |= estado == "REVISAR" or not malos.empty
    lineas.append("-> REVISAR" if alerta else "-> todo cuadra")
    return lineas, alerta


def _main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--real", required=True, type=Path, help="carpeta con los CSV reales (estado_mt5/csv)")
    ap.add_argument("--replica", required=True, type=Path, help="carpeta de la réplica (estado_mt5/replica)")
    a = ap.parse_args()
    lineas, _ = informe(a.real, a.replica)
    print("\n".join(lineas))


if __name__ == "__main__":
    _main()
