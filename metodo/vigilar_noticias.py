"""Vigilancia semanal de noticias para los EAs (pedida por Jorge el 22-12-2026).

Lee el calendario público de FTMO de una semana y lo cruza con las listas de noticias que lleva escritas el EA
(STD_IPC, STD_PIB, STD_NFP, STD_FOMC, STD_ACTAS de ORB_US100_AGR_v024). Avisa de:
  FALTA EN EL EA   evento restringido por FTMO (USD o índices US) que el EA no tiene en sus listas a esa hora:
                   se arregla añadiendo la fecha a InpStdExtraNY en el .set de la fondeada.
  NO RESTRINGIDO   fecha de las listas del EA que FTMO no marca como restringida esa semana (FTMO a veces la marca
                   tarde: solo es aviso; el EA cerrará de más, no de menos).
  ALTO IMPACTO USD todas las noticias USD de impacto alto, con su hora de Madrid: es la lista que cuenta para la
                   regla de ±5 min de FundingPips en cuenta Master, que el filtro de los EAs NO cubre.
FTMO solo publica la semana en curso, así que conviene ejecutarlo el lunes por la mañana.

    python -m metodo.vigilar_noticias                    # semana actual (lunes a domingo)
    python -m metodo.vigilar_noticias --desde 2026-12-21
"""
from __future__ import annotations

import argparse
import json
import re
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

API = "https://gw2.ftmo.com/public-api/v1/economic-calendar?dateFrom={}&dateTo={}&timezone=Europe/Madrid"
EA = Path(__file__).resolve().parent.parent / "ea" / "vivo" / "mq5" / "ORB_US100_AGR_v024.mq5"
NY = ZoneInfo("America/New_York")
MADRID = ZoneInfo("Europe/Madrid")
# Hora NY a la que el EA espera cada lista (StdVentanaNY): 8:30 IPC/PIB/NFP, 14:00 FOMC/actas
HORA_LISTA = {"STD_IPC": "08:30", "STD_PIB": "08:30", "STD_NFP": "08:30", "STD_FOMC": "14:00", "STD_ACTAS": "14:00"}


def listas_ea(ruta: Path = EA) -> dict[str, set[str]]:
    """Fechas (AAAA-MM-DD, día de Nueva York) de cada lista STD_* del .mq5."""
    texto = ruta.read_text(encoding="utf-8", errors="ignore")
    out = {}
    for nombre in HORA_LISTA:
        bloque = re.search(rf"string {nombre} =(.*?);", texto, re.S).group(1)
        out[nombre] = {f.replace(".", "-") for f in re.findall(r"\d{4}\.\d{2}\.\d{2}", bloque)}
    return out


def calendario(desde: date, hasta: date) -> list[dict]:
    req = urllib.request.Request(API.format(desde, hasta), headers={"User-Agent": "yes-lab"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["items"]


def afecta_us100(ev: dict) -> bool:
    ins = (ev.get("instrument") or "").upper()
    return ins == "USD" or "US" in ins and "IND" in ins


def revisar(items: list[dict], listas: dict[str, set[str]], desde: date, hasta: date) -> list[str]:
    lineas = []
    restringidos = set()
    for ev in items:
        t = datetime.fromisoformat(ev["date"])
        ny = t.astimezone(NY)
        if ev.get("restriction") and afecta_us100(ev):
            clave = (ny.strftime("%Y-%m-%d"), ny.strftime("%H:%M"))
            restringidos.add(clave)
            cubierto = any(clave[0] in fechas and HORA_LISTA[n] == clave[1] for n, fechas in listas.items())
            if not cubierto:
                lineas.append(f"FALTA EN EL EA   {t.astimezone(MADRID):%d-%m %H:%M} Madrid  {ev['title']} "
                              f"→ añadir a InpStdExtraNY: {ny:%Y.%m.%d %H:%M}")
    for nombre, fechas in listas.items():
        for f in sorted(fechas):
            if desde.isoformat() <= f <= hasta.isoformat() and (f, HORA_LISTA[nombre]) not in restringidos:
                lineas.append(f"NO RESTRINGIDO   {f} {HORA_LISTA[nombre]} NY  {nombre} está en el EA y FTMO no lo marca (aún)")
    for ev in items:
        if ev.get("impact") == "high" and (ev.get("instrument") or "").upper() == "USD":
            t = datetime.fromisoformat(ev["date"]).astimezone(MADRID)
            lineas.append(f"ALTO IMPACTO USD {t:%a %d-%m %H:%M} Madrid  {ev['title']}"
                          + ("  (restringido FTMO)" if ev.get("restriction") else ""))
    return lineas


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde", type=date.fromisoformat, help="lunes de la semana (por defecto, la actual)")
    ap.add_argument("--ea", type=Path, default=EA)
    a = ap.parse_args()
    hoy = datetime.now(MADRID).date()
    desde = a.desde or hoy - timedelta(days=hoy.weekday())
    hasta = desde + timedelta(days=6)
    items = calendario(desde, hasta)
    print(f"Calendario FTMO {desde} a {hasta}: {len(items)} eventos")
    if not items:
        print("AVISO: FTMO no devuelve eventos para esa semana (solo publica la semana en curso)")
        return
    for l in revisar(items, listas_ea(a.ea), desde, hasta) or ["Sin avisos"]:
        print(l)


if __name__ == "__main__":
    main()
