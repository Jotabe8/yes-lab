# Historial de decisiones (abril → octubre 2026)

Detalle de resultados de las fases antiguas: `claude/07-investigacion-previa-en-pc.md`.

## Abril–mayo 2026 — EAs NNFX para FTMO (APARCADO)
- Carpeta `NNFX algo FTMO challenge`: NNFX_Clasico_v2 en EURAUD/USDJPY D1 (PF 1,29, DD < 4,5 %, riesgo 0,25 %), más Turtle D1 y Donchian H4. Portfolio 5 pares 0,40 %: P(pass) 69,7 %, pero ~10 meses de mediana por challenge.
- 11/05: estudio `nnfx_backtest` de 5 sistemas OOS. Ninguno supera +0,04 R de forma robusta → EV negativo con paciencia de 6 meses. Se fija el umbral de viabilidad: **mean R OOS ≥ +0,10, PF ≥ 1,20**. Regla: no comprar challenge si EV < +1.000 $.

## Mayo 2026 — Ruta manual en futuros (ABANDONADA)
- Informe de viabilidad + Plan operativo 12 meses + Tracker Excel.
- Objetivo 2.000–3.000 € netos/mes. Perfil: intermedio, 1–2 h/día, sesión USA, bankroll 1.500 €.
- Scalping de reversión a VWAP en el NQ con NinjaTrader 8, inspirado en Tradesfera. Firmas: Apex $50K en promo → MyFundedFutures Rapid → copy-trading Apex.
- Reglas mentales: presupuesto propio no renegociable; no dejar el ingreso base hasta 6 meses seguidos de payouts; tracking obligatorio.

## Mayo–junio 2026 — PropFirmSniper (DESCARTADO)
- EA de reversión BB, WR ~90 %, RR 1:10 negativo, tesis "escopeta" multicuenta. v1.20 → v1.51 (funded harvest, kill-switch WR) → versión H4 (13/06).
- Mejor caso GBPUSD H1 con objetivo 5 %: 47 % pass. Con reglas FTMO: ~17 %. Solo cuadra con fees muy baratas; OOS con relleno realista, R negativo.
- Análisis de julio: config óptima FundingPips 2-Step Pro, 2 % riesgo, 4 trades/día; 10 cuentas de 10K ≈ 95 % de al menos una fondeada. Conclusión: sin edge positivo no hay retiros recurrentes.
- Otras ideas de mayo sin validar: PropFirmNNFX, PropFirmSqueeze, NNFX_Pure (PF 0,69 en backtest), NNFX_Darwinex (cuenta 500 $).
- Pausa del proyecto hasta septiembre.

## Septiembre 2026 — Reinicio desde cero: EA ORB en MT5 (VIGENTE)
- EA automatizado sobre el CFD US100 en firmas forex/CFD que permiten EAs.
- **Apex descartada**: prohíbe cualquier automatización. Invalida la ruta de mayo.
- VWAP Mean Reversion US100 M5 → PF 0,83–1,01 → descartada.
- Variantes ORB: stop en extremo del rango PF 1,05 · 5 min/10 % ATR ~1,17 · 15 min/20 % ATR 1,20 (1,09 en 2026). Zona estable 10–15 min, 10–20 % ATR. Mejor OOS: **10 min / 15 % ATR**.
- **ORB_US100 v0.15**: ticks reales FTMO 2024-01 → 2026-09, PF 1,30, +65,3 % (0,5 %), 628 ops, +0,21 R/op. **Es el primer sistema del proyecto que supera el umbral de viabilidad fijado en mayo.**
- Riesgo 0,25–0,3 % → **0,5 %** tras el estudio multicuenta (27/09).
- v0.16 (27/09): salida por noticias USD/FOMC, control por PF móvil, CSV ampliado.
- Arranque del plan: **28/09/2026**.

