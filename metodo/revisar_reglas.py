"""Revisión diaria de las cuentas reales contra las reglas de cada EA, sin réplica (elegido por Jorge el 05-12-2026).

Lee lo que el PC ya copia en `estado_mt5\\`: los CSV de operaciones (`csv\\`) y el log de EAs de cada terminal y
día (`logs\\<aaaammdd>_<terminal>.txt`, copia de las 22:50). Para cada fila de `ea/vivo/cuentas.csv` y cada día
desde su arranque comprueba:
  DUPLICADA      más de una posición del mismo EA y símbolo en el día (las reglas permiten una)
  RIESGO ALTO    riesgo de la operación por encima del máximo del .set (+15 % por redondeo de lotes)
  FUERA DE HORA  entrada (ORB en juego) o salida (ORB US100) fuera de su ventana
  SIN DECISIÓN   hay log del terminal ese día pero el EA no escribió su línea diaria (EA quitado o parado)
  DOS DECISIONES el EA escribió su línea dos veces (dos gráficos o dos MT5 en la misma cuenta)
  TARDE / FALLO  el EA llegó tarde a la entrada o avisó de un fallo de datos u orden rechazada
No ve una entrada en el lado o al precio equivocado: eso solo lo vería una réplica.

    python -m metodo.revisar_reglas "estado_mt5"          # carpeta con csv\\ y logs\\
"""
from __future__ import annotations

import argparse
import re
from datetime import timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

from metodo.inventario import VIVO, leer_cuentas

TOL_RIESGO = 1.15
ZONAS = {0: "Europe/Berlin", 1: "Europe/London", 2: "Asia/Tokyo", 3: "America/New_York"}
NY = ZoneInfo("America/New_York")
SRV_MAS_NY = timedelta(hours=7)          # hora del servidor FTMO = Nueva York + 7 h
PROBLEMA = re.compile(r"tarde|FALLO|RECHAZADA|SIN DATOS|sin ATR|sin velas|entrada tardia", re.I)


def leer_set(ruta: Path) -> dict[str, str]:
    crudo = ruta.read_bytes()
    texto = crudo.decode("utf-16") if crudo[:2] in (b"\xff\xfe", b"\xfe\xff") else crudo.decode("utf-8-sig")
    return dict(l.split("=", 1) for l in texto.splitlines() if "=" in l and not l.startswith(";"))


def riesgo_max(s: dict[str, str]) -> float:
    """Mayor riesgo en % que puede usar el EA con ese .set."""
    claves = [k for k in s if re.fullmatch(r"Inp(Risk\w*Pct|RiesgoPct)", k)]
    return max(float(s[k]) for k in claves)


