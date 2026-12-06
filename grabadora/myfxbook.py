"""Grabadora del posicionamiento minorista de Myfxbook (community outlook).

La API gratuita solo da la foto del momento (sin historial), así que la guardamos cada hora.
Uso: MYFXBOOK_EMAIL=... MYFXBOOK_PASSWORD=... python -m grabadora.myfxbook <carpeta_salida>
Escribe una fila por símbolo en <carpeta_salida>/myfxbook_AAAA-MM.csv (hora UTC).
Peticiones por ejecución: login + outlook + logout = 3 (límite gratis 100/día → cada hora va sobrado).
"""
import csv
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone

API = "https://www.myfxbook.com/api/"
CAMPOS = ["hora_utc", "simbolo", "pct_largos", "pct_cortos", "vol_largos", "vol_cortos",
          "pos_largas", "pos_cortas", "precio_medio_largos", "precio_medio_cortos"]


def _llamar(metodo, **params):
    url = API + metodo + ".json?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=60) as r:
        datos = json.loads(r.read().decode("utf-8"))
    if datos.get("error"):
        raise RuntimeError(f"Myfxbook {metodo}: {datos.get('message')}")
    return datos


def filas(outlook, hora):
    """Convierte la respuesta de get-community-outlook en filas para el CSV."""
    salida = []
    for s in outlook.get("symbols", []):
        salida.append({
            "hora_utc": hora,
            "simbolo": s.get("name"),
            "pct_largos": s.get("longPercentage"),
            "pct_cortos": s.get("shortPercentage"),
            "vol_largos": s.get("longVolume"),
            "vol_cortos": s.get("shortVolume"),
            "pos_largas": s.get("longPositions"),
            "pos_cortas": s.get("shortPositions"),
            "precio_medio_largos": s.get("avgLongPrice"),
            "precio_medio_cortos": s.get("avgShortPrice"),
        })
    if not salida:
        raise RuntimeError("Myfxbook devolvió 0 símbolos")
    return salida


def guardar(filas_, carpeta, ahora):
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, f"myfxbook_{ahora:%Y-%m}.csv")
    nuevo = not os.path.exists(ruta)
    with open(ruta, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        if nuevo:
            w.writeheader()
        w.writerows(filas_)
    return ruta


def main(carpeta):
    ahora = datetime.now(timezone.utc)
    sesion = _llamar("login", email=os.environ["MYFXBOOK_EMAIL"],
                     password=os.environ["MYFXBOOK_PASSWORD"])["session"]
    try:
        outlook = _llamar("get-community-outlook", session=sesion)
    finally:
        try:
            _llamar("logout", session=sesion)
        except Exception as e:  # el logout fallido no invalida la foto ya bajada
            print(f"Aviso: logout falló: {e}")
    ruta = guardar(filas(outlook, ahora.strftime("%Y-%m-%d %H:%M")), carpeta, ahora)
    print(f"Guardados {len(outlook['symbols'])} símbolos en {ruta}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos_grabadora")
