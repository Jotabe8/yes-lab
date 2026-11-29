# Nuevo sistema diversificador — bitácora (23/10/2026)
Listón: >= +0,1 R/op neto fuera de muestra, mayoría de la rejilla positiva, y que suba la probabilidad de pase junto al ORB US100.
Coste: spread real + 0,05 R/op (+0,01 R/noche de swap en swing).

## GER40 intradía (datos FTMO 2021-12→2026-05, IS hasta 2024-06) — engine.py, bateria_GER40.csv
- A. Reversión a la media de sesión: 0/12 combinaciones positivas OOS, mediana −0,12 R/op. DESCARTADA.
- B. Fade del gap de apertura: 1/12 positivas OOS, mediana −0,04 R/op. DESCARTADA.
Lectura: el DAX intradía sigue la dirección (por eso el ORB sí funciona ahí); la reversión no.

## D. Swing RSI(2) en D1 (Connors) — swing.py, datos D1 FTMO
| Mercado | IS (mediana rejilla) | OOS 2024-26 (mediana) | Ops/año |
|---|---|---|---|
| US500 | −0,002 | +0,253 | ~5 |
| US30 | −0,036 | +0,050 | ~6 |
| UK100 | −0,140 | −0,046 | ~3 |
| US100 | +0,006 | +0,176 | ~5 |
| XAUUSD | −0,203 | +0,172 | ~5 |
Sin edge en IS; lo positivo de 2024-26 coincide con el mercado alcista y son 8-30 operaciones. Además ~5 ops/año no mueven un challenge. DESCARTADA.

## Oro y FX intradía (Dukascopy 2018-01→2026-10, IS 2018-2023, OOS 2024-26, sesión Londres 08-17h)
| Mercado | A reversión: OOS>0, med IS→OOS | B fade gap: OOS>0, med OOS | C momentum media sesión: OOS>0, med IS→OOS |
|---|---|---|---|
| XAUUSD | 0/12, −0,18→−0,09 | 0/12, −0,17 | 3/12, −0,04→−0,07 |
| EURUSD | 12/12, −0,07→+0,09 | 0/12, −0,06 | 1/12, −0,03→−0,04 |
| GBPUSD | 9/12, −0,07→+0,02 | 0/12, −0,06 | 0/12, +0,03→−0,10 (elegida IS +0,13 → OOS −0,39: sobreajuste de libro) |
| USDJPY | 3/12, −0,18→−0,03 | 0/12, −0,17 | 6/12, +0,00→−0,00 |
Ninguna familia pasa el listón en ningún mercado.

## Conclusión (24/10/2026)
De 3 familias intradía × 5 mercados + swing D1 × 5 mercados, ningún sistema nuevo tiene edge robusto.
El único edge validado fuera del ORB US100 sigue siendo el ORB en GER40 (+0,074 R/op bruto, correlación 0,017).
Seguir probando familias nuevas sobre los mismos datos aumenta el riesgo de encontrar algo por azar (data snooping).

## ORB en apertura de Londres (oro/FX), parámetros fijos US100 — orb_multi.py
XAUUSD −0,089 R/op (0/72 rejilla) | EURUSD +0,049 (34/72) | GBPUSD −0,028 (21/72) | USDJPY +0,002 (66/72). Ninguno mejora a GER40.

## EA ORB_GER40_v100 (MQL5\Experts) — creado 24/10/2026
Copia del ORB US100 AGR v017 BUILD I con: horas en hora de Fráncfort (09:00 rango, 17:00 última entrada, 17:25 cierre) convertidas a servidor con desfase DST EE.UU./Europa (verificado 0 errores en 1.826 días; 120 días abre a las 11:00 servidor), riesgo 1 %, magic 261040, sin festivos USA ni FOMC, festivos Xetra 2026-27, CSV ORB_GER40_*.csv.
Paridad backtest MT5 (real ticks, sin retardo, 2021-12-13→2026-05-08) vs simulador: 931 días comunes, dirección 99,7 %, corr R 0,885, mediana ΔR −0,009. MT5: 937 ops, PF 1,16, +0,107 R/op.
Notas: (1) el CSV del tester no registró las ops del 19/07 al 15/11/2023 aunque sí se ejecutaron (fallo heredado del logger, no de la señal). (2) En fase fondeada el EA quita el trailing y pone BE a 2R: en MT5 la fondeada da +0,019 R/op vs +0,221 en challenge; sin trailing el simulador baja de +0,074 a +0,058, así que el BE 2R probablemente resta. Revisar antes de usarlo en fondeada.
Simulador de challenges del tester (1 %, cuota 104 $): 17 cuotas (1.768 $), 17 retiros (6.894 $).
Siguiente: forward en demo FTMO.

## ORB en Asia (Dukascopy 2018-2026, parámetros fijos US100) — 24/10/2026
| Mercado | R/op neto | Rejilla R>0 | R/op sin spread | Spread en entrada |
|---|---|---|---|---|
| Nikkei (09:00 Tokio) | +0,008 | 52/72 | +0,108 (PF 1,17) | 0,088 R |
| Hang Seng (09:30 HK) | −0,090 | 0/72 | +0,081 (PF 1,12) | 0,155 R |
| ASX 200 (10:00 Sídney) | −0,125 | 0/72 | +0,015 | 0,122 R |
Stops más anchos (20-40 % ATR) no lo rescatan: Nikkei como mucho +0,015 R/op, Hang Seng siempre negativo.
Veredicto: hay edge bruto en Nikkei y Hang Seng, pero el spread de la apertura asiática se lo come. Solo reconsiderar el Nikkei si el spread real de FTMO en la apertura de Tokio es mucho menor que el de Dukascopy.

## ORB en 8 índices más (Dukascopy 2018-2026, parámetros fijos US100) — 25/10/2026
| Índice (FTMO) | R/op neto | Rejilla R>0 | Sin spread | Spread en entrada |
|---|---|---|---|---|
| S&P 500 (US500.cash) | +0,009 | 62/72 | +0,062 (PF 1,09) | 0,057 R |
| Dow Jones (US30.cash) | −0,008 | 25/72 | +0,023 | 0,034 R |
| Russell 2000 (US2000.cash) | −0,027 | 23/72 | +0,049 | 0,058 R |
| FTSE 100 (UK100.cash) | −0,082 | 1/72 | −0,014 | 0,080 R |
| Euro Stoxx 50 (EU50.cash) | −0,228 | 0/72 | +0,012 | 0,228 R |
| CAC 40 (FRA40.cash) | −0,047 | 8/72 | +0,054 | 0,108 R |
| IBEX 35 (SPN35.cash) | −0,301 | 0/72 | +0,020 | 0,340 R |
| AEX (N25.cash) | −0,128 | 0/72 | +0,026 | 0,170 R |
Veredicto: ninguno tiene edge neto. El ORB funciona bruto en casi todos (+0,01 a +0,06 R), pero solo en US100 (+0,116 neto) y GER40 (+0,074) es lo bastante fuerte para pagar el spread.
Resumen de 14 índices probados: válidos US100 (fuerte) y GER40 (débil); Nikkei en el límite (depende del spread real de FTMO).
