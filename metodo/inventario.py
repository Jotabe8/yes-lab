"""Inventario de lo que opera en real (`ea/vivo/`): huellas de los archivos y coherencia de `cuentas.csv`.

`ea/vivo/cuentas.csv` dice qué EA, símbolo y .set lleva cada cuenta; `ea/vivo/huellas.csv` guarda el SHA-256
de cada .mq5 y .set. El script del PC (`ea/vivo/pc/estado_mt5.ps1`) compara esas huellas con los archivos de cada
terminal y avisa en el informe diario si no coinciden.

    python -m metodo.inventario            # comprueba (falla si algo no cuadra)
    python -m metodo.inventario --escribir # recalcula huellas.csv tras cambiar un .mq5 o un .set
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import sys
from pathlib import Path

VIVO = Path(__file__).resolve().parent.parent / "ea" / "vivo"
COLUMNAS = ["cuenta", "login", "desde", "ea", "simbolo", "set", "fase_log", "csv_real", "terminal"]


def huella(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest().upper()   # PowerShell Get-FileHash da mayúsculas


def huellas(vivo: Path = VIVO) -> dict[str, str]:
    return {f"{d}/{p.name}": huella(p) for d in ("mq5", "sets") for p in sorted((vivo / d).iterdir())}


def leer_cuentas(vivo: Path = VIVO) -> list[dict]:
    with open(vivo / "cuentas.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def comprobar(vivo: Path = VIVO) -> list[str]:
    """Devuelve la lista de problemas (vacía si todo cuadra)."""
    errores = []
    filas = leer_cuentas(vivo)
    if filas and list(filas[0].keys()) != COLUMNAS:
        errores.append(f"cuentas.csv: columnas {list(filas[0].keys())}, se esperaban {COLUMNAS}")
    vistos = set()
    for i, r in enumerate(filas, start=2):
        if not (vivo / "mq5" / f"{r['ea']}.mq5").exists():
            errores.append(f"cuentas.csv línea {i}: falta mq5/{r['ea']}.mq5")
        if not (vivo / "sets" / r["set"]).exists():
            errores.append(f"cuentas.csv línea {i}: falta sets/{r['set']}")
        clave = (r["cuenta"], r["simbolo"], r["ea"])
        if clave in vistos:
            errores.append(f"cuentas.csv línea {i}: {clave} repetido")
        vistos.add(clave)
        if r["login"].isdigit() and not r["csv_real"]:
            errores.append(f"cuentas.csv línea {i}: cuenta con login sin csv_real")
    with open(vivo / "huellas.csv", newline="", encoding="utf-8") as f:
        guardadas = {r["archivo"]: r["sha256"] for r in csv.DictReader(f, delimiter=";")}
    actuales = huellas(vivo)
    for a in sorted(set(guardadas) | set(actuales)):
        if guardadas.get(a) != actuales.get(a):
            errores.append(f"huellas.csv desfasado en {a}: ejecuta python -m metodo.inventario --escribir")
    return errores


def escribir(vivo: Path = VIVO) -> None:
    with open(vivo / "huellas.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(["archivo", "sha256"])
        w.writerows(huellas(vivo).items())


def _main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--escribir", action="store_true")
    a = ap.parse_args()
    if a.escribir:
        escribir()
    errores = comprobar()
    for e in errores:
        print(e)
    print("inventario OK" if not errores else f"{len(errores)} problemas")
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    _main()
