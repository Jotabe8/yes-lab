"""Grabadora del sentimiento de clientes de IG (incluye índices: US Tech 100, Alemania 40, FTSE, Japón 225, oro).

La API solo da la foto del momento, así que la guardamos cada hora.
Uso: IG_API_KEY=... IG_USERNAME=... IG_PASSWORD=... IG_TIPO=DEMO|LIVE python -m grabadora.ig <carpeta_salida>
Escribe una fila por mercado en <carpeta_salida>/ig_AAAA-MM.csv (hora UTC).
"""
import csv
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

# Términos de búsqueda en IG → nombre nuestro. El marketId de sentimiento se saca de la búsqueda (no se adivina).
MERCADOS = {"US Tech 100": "US100", "Germany 40": "GER40", "FTSE 100": "UK100", "Japan 225": "JP225",
            "Wall Street": "US30", "US 500": "US500", "Spot Gold": "XAUUSD", "EUR/USD": "EURUSD",
            "GBP/USD": "GBPUSD", "USD/JPY": "USDJPY"}
CAMPOS = ["hora_utc", "simbolo", "market_id", "pct_largos", "pct_cortos"]


class IG:
    def __init__(self, clave, usuario, contrasena, tipo="DEMO"):
        self.base = "https://demo-api.ig.com/gateway/deal" if tipo.upper() == "DEMO" else "https://api.ig.com/gateway/deal"
        self.cab = {"X-IG-API-KEY": clave, "Content-Type": "application/json; charset=UTF-8",
                    "Accept": "application/json; charset=UTF-8"}
        r = self._pedir("POST", "/session", {"identifier": usuario, "password": contrasena}, version="2")
        self.cab["CST"] = r.headers["CST"]
        self.cab["X-SECURITY-TOKEN"] = r.headers["X-SECURITY-TOKEN"]

    def _pedir(self, metodo, ruta, cuerpo=None, version="1"):
        datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
        req = urllib.request.Request(self.base + ruta, data=datos, method=metodo,
                                     headers={**self.cab, "Version": version})
        return urllib.request.urlopen(req, timeout=60)

    def json(self, ruta, version="1"):
        with self._pedir("GET", ruta, version=version) as r:
            return json.loads(r.read().decode("utf-8"))


def market_ids(ig):
    """Busca cada mercado y toma el marketId del primer resultado de tipo índice/divisa/materia prima."""
    ids = {}
    for termino, nombre in MERCADOS.items():
        res = ig.json("/markets?searchTerm=" + urllib.request.quote(termino)).get("markets", [])
        for m in res:
            if m.get("expiry") in ("-", "DFB") and termino.lower() in m.get("instrumentName", "").lower():
                ficha = ig.json("/markets/" + m["epic"], version="3")
                ids[nombre] = ficha["instrument"]["marketId"]
                break
    return ids


def filas(sentimientos, ids, hora):
    por_id = {s["marketId"]: s for s in sentimientos}
    salida = []
    for nombre, mid in ids.items():
        s = por_id.get(mid)
        if s:
            salida.append({"hora_utc": hora, "simbolo": nombre, "market_id": mid,
                           "pct_largos": s.get("longPositionPercentage"),
                           "pct_cortos": s.get("shortPositionPercentage")})
    if not salida:
        raise RuntimeError("IG devolvió 0 mercados con sentimiento")
    return salida


def guardar(filas_, carpeta, ahora):
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, f"ig_{ahora:%Y-%m}.csv")
    nuevo = not os.path.exists(ruta)
    with open(ruta, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        if nuevo:
            w.writeheader()
        w.writerows(filas_)
    return ruta


def main(carpeta):
    ahora = datetime.now(timezone.utc)
    ig = IG(os.environ["IG_API_KEY"], os.environ["IG_USERNAME"], os.environ["IG_PASSWORD"],
            os.environ.get("IG_TIPO", "DEMO"))
    ids = market_ids(ig)
    faltan = sorted(set(MERCADOS.values()) - set(ids))
    if faltan:
        print(f"Aviso: sin marketId para {faltan}")
    sent = ig.json("/clientsentiment?marketIds=" + ",".join(ids.values())).get("clientSentiments", [])
    ruta = guardar(filas(sent, ids, ahora.strftime("%Y-%m-%d %H:%M")), carpeta, ahora)
    print(f"Guardados {len(ids)} mercados en {ruta}: {ids}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "datos_grabadora")
