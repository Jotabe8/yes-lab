"""Descarga de datos gratuitos de Alpaca (acciones y ETF de EE. UU., SIP consolidado desde 2016).

Cuenta de papel gratuita (plan Basic): el histórico SIP completo está permitido salvo los últimos 15 minutos.
Claves en los secretos del repo ALPACA_KEY_ID y ALPACA_SECRET (nunca en el código ni en el chat).
Límite: 200 peticiones/min; se espera 0,31 s entre peticiones.

Modos (python -m metodo.fuentes.alpaca MODO ...):
  barras    velas 1Min/5Min/15Min/1Hour/1Day con volumen real, nº de operaciones y VWAP, un archivo por símbolo y año
  trades    operaciones sueltas (tick a tick) en una ventana diaria fija, p. ej. 09:30-09:40 ET
  quotes    mejor oferta/demanda (NBBO) en una ventana diaria fija
  subastas  precio y tamaño de las subastas de apertura y cierre (Nasdaq/NYSE) por día
  activos   lista de acciones que se pueden negociar HOY (ojo: sesgo de supervivencia, no incluye las deslistadas)

Formato del laboratorio (el mismo que los CSV de Dukascopy de dukascopy-node):
  datos_alpaca/<modo>/<SIM>/<sim>-<marco>-<año>.csv.gz, columna `timestamp` en milisegundos UTC y luego los campos.
  barras:   timestamp,open,high,low,close,volume,trades,vwap
  trades:   timestamp,price,size,exchange,conditions,tape
  quotes:   timestamp,bid,bid_size,bid_exchange,ask,ask_size,ask_exchange,conditions
  subastas: date,tipo(apertura|cierre),timestamp,price,size,exchange,condition
Precios sin ajustar por defecto (`--ajuste raw`), igual que un CFD; `split` o `all` si se quiere serie continua.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import pandas as pd

DATOS = "https://data.alpaca.markets"
TRADING = "https://paper-api.alpaca.markets"
NY = "America/New_York"
MARCOS = {"1Min": "m1", "5Min": "m5", "15Min": "m15", "1Hour": "h1", "1Day": "d1"}
INICIO_SIP = pd.Timestamp("2016-01-01")
PAUSA = 0.31


# ----------------------------------------------------------------------------- utilidades puras (con tests)

def ruta(base, modo, sim, marco, anio):
    """Ruta de salida en el formato del laboratorio."""
    return os.path.join(base, modo, sim.upper(), f"{sim.lower()}-{marco}-{anio}.csv.gz")


def tramos_anuales(desde, hasta):
    """Parte [desde, hasta) en tramos por año natural: [(año, inicio, fin), ...]."""
    d, h = pd.Timestamp(desde), pd.Timestamp(hasta)
    if d < INICIO_SIP:
        print(f"aviso: Alpaca SIP empieza el {INICIO_SIP.date()}; se recorta {d.date()} → {INICIO_SIP.date()}")
        d = INICIO_SIP
    out = []
    for y in range(d.year, h.year + 1):
        a, b = max(d, pd.Timestamp(y, 1, 1)), min(h, pd.Timestamp(y + 1, 1, 1))
        if a < b:
            out.append((y, a, b))
    return out


def iso(ts):
    ts = pd.Timestamp(ts)
    ts = ts.tz_localize(NY) if ts.tzinfo is None else ts
    return ts.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")


def a_ms(serie):
    """Fechas RFC3339 de Alpaca → milisegundos UTC (int64)."""
    t = pd.to_datetime(serie, utc=True, format="ISO8601").dt.as_unit("ns")  # pandas puede elegir segundos
    return (t.astype("int64") // 1_000_000).astype("int64")


def filtrar_sesion(df, sesion):
    """'regular' = 09:30-15:59 ET (la vela de las 16:00 no cuenta); 'extendida' = todo."""
    if sesion == "extendida" or df.empty:
        return df
    t = pd.to_datetime(df.timestamp, unit="ms", utc=True).dt.tz_convert(NY)
    m = t.dt.hour * 60 + t.dt.minute
    return df[(m >= 570) & (m < 960)].reset_index(drop=True)


def barras_a_df(barras):
    if not barras:
        return pd.DataFrame(columns=["timestamp", "open", "high", "low", "close", "volume", "trades", "vwap"])
    x = pd.DataFrame(barras)
    return pd.DataFrame({"timestamp": a_ms(x.t), "open": x.o, "high": x.h, "low": x.l, "close": x.c,
                         "volume": x.v, "trades": x.get("n"), "vwap": x.get("vw")})


def trades_a_df(tr):
    if not tr:
        return pd.DataFrame(columns=["timestamp", "price", "size", "exchange", "conditions", "tape"])
    x = pd.DataFrame(tr)
    return pd.DataFrame({"timestamp": a_ms(x.t), "price": x.p, "size": x.s, "exchange": x.get("x"),
                         "conditions": x.get("c", pd.Series([None] * len(x))).apply(lambda c: "".join(c or [])),
                         "tape": x.get("z")})


def quotes_a_df(q):
    if not q:
        return pd.DataFrame(columns=["timestamp", "bid", "bid_size", "bid_exchange", "ask", "ask_size",
                                     "ask_exchange", "conditions"])
    x = pd.DataFrame(q)
    return pd.DataFrame({"timestamp": a_ms(x.t), "bid": x.bp, "bid_size": x.bs, "bid_exchange": x.get("bx"),
                         "ask": x.ap, "ask_size": x.get("as"), "ask_exchange": x.get("ax"),
                         "conditions": x.get("c", pd.Series([None] * len(x))).apply(lambda c: "".join(c or []))})


def subastas_a_df(dias):
    filas = []
    for d in dias or []:
        for clave, tipo in (("o", "apertura"), ("c", "cierre")):
            for s in d.get(clave) or []:
                filas.append(dict(date=d.get("d"), tipo=tipo, timestamp=s.get("t"), price=s.get("p"),
                                  size=s.get("s"), exchange=s.get("x"), condition=s.get("c")))
    x = pd.DataFrame(filas, columns=["date", "tipo", "timestamp", "price", "size", "exchange", "condition"])
    if len(x):
        x["timestamp"] = a_ms(x.timestamp)
    return x


# ----------------------------------------------------------------------------- red

def _cabeceras():
    k, s = os.environ.get("ALPACA_KEY_ID"), os.environ.get("ALPACA_SECRET")
    if not k or not s:
        sys.exit("Faltan ALPACA_KEY_ID y ALPACA_SECRET en el entorno (secretos del repo).")
    return {"APCA-API-KEY-ID": k, "APCA-API-SECRET-KEY": s, "Accept": "application/json"}


def get(url, params):
    """GET con reintentos; 429 espera más. Un 401/403/422 corta: no tiene sentido reintentar."""
    u = url + "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
    for k in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=_cabeceras()), timeout=90) as r:
                time.sleep(PAUSA)
                return json.load(r)
        except urllib.error.HTTPError as e:
            cuerpo = e.read()[:300]
            if e.code in (400, 401, 403, 404, 422):
                raise SystemExit(f"Alpaca {e.code} en {url}: {cuerpo!r}")
            print(f"reintento {k} HTTP {e.code}", flush=True); time.sleep(15 if e.code == 429 else 5 * (k + 1))
        except Exception as e:  # red
            print(f"reintento {k} {e}", flush=True); time.sleep(5 * (k + 1))
    raise RuntimeError(f"sin respuesta tras 8 intentos: {url}")


def paginar(ruta_api, clave, sim, params):
    """Recorre next_page_token y devuelve la lista de elementos de `sim`."""
    p = dict(params, symbols=sim, limit=10000)
    todo = []
    while True:
        j = get(DATOS + ruta_api, p)
        todo += (j.get(clave) or {}).get(sim, []) or []
        if not j.get("next_page_token"):
            return todo
        p["page_token"] = j["next_page_token"]


# ----------------------------------------------------------------------------- modos

def _guardar(df, destino):
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    df.to_csv(destino, index=False, compression="gzip", float_format="%.6g")
    print(f"  {destino}: {len(df)} filas", flush=True)


def _resumen(sim, total, primero, ultimo):
    f = lambda ms: pd.to_datetime(ms, unit="ms", utc=True).tz_convert(NY).strftime("%Y-%m-%d %H:%M") if ms else "-"
    print(f"{sim}: {total} filas en total, de {f(primero)} a {f(ultimo)} (hora de Nueva York)", flush=True)


def modo_barras(a):
    marco = MARCOS[a.marco]
    for sim in a.simbolos:
        total, primero, ultimo = 0, None, None
        for y, ini, fin in tramos_anuales(a.desde, a.hasta):
            b = paginar("/v2/stocks/bars", "bars", sim, dict(timeframe=a.marco, start=iso(ini), end=iso(fin),
                                                            adjustment=a.ajuste, feed=a.feed))
            df = barras_a_df(b)
            if a.marco != "1Day":
                df = filtrar_sesion(df, a.sesion)
            if df.empty:
                continue
            _guardar(df, ruta(a.salida, "barras", sim, marco, y))
            total += len(df); primero = primero or int(df.timestamp.iloc[0]); ultimo = int(df.timestamp.iloc[-1])
        _resumen(sim, total, primero, ultimo)


def _ventanas(a):
    """Días laborables con la ventana [ini, fin) en hora de Nueva York."""
    hi, mi = map(int, a.ventana.split("-")[0].split(":")); hf, mf = map(int, a.ventana.split("-")[1].split(":"))
    for d in pd.bdate_range(max(pd.Timestamp(a.desde), INICIO_SIP), pd.Timestamp(a.hasta) - pd.Timedelta(days=1)):
        yield d, pd.Timestamp(d.year, d.month, d.day, hi, mi), pd.Timestamp(d.year, d.month, d.day, hf, mf)


def modo_ticks(a, ruta_api, clave, conv, nombre):
    for sim in a.simbolos:
        por_anio, total, primero, ultimo = {}, 0, None, None
        for d, ini, fin in _ventanas(a):
            df = conv(paginar(ruta_api, clave, sim, dict(start=iso(ini), end=iso(fin), feed=a.feed)))
            if not df.empty:
                por_anio.setdefault(d.year, []).append(df)
        for y, partes in sorted(por_anio.items()):
            df = pd.concat(partes, ignore_index=True)
            _guardar(df, ruta(a.salida, nombre, sim, "ticks", y))
            total += len(df); primero = primero or int(df.timestamp.iloc[0]); ultimo = int(df.timestamp.iloc[-1])
        _resumen(sim, total, primero, ultimo)


def modo_subastas(a):
    for sim in a.simbolos:
        total, primero, ultimo = 0, None, None
        for y, ini, fin in tramos_anuales(a.desde, a.hasta):
            p = dict(symbols=sim, start=ini.strftime("%Y-%m-%d"), end=(fin - pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
                     feed=a.feed, limit=10000)
            dias = []
            while True:
                j = get(DATOS + "/v2/stocks/auctions", p)
                dias += (j.get("auctions") or {}).get(sim, []) or []
                if not j.get("next_page_token"):
                    break
                p["page_token"] = j["next_page_token"]
            df = subastas_a_df(dias)
            if df.empty:
                continue
            _guardar(df, ruta(a.salida, "subastas", sim, "d1", y))
            total += len(df); primero = primero or int(df.timestamp.iloc[0]); ultimo = int(df.timestamp.iloc[-1])
        _resumen(sim, total, primero, ultimo)


def modo_activos(a):
    j = get(TRADING + "/v2/assets", dict(status="active", asset_class="us_equity"))
    x = pd.DataFrame(j)[["symbol", "name", "exchange", "tradable", "shortable", "easy_to_borrow", "fractionable"]]
    destino = os.path.join(a.salida, "activos", f"activos-{pd.Timestamp.utcnow():%Y-%m-%d}.csv.gz")
    _guardar(x.sort_values("symbol"), destino)
    print("aviso: solo acciones activas hoy; un universo histórico con esta lista tiene sesgo de supervivencia")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modo", choices=["barras", "trades", "quotes", "subastas", "activos"])
    ap.add_argument("--simbolos", default="SPY,QQQ", help="separados por comas")
    ap.add_argument("--desde", default="2016-01-01")
    ap.add_argument("--hasta", default=pd.Timestamp.today().strftime("%Y-%m-%d"), help="excluido")
    ap.add_argument("--marco", default="1Min", choices=list(MARCOS))
    ap.add_argument("--sesion", default="regular", choices=["regular", "extendida"])
    ap.add_argument("--ventana", default="09:30-09:40", help="trades/quotes: HH:MM-HH:MM hora de Nueva York")
    ap.add_argument("--ajuste", default="raw", choices=["raw", "split", "dividend", "all"])
    ap.add_argument("--feed", default="sip", choices=["sip", "iex"])
    ap.add_argument("--salida", default="datos_alpaca")
    a = ap.parse_args(argv)
    a.simbolos = [s.strip().upper() for s in a.simbolos.split(",") if s.strip()]
    {"barras": modo_barras, "subastas": modo_subastas, "activos": modo_activos,
     "trades": lambda a: modo_ticks(a, "/v2/stocks/trades", "trades", trades_a_df, "trades"),
     "quotes": lambda a: modo_ticks(a, "/v2/stocks/quotes", "quotes", quotes_a_df, "quotes")}[a.modo](a)


if __name__ == "__main__":
    main()
