# yes-lab: EAs con ventaja para prop firms (MT5)

Repo de Jorge para buscar, validar y vigilar EAs de MetaTrader 5 para cuentas de prop firm (FTMO) y Darwinex Zero.
Desde el 29-11-2026 la búsqueda de sistemas está cerrada (salvo la vigía semanal) y el repo sirve sobre todo a la
**operativa en real**. Las pautas de trabajo están en `CLAUDE.md` y el método completo en `metodo/METODO.md`.

## Lo que opera en real (06-12-2026)

| Sistema | Dónde | Archivos |
| --- | --- | --- |
| ORB US100 v019 | FTMO 1-Step 10K (cuenta real) | `ea/vivo/` |
| ORB US100 v024 + ORB en juego V2 v005 (GER40, UK100, JP225, oro, 0,5 %) | FTMO 2-Step Standard 10K A (B desde el 14-12, C hasta el 21-12) | `ea/vivo/` |
| Reversión de varios días en índices US (ReversionDZ v001) | Demo Darwinex, revisión el 16-01-2027 | `darwinex/reversion_dz/` |

## Vigilancia diaria

| Qué | Dónde |
| --- | --- |
| Inventario: el `.mq5` y la fase de cada terminal coinciden con `ea/vivo/` | `ea/vivo/pc/estado_mt5.ps1` (PC, 8:15 y 22:50) y `metodo/inventario.py` |
| Reglas: una posición por símbolo, riesgo del .set, hora, una decisión diaria del EA | `metodo/revisar_reglas.py` (informe de la mañana) |
| Parada del ORB US100: SPRT de Wald, una operación por día aunque se repita en varias cuentas | `estado_mt5.ps1` y `metodo/vigilancia.py` |
| Parada de V2: −10 R por cuenta y revisión a las 232 operaciones contadas una vez | `estado_mt5.ps1` |

Cómo actualizar el inventario al arrancar una cuenta, pasar de fase o cambiar de versión: `ea/vivo/LEEME.md`.

## Mapa del repo

| Ruta | Qué hay |
| --- | --- |
| `metodo/` | Método (embudo P0-P6, `METODO.md`), herramientas comunes y cada ronda de búsqueda (`v3/` a `v25/`) |
| `DIARIO.md` | Diario de lo probado y decidido |
| `ea/` | EAs en real (`vivo/`) y versiones anteriores |
| `darwinex/` | Estudios y EA para Darwinex Zero |
| `orb_acciones/`, `estructura/`, `ml/`, `tendencia_nnfx/` | Estudios ya cerrados |
| `grabadora/`, `vigia/` | Grabación de datos propios (Myfxbook) y vigía semanal de ideas |
| `datos_*` | Datos descargados por los workflows `datos-*` |
| `.github/workflows/` | Pruebas, grabadora y descargas de datos que se siguen usando |
| `.github/archivo_workflows/` | Workflows de rondas de búsqueda ya cerradas (GitHub no los ejecuta; se pueden devolver a `workflows/`) |
| `lab/`, `docs/` | Laboratorio simulado del principio (ver abajo) |

```bash
python -m unittest -v                                   # pruebas
python -m metodo.inventario                             # inventario de ea/vivo
python -m metodo.revisar_reglas <carpeta estado_mt5>    # revisión de reglas con lo que copia el PC
```

## Laboratorio simulado del principio (octubre de 2026)

> Este README describe el laboratorio simulado inicial. Para trabajar en el repo, empieza por `CLAUDE.md`; lo que opera en real está en `ea/vivo/cuentas.csv`.

Laboratorio **simulado** para investigar estrategias en acciones/ETFs, cripto y forex. No opera con dinero real y nada de lo que produce es una recomendación de inversión.

### Qué hay

| Ruta | Qué hace |
| --- | --- |
| `lab/fetch.py` | Descarga cierres diarios (Yahoo Finance y Binance) a `docs/data/*.json` |
| `lab/backtest.py` | Backtester de cruce de medias y momentum con costes, métricas y walk-forward |
| `lab/nnfx.py` | Portfolio NNFX de 5 pares (largo y corto, SL/TP por ATR) con costes y walk-forward |
| `lab/estrategias.py` | Estrategias del informe semanal de investigación (cambio de mes, …) |
| `DIARIO.md` | Diario con los resultados de cada estrategia probada |
| `informes/nnfx-portfolio.md` | Resultados del portfolio NNFX frente a comprar y mantener |
| `docs/index.html` | Dashboard: backtester en el navegador, calculadora de posición y diario simulado |
| `.github/workflows/actualizar-datos.yml` | Actualiza los datos de lunes a viernes a las 22:15 UTC |
| `tests/` | Tests con `unittest`, sin dependencias externas |
| `referencias/ecc/` | Skills de metodología copiadas del repo ECC (affaan-m) y catálogo de qué sirve para el trading y para otros proyectos |

Instrumentos: SPY, IBEX 35, Banco Santander, BTC, ETH, EUR/USD, GBP/USD, USD/JPY, NZD/USD, USD/CHF, EUR/AUD y GBP/JPY. Los pares forex guardan también apertura, máximo y mínimo.

### Uso

```bash
python -m unittest -v                          # tests
python -m lab.fetch --years 10                 # descarga datos
python -m lab.backtest spy --strategy sma --fast 50 --slow 200
python -m lab.backtest btc --strategy mom --look 126 --walk-forward
python -m lab.nnfx --walk-forward             # portfolio NNFX de 5 pares
python -m lab.estrategias cambio-de-mes spy --cost 0.05 --walk-forward
```

El backtest imprime siempre el resultado con costes normales y con costes al doble, frente a comprar y mantener.

### Dashboard con GitHub Pages

En *Settings → Pages*, elige la rama `main` y la carpeta `/docs`. El dashboard carga los datos de `docs/data/` y, si no los encuentra, usa series sintéticas marcadas como tales.

### Reglas del backtester

- La señal del cierre del día t se opera desde el día t+1, sin mirar al futuro.
- Cada cambio de posición paga comisión más deslizamiento.
- Walk-forward: elige parámetros en 3 años y los mide en el año siguiente, avanzando año a año.
- Solo posiciones largas y sin apalancamiento (salvo `lab/nnfx.py`, que opera en ambos sentidos con riesgo fijo por operación).

### Límites de los datos

Yahoo Finance no tiene API oficial: sus términos restringen el uso a fines personales y puede fallar o cambiar sin aviso. Binance publica sus datos de mercado sin clave. Los detalles están en el informe de fuentes de datos del proyecto.
