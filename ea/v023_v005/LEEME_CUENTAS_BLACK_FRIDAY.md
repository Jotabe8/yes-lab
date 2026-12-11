# EAs para las cuentas nuevas del Black Friday (actualizado el 25/11/2026)

**Cambio del 25/11 (decisión de Jorge; manda sobre lo anterior):** las 3 cuentas son FTMO 2-Step 10K **Standard (no Swing)** a **62 €** por la
oferta (3 × 62 = **186 €**). Llevan **ORB US100 v023** y **V2 v005** con los .set `..._2Step_Standard_10K_<fase>` (los de **fondeada llevan `InpStandardNews=true`**;
fase1 y fase2, `false`). En la fondeada Standard, FTMO prohíbe ejecutar órdenes ±2 min alrededor de Fed, actas del FOMC, NFP, IPC y avance del PIB en US100 y oro;
los EAs lo respetan. Al pasar a fondeada hay que cargar el .set de fondeada en los 5 gráficos **antes de operar**.
Validación: `black_friday_ea/v023_v005/RESULTADOS.md` y `filtro_noticias_standard/INFORME.md`.
Standard tampoco deja posiciones de viernes a lunes en la fondeada: los dos EAs cierran cada día. Margen: comprobar en Especificación (los cálculos del 1:15 eran de Swing).
**Instalación en A/B/C: hecha el 29/11** (`instalar_ABC.ps1`: 0 errores en las 6 compilaciones; v022/v004 siguen ahí).

Cada cuenta FTMO 2-Step Standard 10K lleva **dos EAs en 5 gráficos**. Las 3 cuentas (A, B y C) arrancan a la vez con lo mismo. Hasta v022/v004 está todo copiado en `MT5_FTMO_10K_A`,
`MT5_FTMO_10K_B` y `MT5_FTMO_10K_C` (`MQL5\Experts\ORB` y `MQL5\Presets`). La versión anterior de este LEEME (v018) está en `_Archivo`.

## EAs
- **25/11 (los que van):** `v023_v005/ORB_US100_AGR_v023` y `v023_v005/ORB_EnJuego_v005`. El CSV del US100 no cambia de nombre (`ORB_AGR_v018_live_<cuenta>.csv`); el de la V2 es `ORB_EnJuego_v005_<símbolo>_<cuenta>_ops.csv`. v023 corrige la fecha FOMC de 2027 (17-11 en vez de 08-12). Calendario de noticias hasta fin de 2027.
- **19/11:** en los gráficos van `ORB_US100_AGR_v022` (= v021 + filtro de volatilidad que falla cerrado + avisos) y `v2/ORB_EnJuego_v004` (= v003 + precarga M1, reintentos de datos y de orden, registro del recorte por margen). Mismos inputs y mismos .set. Validación: `v022_v004/RESULTADOS_TESTER.md`. CSV en real de la V2: `ORB_EnJuego_v004_<símbolo>_<cuenta>_ops.csv`.
- `ORB_US100_AGR_v021` = v020 + **tope de lotes por margen libre** (`InpMarginUsePct = 95`). FTMO Swing da 1:15 en
  índices: al 2 % el nocional pasa de 15× la cuenta el 11 % de los días y la v020 perdería esas operaciones.
  CSV en real: `ORB_AGR_v018_live_<cuenta>.csv`. Magic 261018.
- `v2/ORB_EnJuego_v003` = V2 v1.02 (oro sin NFP) + el mismo tope por margen + CSV con nº de cuenta
  (`ORB_EnJuego_v003_<símbolo>_<cuenta>_ops.csv`).

## Gráficos y .set (Entradas → Cargar)
| Gráfico | EA | .set | Riesgo |
|---|---|---|---|
| US100.cash | ORB_US100_AGR_v023 | `ORB_v023_FTMO_2Step_Standard_10K_fase1 / fase2 / fondeada` | 2 % / 2 % / 1,5 % |
| GER40.cash | ORB_EnJuego_v005 | `V2v005_GER40_FTMO_2Step_Standard_10K_<fase>` (magic 261311) | 0,5 % |
| UK100.cash | ORB_EnJuego_v005 | `V2v005_UK100_FTMO_2Step_Standard_10K_<fase>` (261312) | 0,5 % |
| JP225.cash | ORB_EnJuego_v005 | `V2v005_JP225_FTMO_2Step_Standard_10K_<fase>` (261313) | 0,5 % |
| XAUUSD | ORB_EnJuego_v005 | `V2v005_XAUUSD_FTMO_2Step_Standard_10K_<fase>` (261314, sin NFP) | 0,5 % |

- La V2 para si la cuenta cae un 3 % en el día (freno conjunto) y al llegar al objetivo de la fase.
- Al pasar de fase o a fondeada: cargar el .set de la fase siguiente en los 5 gráficos.
- Antes de arrancar: Especificación de cada símbolo (margen; el 1:15 era de Swing) y Algo Trading activo.
- The5ers (enero): solo US100 por ahora; los .set v018 de The5ers del archivo anterior siguen valiendo para la v021
  añadiendo `InpMarginUsePct=95`.
