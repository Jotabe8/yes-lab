# Fuentes de datos gratuitas del laboratorio (29-11-2026)

Regla: el contenedor de Claude no llega a estos dominios; **toda descarga corre en GitHub Actions** con un
workflow `descargar-*.yml` y los datos quedan en el repo (o como artefacto si son muy grandes).

## 1. Alpaca: acciones y ETF de EE. UU. (incorporada)

| Qué | Detalle |
| --- | --- |
| Cuenta | Papel (paper trading), gratuita, plan *Basic*. Sirve desde la UE. |
| Cobertura | SIP consolidado (todas las bolsas de EE. UU.) **desde 2016-01-01**; histórico completo salvo los últimos 15 min. Todas las acciones listadas, incluidas small caps, y ETF (SPY, QQQ, IWM, sectoriales, apalancados). |
| Datos | Velas 1Min-1Day con **volumen real, nº de operaciones y VWAP**; operaciones sueltas (trades) con bolsa y condiciones; NBBO (quotes); **subastas de apertura y cierre**; lista de activos negociables. |
| Límite | 200 peticiones/min (el script espera 0,31 s). Un año de velas 1Min de un símbolo ≈ 10 peticiones. |
| No tiene | Futuros, índices al contado, forex. Acciones **deslistadas** en la lista de activos (sesgo de supervivencia). |

### Claves

Ya están: los secretos `ALPACA_KEY_ID` y `ALPACA_SECRET` del repo se usaron en v10-bis (delta de QQQ, 15-11-2026)
y el workflow los comprueba al empezar. Si algún día fallan (claves regeneradas o caducadas):

1. Entrar en alpaca.markets → *Sign up* (correo y contraseña; no hace falta depositar ni verificar identidad para papel).
2. En el panel, cambiar a **Paper Trading** → *API Keys* → *Generate New Keys*. Se ven una sola vez.
3. En GitHub: repo `yes-lab` → *Settings* → *Secrets and variables* → *Actions* → *New repository secret*:
   `ALPACA_KEY_ID` = Key ID, `ALPACA_SECRET` = Secret Key. **No pegarlas en el chat ni en archivos.**

### Uso

GitHub → *Actions* → **Descargar datos Alpaca** → *Run workflow* (rama `main` una vez fusionado) y rellenar:

| Campo | Ejemplo | Nota |
| --- | --- | --- |
| modo | `barras` | `barras`, `trades`, `quotes`, `subastas`, `activos` |
| simbolos | `SPY,QQQ,IWM` | separados por comas |
| desde / hasta | `2016-01-01` / vacío | `hasta` excluido; vacío = hoy |
| marco | `1Min` | solo barras |
| sesion | `regular` | 09:30-15:59 ET; `extendida` añade pre y post |
| ventana | `09:30-09:40` | solo trades/quotes: tramo diario en hora de Nueva York |
| ajuste | `raw` | sin ajustar, como un CFD; `split`/`all` para series continuas |
| guardar | `repo` | commit en `datos_alpaca/` de la rama; `artefacto` para lo grande (30 días) |

En local o en otro workflow: `python -m metodo.fuentes.alpaca barras --simbolos SPY --desde 2020-01-01 --hasta 2021-01-01`.

### Formato (el mismo que los CSV de Dukascopy)

`datos_alpaca/<modo>/<SIM>/<sim>-<marco>-<año>.csv.gz`, `timestamp` en **milisegundos UTC**:

- barras: `timestamp,open,high,low,close,volume,trades,vwap`
- trades: `timestamp,price,size,exchange,conditions,tape`
- quotes: `timestamp,bid,bid_size,bid_exchange,ask,ask_size,ask_exchange,conditions`
- subastas: `date,tipo,timestamp,price,size,exchange,condition` (`tipo` = apertura | cierre). Cada subasta trae
  varias filas (una por bolsa/condición); el precio oficial es el de la bolsa de cotización (`Q` Nasdaq, `P` NYSE Arca,
  `N` NYSE) con condición `O`/`Q` en la apertura y `M`/`6` en el cierre. Comprobado el 29-11: QQQ 2-1-2024 apertura
  405,78 × 208.110 en `Q`.
- activos: `datos_alpaca/activos/activos-<fecha>.csv.gz`

Lectura: `pd.read_csv(f, compression="gzip")`, `pd.to_datetime(df.timestamp, unit="ms", utc=True).dt.tz_convert("America/New_York")`.

Tamaños orientativos (sesión regular): un símbolo 1Min ≈ 2-3 MB/año comprimido. Trades de QQQ en 10 min/día ≈
10.000 por día: para años enteros usar `artefacto`. Archivos > 95 MB no se suben al repo (aviso en el log).

### Cautelas al investigar con Alpaca

- **No es el precio del CFD.** Sirve para medir mecanismos (volumen, subasta, flujo, amplitud del mercado) y
  como filtro; la regla operable se prueba después en el CFD de la firma con costes reales (P2 del embudo).
- **Small caps:** ninguna prop con bots las ofrece (memoria `small-caps`); la lista de activos es de hoy, sin
  deslistadas. Un universo histórico honesto necesita otra fuente de listados (p. ej. `metodo/v4/descargar_listados.py`).
- Condiciones de las operaciones: para regla del tick quitar subasta (`Q`, `O`, `M`, `6`, `9`) y lotes impares (`I`), como en v10.
- 2016-26 son 10 años: para P1 (ajuste 2011-22) el tramo 2016-22 tiene la mitad de potencia; decirlo en el preregistro.

## 2. Otras fuentes gratuitas útiles (sin añadir)

| Fuente | Qué da | Acceso | Para qué |
| --- | --- | --- | --- |
| Subastas en Alpaca (`modo subastas`) | Precio y tamaño de apertura/cierre por acción y día, 2016- | Ya incluido | Desequilibrio y tamaño del cierre de QQQ/SPY: sustituye en parte al NOII de Databento que Jorge rechazó |
| Nasdaq Data Link / NOII | Desequilibrio de cierre Nasdaq en tiempo real | De pago para el histórico | Fuera (solo instantánea) |
| Cboe (cboe.com/us/equities/market_statistics) | Volumen por bolsa y resumen diario de subastas Cboe; VIX, VIX9D, VVIX, SKEW, ratio put/call diario | CSV público | Régimen de volatilidad y put/call como filtro del ORB |
| CFTC COT | Posiciones semanales por tipo de operador | Ya incluido (workflow propio) | Carry/COT ya descartado; vale como variable de contexto |
| FRED | Tipos, curva, liquidez de la Fed, NFCI | Ya incluido | Régimen macro |
| FINRA short volume diario (cdn.finra.org) | Volumen en corto diario por acción, 2009- | Archivos públicos | Presión vendedora en QQQ/SPY y grandes de Nasdaq |
| SEC EDGAR (13F, 8-K, calendario de resultados) | Fechas de resultados y filings | API pública | Excluir días de resultados en estudios de acciones |
| Binance (data.binance.vision) | Velas y trades cripto desde 2017 | Público | Ya usado en v3/v4/v19 |
| Dukascopy | M1 bid/ask de índices, forex, oro | Ya usado (PC y workflows) | Base de todo lo intradía CFD |

Recomendación: Cboe (VIX/put-call diarios) y FINRA short volume son las dos que añaden información nueva con
coste cero; se incorporarían igual que Alpaca, con un `descargar-*.yml`, si una hipótesis concreta las pide.
