# EAs del proyecto

| Carpeta | EA | Magic | Estado |
|---|---|---|---|
| `historico/v017_BUILD_I/` | `ORB_US100_AGR_v017_BUILD_I.mq5` | 261017 | Corrió en la 1-Step 10K del 13-10 al 08-11. Retirado |
| `historico/v018_original/` | `ORB_US100_AGR_v018.mq5` (25-10, fondeada corregida: sin trailing, BE +2 R) | 261018 | Corrió en la 10K del 08-11 al 14-11 |
| `v018_cuentas_nuevas/` | v018 + CSV con el nº de cuenta, y .set de FTMO 2-Step 10K y The5ers | 261018 | Preparado para cuentas nuevas. **Sin el tope de 21 días de la v019** |
| `v019/` | `ORB_US100_AGR_v019.mq5` = v018 + tope de 21 días sin operar (riesgo al 25 %) | 261018 | En la 1-Step 10K desde el 14-11. Validación: `metodo/pruebas/orb_v019/INFORME.md` |
| `v020/` | v019 + CSV por cuenta, con el .set de la 1-Step real | 261018 | Intermedia |
| `v021_v022/` | v021 = + tope de lotes por margen (`InpMarginUsePct`); v022 = + filtro que falla cerrado y avisos | 261018 | Intermedias |
| `v023_v005/` | **ORB_US100_AGR_v023** y **ORB_EnJuego_v005** (V2), con los .set de 2-Step Standard 10K | 261018 / 261311-261314 | **Los que van en las cuentas A/B/C del Black Friday** (`LEEME_CUENTAS_BLACK_FRIDAY.md`) |
| `v2_EnJuego/` | ORB_EnJuego v003 y v004 | 26131x | Históricos de la V2 |
| `ger40/` | `ORB_GER40_v100.mq5`, `GER40_EMA20_v100.mq5` | 261040 | Descartados (sin ventaja fuera de muestra) |

## Cuidado: fondeada en v019 a v023

Los valores por defecto de la fondeada son los antiguos en todas: `InpTrailFunded = true` ("Trailing stop también en la
fondeada") e `InpFundedBreakevenR = 0` ("Fondeada: stop a entrada al ganar X R"). Lo decidido el 25-10 es `false` y
`2`. Comprueba el .set antes de que una cuenta pase a fondeada. Detalle en
`proyecto_ftmo/RESUMEN_FUERA_DEL_REPO.md`, punto 2.1.
