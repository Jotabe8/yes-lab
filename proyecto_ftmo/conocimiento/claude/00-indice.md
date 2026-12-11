# Prop Firm Challenges — Índice del conocimiento

Actualizado: 25/10/2026 · Objetivo: vivir de retiros (payouts) de prop firm challenges.

## Documentos del proyecto
| Doc | Qué contiene | Cuándo leerlo |
|---|---|---|
| `claude/estado-proyecto.md` | **Estado vivo**: decisiones vigentes, estrategia activa (ORB_US100), backtests, estudio multicuenta, siguientes pasos | Siempre primero |
| `claude/01-historial-decisiones.md` | Cronología abril → septiembre 2026: rutas probadas y por qué se descartaron + lecciones | Para no repetir caminos cerrados |
| `claude/02-ea-orb-us100.md` | Ficha técnica del EA (lógica, parámetros v0.16) + aprendizajes del tester MT5 | Al tocar código o hacer tests |
| `claude/03-firmas-y-reglas.md` | Firmas compatibles con EA, precios, reglas de noticias, descartadas | Al elegir o comprar challenge |
| `claude/04-marco-sector-y-fiscalidad.md` | Estadísticas del sector, economía del ORB multicuenta, fiscalidad en España, riesgos | Planificación financiera y fiscal |
| `claude/05-referencia-tradesfera.md` | Modelo de Vicente Pons (Tradesfera) | Al comparar enfoques |
| `claude/07-investigacion-previa-en-pc.md` | Resultados de NNFX, 5 sistemas OOS, PropFirmSniper y herramientas reutilizables | Al buscar datos o código antiguo |
| `claude/08-ftmo-terminos-y-condiciones.md` | T&C de FTMO (ago 2026), tipos de cuenta, Consistency | Al elegir tipo de cuenta o dudar de una regla |
| `investigacion-2026-10-25/00_RESUMEN_PROYECTO.md` | **Resumen maestro a 25/10/2026** (otra conversación): sistemas validados/descartados, v018, reglas FTMO, simulaciones 2-Step, pendientes | Junto con estado-proyecto |
| `investigacion-2026-10-25/informes/` | Informes `RESULTADOS_*.md` (walk-forward, filtros, cartera, punto de equilibrio, 2-Step 100K, búsqueda masiva, trend, FX, noticias, nuevos sistemas, `LEEME_ARCHIVO.md`) | Para ver el dato detrás de una decisión |
| `investigacion-2026-10-25/scripts/` | Simuladores y validaciones Python por carpeta de origen (walkforward, cartera, nuevo_sistema, busqueda, trend, fx_trend, noticias, data = descargadores Dukascopy) | Para repetir o ampliar un análisis |
| `ea/` (raíz de archivos del proyecto) | `ORB_US100_AGR_v017_BUILD_I.mq5` (challenge actual), `ORB_US100_AGR_v018.mq5` (próxima cuenta), `ORB_GER40_v100.mq5` (demo) | Al tocar código |

## Archivos en el PC
**Proyecto actual** — `Documents\Claude\Projects\Prop Firm Challenges`:
- `MQL5\Experts` del MT5 de FTMO: `ORB_US100_AGR_v017_BUILD_I_1` (challenge actual, magic 261017), **`ORB_US100_AGR_v018`** (próxima cuenta, magic 261018), `ORB_GER40_v100` (demo, magic 261040); descartados en `MQL5\Experts\_Archivo` (ver `LEEME_ARCHIVO.md`)
- `data\`: US100 M1 FTMO 2021-01→2026-09, US100 M1 Dukascopy 2018-22, M1 Dukascopy 2018→2026-10 de oro, 4 FX y 11 índices; `D1\` 32 mercados 2010-2025. GER40 ticks FTMO en `Documents\GER40.cash_*.csv` (2,8 GB). Serie R del ORB: `walkforward\orb_R_2018_2026.csv`, `orb_news_2018_2026.csv`, `orb_feat.pkl`
- `Claude outputs/ORB_US100_v016.mq5` → v0.16 (demo, histórica)
- `ORB_US100.mq5` (v0.14/0.15), `VWAPMeanReversion_US100.mq5` (descartado), `VWAPMeanReversionNQ.cs` (NinjaTrader, obsoleto)
- `Tracker - Plan 12 meses.xlsx` → Dashboard (inicio 28/09/2026, objetivo 2.500 €/mes, bankroll 1.500 €), Presupuesto, Plan_12m (ruta EA), Backtests, Tracker_trades/payouts/challenges, Simulador_ingresos, Fiscalidad
- `Informe - Vivir de Prop Firm Challenges.docx` (mayo) → marco del sector, válido
- `Plan operativo - 12 meses.docx` (mayo) → **obsoleto** (ruta manual Apex/NQ)

**Investigación anterior** (detalle en doc 07):
- `Documents\Claude\Projects\NNFX algo FTMO challenge` — EAs NNFX, Turtle, Donchian; pipeline de datos MT5/Dukascopy; paridad MT5↔Python
- `C:\Users\Jorge JB\nnfx_backtest` — 5 sistemas OOS + **`ftmo_calc.py`** (calculadora de probabilidad FTMO reutilizable)
- `C:\Users\Jorge JB\PropFirmEA` — PropFirmNNFX, Squeeze, NNFX_Pure, NNFX_Darwinex
- `Documents\Claude\Projects\PropFirm Challenge EA` — PropFirmSniper v1.20–v1.51 + framework Python de Monte Carlo del ciclo de vida

**Artifact en claude.ai**: Estudio "vivir de retiros de múltiples prop firm challenges" — https://claude.ai/artifact/NSGVD4ZdbistyUEU6eUZRq

