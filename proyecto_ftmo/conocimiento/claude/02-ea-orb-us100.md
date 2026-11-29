# EA ORB_US100 — ficha técnica

## Versiones vigentes (25/10/2026)
| EA | Uso | Magic | Notas |
|---|---|---|---|
| `ORB_US100_AGR_v017_BUILD_I` (en MT5 `..._BUILD_I_1`) | Challenge 1-Step 10K actual, riesgo 1 % | 261017 | No tocar. Copia en `ea/` |
| **`ORB_US100_AGR_v018`** | **Próxima cuenta: 2-Step Swing 100K** | 261018 | Paridad MT5 verificada. Copia en `ea/` |
| `ORB_GER40_v100` | Demo/forward | 261040 | Horas de Fráncfort convertidas a servidor con cambios de hora (0 errores en 1.826 días). En fondeada quita el trailing y pone BE 2R (+0,019 R/op en MT5 vs +0,221 en challenge): revisar antes de usarlo en real |

### Cambios de la v018 frente a la v017 BUILD I (valores por defecto)
| Parámetro (nombre interno → etiqueta en MT5) | v017 | v018 |
|---|---|---|
| `InpModel` → "Tipo de challenge FTMO: 1 = 1-Step, 2 = 2-Step" | 1 | **2** |
| `InpAccountSize` → "Tamano nominal del challenge" | 10000 | **100000** |
| `InpRiskP1Pct` → "% de riesgo por trade en Fase 1" | 1,8 (bajado a 1 en la cuenta real) | **2,0** |
| `InpRiskFundedPct` → "% de riesgo por trade en la cuenta fondeada" | 0,75 | **1,5** |
| `InpTrailFunded` → "Trailing stop tambien en la fondeada (v0.18)" | — | **true** (nuevo) |
| `InpFundedBreakevenR` → "Fondeada: stop a entrada al ganar X R" | 2,0 | **0** |
| `InpVolFilter` / `InpVolPct` / `InpVolLookback` → "no operar con volatilidad extrema" / "...si el ATR% diario supera este percentil" / "...de los ultimos X dias" | — | **true / 90 / 252** (nuevo) |
| `InpMagic` → "Numero magico" | 261017 | 261018 |
| `InpSimFee` → "Cuota de cada challenge en $" | 104 | 489 (= 439 € con promoción; con la tarifa de 540 € poner **605**) |
Además: CSV `ORB_AGR_v018_*.csv`, festivos USA y FOMC hasta 2027. Filtro de noticias desactivado (como en la v017).

**Filtro de volatilidad (validado 25/10, selección 2018-22 / validación 2023-26):** R/año 6,1→8,8 y 27,7→32,2; DD 51→45 R; 2020 −26→−15 R. Elegido p90 solo (p95, medio riesgo, gap > 1 ATR, SMA50, solo largos y rango mínimo probados y peores o no robustos).
**Backtest MT5 v018** (2021-10→2026-09, 100K, 1:100, real ticks): 1.003 ops, PF 1,25, +0,166 R/op, peor día 3,14 %, máx. 19 pérdidas seguidas; dirección 99,4 % y corr R 0,992 con Python. Simulador del tester (una trayectoria, orientativo): 35 cuotas (17.115 $), 45 retiros (179.778 $), neto +162.663 $ en 5 años.
**Walk-forward (21/10):** reoptimizar cada 6 meses empeora (OOS +0,065 R/op) frente a parámetros fijos (+0,179); las 336 combinaciones tienen R > 0 → meseta, no pico.

---
## Ficha original (v0.16, 27/09/2026)

Archivo más reciente: `Claude outputs/ORB_US100_v016.mq5` (v0.16, 27/09/2026). Magic 261001.

## Lógica
- Símbolo: CFD Nasdaq (US100.cash en FTMO, USTECH100M en MetaQuotes). TF M5. El EA se niega a arrancar si el símbolo no es el Nasdaq.
- Rango de apertura: primeros **10 min** tras la apertura cash USA (16:30 hora servidor = 15:30 España).
- Entrada modo 0 (por defecto): dirección de la vela del rango, a mercado al terminar el rango. Doji (cuerpo < 10 % del rango) → no opera.
- Modo 1 alternativo: ruptura con órdenes stop OCO.
- Stop modo 1: **15 % del ATR diario(14)**. Sin objetivo (TargetR = 0). Cierre forzado 22:30 servidor. Última entrada 22:00.
- 1 operación/día máximo. Nunca pasa la noche.
- Perfil estadístico (FTMO): ~35 % aciertos, ganancia media 2,45 R, +0,21 R/op, ~19 ops/mes.

## Parámetros clave (valores por defecto v0.16)
| Grupo | Parámetro | Valor |
|---|---|---|
| Riesgo | InpRiskPct | 0,5 % sobre tamaño nominal |
| | InpMaxNotionalX | 6× cuenta |
| Señal | InpORMinutes / InpStopDailyAtrPct | 10 / 15 |
| Frenos | Pérdida diaria / total | 3 % / 8 % (firma: 5 % / 10 %) |
| | Max trades/día | 1 |
| Noticias | Filtro USD alto impacto | ±30 min (solo demo/real, calendario MT5) |
| | Salida antes de noticia | 5 min antes (mín. 3); no cierra en los 2,5 min previos (regla FTMO) |
| | Cierre antes del FOMC | sí, 21:00 servidor; fechas 2024-2026 en el código (funciona en tester) |
| PF móvil | Ventana / mínimo | 60 ops / actúa desde 40 |
| | PF < 1,0 → riesgo 0,3 % · PF < 0,9 → deja de abrir (reinicio manual) | |
| Log | CSV en Common\Files | ORB_live_v16.csv / ORB_backtest_v16.csv (riesgo, R, comisión, slippage entrada y stop, PF móvil) |

Festivos USA 2024-2026 incluidos en el código (los parámetros string se cortan a 255 caracteres).

## Configuración del tester
- "Every tick based on real ticks", M5, apalancamiento 1:30.
- MetaQuotes: depósito 100.000 USD (lote mínimo 1 en USTECH100M; con 10K el lote no cuadra).
- FTMO-Demo: hizo falta depósito de 1.000 M, tamaño nominal 100K y frenos desactivados; descontar la comisión ficticia (~1.660 $/lote/lado).

## Aprendizajes del tester MT5
- El tester conserva los parámetros de la prueba anterior → comprobar siempre los valores en el informe.
- Al cambiar de servidor el símbolo vuelve a EURUSD.
- Datos MetaQuotes tienen huecos (operaciones que "pasan la noche"); los de FTMO no.
- Criterios de paso a demo (Excel, hoja Backtests): PF > 1,2 · 0 días > 5 % · fuera de muestra coherente · 200+ trades.

## Pendiente en el EA
- ✅ Filtro/salida por noticias (hecho en v0.16; `estado-proyecto` lo marcaba pendiente).
- Backtest de la v0.16 para confirmar que la salida por noticias no degrada el PF.
- Confirmar comisión real de US100.cash con 0,01 lotes en demo FTMO.