def leer_ops(ruta: Path) -> pd.DataFrame:
    """Una fila por posición: dia, entrada (o None), salida, riesgo_pct. Quita filas repetidas de la misma posición
    (dos MT5 en la misma cuenta escriben cada cierre dos veces)."""
    cols = ["dia", "entrada", "salida", "riesgo_pct"]
    if not ruta.exists():
        return pd.DataFrame(columns=cols)
    crudo = ruta.read_bytes()
    cod = "utf-16" if crudo[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    df = pd.read_csv(ruta, sep=";", encoding=cod).drop_duplicates()
    if "posicion" in df.columns:                                       # ORB en juego (PlantillaPropEA)
        df = df.drop_duplicates(subset="posicion")
        ent = pd.to_datetime(df.apertura, format="%Y.%m.%d %H:%M:%S")
        riesgo = (df.beneficio / df.r_bruto).abs() / 10000 * 100     # cuentas de 10.000
        out = pd.DataFrame({"dia": ent.dt.normalize(), "entrada": ent,
                            "salida": pd.to_datetime(df.cierre, format="%Y.%m.%d %H:%M:%S"), "riesgo_pct": riesgo})
    else:                                                              # ORB US100: Fecha/Hora = salida
        sal = pd.to_datetime(df.Fecha + " " + df.Hora.astype(str).str[:5], format="%Y.%m.%d %H:%M")
        out = pd.DataFrame({"dia": sal.dt.normalize(), "entrada": pd.NaT, "salida": sal, "riesgo_pct": df.RiesgoPct})
    return out.reset_index(drop=True)


def ventana_v2(dia: pd.Timestamp, s: dict[str, str]) -> tuple[pd.Timestamp, pd.Timestamp]:
    """Fin del rango de apertura (hora del servidor) y fin de la ventana de entrada (+15 min)."""
    z = ZoneInfo(ZONAS[int(s["InpZona"])])
    loc = pd.Timestamp(dia.date()).tz_localize(z) + timedelta(
        hours=int(s["InpAperturaHora"]), minutes=int(s["InpAperturaMin"]) + int(s["InpRangoMin"]))
    srv = (loc.tz_convert(NY) + SRV_MAS_NY).tz_localize(None)
    return srv, srv + timedelta(minutes=15)


def lineas_log(dir_logs: Path, dia: pd.Timestamp, terminales: str) -> list[str] | None:
    """Líneas del log de EAs de ese día en los terminales de la cuenta; None si no hay ninguna copia."""
    hay, out = False, []
    for t in terminales.split("|"):
        f = dir_logs / f"{dia:%Y%m%d}_{t}.txt"
        if f.exists():
            hay = True
            out += f.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    return out if hay else None


def decisiones(lineas: list[str], ea: str, simbolo: str, dia: pd.Timestamp) -> list[str]:
    """Línea diaria del EA: 'ORB: ...' (ORB US100) o '<símbolo> <aaaa.mm.dd>: ...' (ORB en juego)."""
    marca = f"{ea} ({simbolo},"
    if ea.startswith("ORB_US100"):
        return [l for l in lineas if marca in l and "\tORB: " in l]
    if ea.startswith("Centinela"):
        # Centinela no escribe una línea diaria fija: vale cualquier línea suya de ese día
        return [l for l in lineas if marca in l]
    return [l for l in lineas if marca in l and f"{simbolo} {dia:%Y.%m.%d}: " in l]


def _segundos(linea: str) -> int:
    h, m, sg = linea.split("\t")[2].split(".")[0].split(":")
    return int(h) * 3600 + int(m) * 60 + int(sg)


def revisar_fila(c: dict, dir_estado: Path, hasta: pd.Timestamp, vivo: Path = VIVO) -> list[str]:
    s = leer_set(vivo / "sets" / c["set"])
    rmax = riesgo_max(s) * TOL_RIESGO
    ops = leer_ops(dir_estado / "csv" / c["csv_real"])
    avisos = []
    for dia in pd.bdate_range(c["desde"], hasta):
        o = ops[ops.dia == dia]
        if len(o) > 1:
            avisos.append(f"{dia:%d-%m} DUPLICADA: {len(o)} posiciones")
        for _, op in o.iterrows():
            if op.riesgo_pct > rmax:
                avisos.append(f"{dia:%d-%m} RIESGO ALTO: {op.riesgo_pct:.2f} % (máximo del .set {riesgo_max(s):.2f} %)")
            if c["ea"].startswith("ORB_EnJuego"):
                ini, fin = ventana_v2(dia, s)
                if not ini <= op.entrada <= fin:
                    avisos.append(f"{dia:%d-%m} FUERA DE HORA: entrada {op.entrada:%H:%M}, ventana {ini:%H:%M}-{fin:%H:%M}")
            elif not (op.salida.hour * 100 + op.salida.minute) <= int(s.get("InpFlatTime", "2230")) + 5:
                avisos.append(f"{dia:%d-%m} FUERA DE HORA: salida {op.salida:%H:%M}")
        lineas = lineas_log(dir_estado / "logs", dia, c["terminal"])
        if lineas is None:
            continue
        d = decisiones(lineas, c["ea"], c["simbolo"], dia)
        if not d and o.empty:
            avisos.append(f"{dia:%d-%m} SIN DECISIÓN: el EA no escribió su línea del día (¿quitado, parado u otra versión?)")
        horas = sorted(_segundos(l) for l in d)
        # solo ORB en juego (una línea por día); el ORB US100 escribe varias "ORB:" en la misma decisión
        if c["ea"].startswith("ORB_EnJuego") and any(b - a <= 120 for a, b in zip(horas, horas[1:])):
            avisos.append(f"{dia:%d-%m} DOS DECISIONES: el EA escribió su línea dos veces a la vez (¿dos gráficos o dos MT5?)")
        for texto in dict.fromkeys(l.split("\t")[-1] for l in d if PROBLEMA.search(l)):
            avisos.append(f"{dia:%d-%m} TARDE/FALLO: {texto[:120]}")
    return avisos


def informe(dir_estado: Path, hasta=None, vivo: Path = VIVO) -> tuple[list[str], bool]:
    hasta = pd.Timestamp(hasta or pd.Timestamp.now().normalize() - timedelta(days=1))
    out, alerta = [f"Revisión de reglas hasta el {hasta:%d-%m-%Y}"], False
    for c in leer_cuentas(vivo):
        if not c["login"].isdigit():
            continue
        avisos = revisar_fila(c, dir_estado, hasta, vivo)
        out.append(f"{c['cuenta']} | {c['ea']} {c['simbolo']}: " + ("OK" if not avisos else f"{len(avisos)} avisos"))
        out += ["  " + a for a in avisos]
        alerta |= bool(avisos)
    out.append("-> REVISAR" if alerta else "-> todo cumple las reglas")
    return out, alerta


def _main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("estado", type=Path, help="carpeta estado_mt5 (con csv\\ y logs\\)")
    ap.add_argument("--hasta", help="último día a revisar (por defecto, ayer)")
    a = ap.parse_args()
    print("\n".join(informe(a.estado, a.hasta)[0]))


if __name__ == "__main__":
    _main()
