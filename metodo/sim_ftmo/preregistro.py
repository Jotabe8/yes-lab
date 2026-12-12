"""Chequeo del preregistro de una idea (C del motor mejor). El ejecutor no corre una idea sin esta ficha.

Formato (Markdown), secciones obligatorias y no vacías:
  ## Origen          una palabra: publicada | propia | extension
  ## Mecanismo       quién pierde dinero y por qué, en una frase o más
  ## Predicciones    al menos 2 viñetas ("- ") con lo que debe pasar además de ganar dinero
  ## Variantes       nº entero de variantes que se van a mirar (cuenta para n_pruebas)
  ## Criterio de descarte   cuándo se abandona, escrito antes de mirar datos
"""
from __future__ import annotations

import re
from pathlib import Path

ORIGENES = ("publicada", "propia", "extension")
SECCIONES = ("Origen", "Mecanismo", "Predicciones", "Variantes", "Criterio de descarte")


def leer(ruta) -> dict:
    texto = Path(ruta).read_text(encoding="utf-8")
    partes = re.split(r"^##\s+(.+?)\s*$", texto, flags=re.M)
    return {partes[i].strip(): partes[i + 1].strip() for i in range(1, len(partes) - 1, 2)}


def comprobar(ruta) -> tuple[dict, list[str]]:
    """Devuelve (ficha, fallos). Sin fallos = preregistro válido. ficha: origen, n_variantes, predicciones."""
    sec, fallos = leer(ruta), []
    for s in SECCIONES:
        if not sec.get(s):
            fallos.append(f"falta o está vacía la sección '{s}'")
    origen = sec.get("Origen", "").lower().split()[0] if sec.get("Origen") else ""
    if sec.get("Origen") and origen not in ORIGENES:
        fallos.append(f"Origen '{origen}' no es uno de {ORIGENES}")
    pred = [l for l in sec.get("Predicciones", "").splitlines() if l.lstrip().startswith("- ")]
    if sec.get("Predicciones") and len(pred) < 2:
        fallos.append(f"hacen falta ≥ 2 predicciones del mecanismo (hay {len(pred)})")
    m = re.search(r"\d+", sec.get("Variantes", ""))
    if sec.get("Variantes") and not m:
        fallos.append("Variantes debe contener un número entero")
    n = int(m.group()) if m else 0
    return {"origen": origen, "n_variantes": n, "predicciones": pred}, fallos
