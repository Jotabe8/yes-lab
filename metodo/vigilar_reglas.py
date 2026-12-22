"""Vigilancia semanal de cambios en las reglas de las firmas con cuentas activas (pedida por Jorge el 22-12-2026).

Descarga las páginas de reglas, se queda con el texto visible y lo compara con la copia de la semana anterior
guardada en la carpeta de copias. Imprime las frases nuevas y las que desaparecen; si no cambia nada, lo dice.
FundingPips bloquea a la nube (Cloudflare): sus páginas se leen desde el PC de Jorge y se pasan con --html.

    python -m metodo.vigilar_reglas /mnt/project-files/vigilancia-reglas/copias
    python -m metodo.vigilar_reglas COPIAS --html fundingpips_reglas=pagina_guardada.html
"""
from __future__ import annotations

import argparse
import difflib
import html
import re
import urllib.request
from pathlib import Path

PAGINAS = {
    "ftmo_noticias": "https://ftmo.com/en/faq/can-i-trade-news/",
    "ftmo_objetivos": "https://ftmo.com/en/trading-objectives/",
    "ftmo_condiciones": "https://ftmo.com/en/terms-and-conditions/",
}


def texto_visible(crudo: str) -> list[str]:
    """Frases del texto visible (sin scripts, estilos ni etiquetas) más los enlaces a documentos (PDF de las
    condiciones): si la firma publica unas condiciones nuevas, cambia el enlace."""
    docs = sorted(set(re.findall(r'href="(https://cdn\.ftmo\.com/docs[^"]+|[^"]+\.pdf)"', crudo)))
    crudo = re.sub(r"(?is)<(script|style|noscript|svg|template)\b.*?</\1>", " ", crudo)
    crudo = re.sub(r"""<(?:"[^"]*"|'[^']*'|[^>"'])*>""", "\n", crudo)   # etiquetas con '>' dentro de atributos
    lineas = (re.sub(r"\s+", " ", l).strip() for l in html.unescape(crudo).splitlines())
    return [l for l in lineas if len(l) > 3] + [f"DOCUMENTO: {d}" for d in docs]


def descargar(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (yes-lab)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="ignore")


def comparar(nombre: str, nuevo: list[str], copias: Path) -> list[str]:
    ruta = copias / f"{nombre}.txt"
    viejo = ruta.read_text(encoding="utf-8").splitlines() if ruta.exists() else None
    ruta.write_text("\n".join(nuevo), encoding="utf-8")
    if viejo is None:
        return [f"{nombre}: primera copia guardada ({len(nuevo)} líneas)"]
    cambios = [l for l in difflib.unified_diff(viejo, nuevo, lineterm="", n=0)
               if l[:1] in "+-" and not l.startswith(("+++", "---"))]
    if not cambios:
        return [f"{nombre}: sin cambios"]
    return [f"{nombre}: {len(cambios)} líneas cambiadas"] + [f"   {l[:300]}" for l in cambios[:40]]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("copias", type=Path, help="carpeta con la copia anterior de cada página")
    ap.add_argument("--html", action="append", default=[], help="nombre=archivo.html leído en otro equipo")
    a = ap.parse_args()
    a.copias.mkdir(parents=True, exist_ok=True)
    for nombre, url in PAGINAS.items():
        try:
            print("\n".join(comparar(nombre, texto_visible(descargar(url)), a.copias)))
        except Exception as e:                       # una página caída no debe tapar las demás
            print(f"{nombre}: FALLO al descargar {url}: {e}")
    for par in a.html:
        nombre, archivo = par.split("=", 1)
        print("\n".join(comparar(nombre, texto_visible(Path(archivo).read_text(encoding="utf-8", errors="ignore")), a.copias)))


if __name__ == "__main__":
    main()