## Octubre 2026 — Challenge real y búsqueda de segundo sistema (VIGENTE)
- 13/10: challenge real FTMO 1-Step 10K con la AGR v017 BUILD I (1,8 %). 23/10: riesgo bajado al 1 %.
- 21/10: walk-forward del ORB: reoptimizar empeora; parámetros fijos y meseta amplia (336/336 combinaciones con R > 0).
- 23/10: datos Dukascopy 2018-2020 → ORB 2018-2026 con 2.038 ops, PF 1,17, +0,116 R/op; positivo en 2018 y 2022 (no depende del mercado alcista); débil en 2020 (−0,06 R/op). Peor DD 37 R (antes se creía 24 R).
- 23/10: ORB GER40 validado (PF 1,11, +0,074 R/op, corr 0,017), pero en cartera solo equivale a subir el riesgo → demo. EA `ORB_GER40_v100` creado el 24/10.
- 23-25/10: descartados con datos PullbackTrend D1 (el PF 2,03 del informe original no se reproduce), VWAP MR (PF 0,88 en MT5), Connors MR, RSI(2) D1, reversión/fade del gap/momentum media sesión en GER40/oro/FX, momentum de cierre, cambio de mes, deriva nocturna, pre-FOMC, trend following multiactivo (Sharpe bruto ≈ 0, costes CFD 6-11 %/año, sin bonos), trend FX con 2 posiciones (1.968 combinaciones), 25.422 reglas intradía, breakout de noticias IPC/NFP, ORB en 12 índices más y en FX. Archivados (no borrados) en `_Archivo` (`LEEME_ARCHIVO.md`).
- 24/10: Consistency de FTMO verificada → **el 2-Step es mejor producto que el 1-Step para el ORB**. Punto de equilibrio: 2-Step, 2 % reto / 1,5 % fondeada, en el mayor tamaño (hasta 400K). Contradice la elección del 1-Step del 09/10.
- 25/10: filtro de volatilidad p90 elegido e implementado en **`ORB_US100_AGR_v018`** con paridad MT5 verificada. **Próxima cuenta: 2-Step Swing 100K** (contradice el descarte de la Swing del 09/10: ahora la exención de noticias en fondeada pesa).
- 25/10 (revisión de la migración, detalle en `decisiones/2026-10-25-tipo-cuenta-y-fondeada.md`): las contradicciones con el 09/10 se explican por la regla Consistency (12/10), el suelo trailing sin tope del 1-Step, los datos 2018-2026 y el 5,7 % de salidas en la ventana de noticias. **Propuesto: 2-Step Swing 100K y 1,5 % en fondeada** (probado en la rejilla 2-Step). **Trailing/BE en fondeada sin decidir:** el trailing de la v018 (`InpTrailFunded`) se heredó de la serie simulada y nunca se comparó; las comparaciones del 09/10 y 16/10 (1-Step 0,75 %) daban mejor el BE a +2 R (`InpFundedBreakevenR`). **Decidido por Jorge el 25/10 tras simularlo** (`cartera/fondeada_variantes.py`, informe `RESULTADOS_FONDEADA_VARIANTES.md`): fondeada **sin trailing y con stop a entrada a +2 R** (`InpTrailFunded` = false, `InpFundedBreakevenR` = 2). 2-Step 100K al 1,5 %: neto medio +25.157 €/año con BE frente a +17.488 € con trailing; gana en 2018-22 y 2023-26; DD 35 R frente a 59 R. El reto sigue con trailing 3R/1R (casi indiferente). Valores por defecto de la v018 cambiados. Cuenta 2-Step Swing 100K y 1,5 % en fondeada quedan como plan.
- Conclusión: en los mercados de FTMO, el edge explotable con estos datos es el ORB del US100 y, en segundo plano, el del GER40.

## Lecciones que no hay que volver a aprender
1. Comprobar primero si la firma permite EAs.
2. Win rate alto ≠ edge: mirar PF y esperanza en R, siempre fuera de muestra.
3. Umbral: mean R OOS ≥ +0,10 y PF ≥ 1,20 antes de gastar en challenges; EV del challenge ≥ +1.000 $.
4. Varias cuentas con el mismo EA están correlacionadas: solo diversifican riesgo de impago de la firma.
5. Hedging entre cuentas/firmas: prohibido y detectable.
6. Optimizar solo en zonas estables de parámetros; reservar el último 30 % como fuera de muestra.
7. Paridad Python ↔ MT5 (p. ej. `iATR` usa SMA, no Wilder) antes de fiarse de un backtest en Python.
8. El DD total del 10 % mata más challenges que el diario.
9. Fijar hipótesis y rejilla antes de mirar resultados; holdout que se abre una sola vez; exigir meseta. Seguir probando familias nuevas sobre los mismos datos aumenta el riesgo de encontrar algo por azar.
10. Reglas de la firma por fecha de pedido: leer las vigentes (p. ej. Consistency desde el 12/10/2026) antes de elegir producto; cambian qué producto conviene.
