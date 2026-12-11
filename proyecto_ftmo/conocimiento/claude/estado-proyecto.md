# Estado del proyecto Prop Firm Challenges

Actualizado: 25/10/2026 (sección ⭐ de arriba; el resto, hasta 23/10/2026) · Índice de toda la documentación: `claude/00-indice.md`

## ⭐ ACTUALIZACIÓN 25/10/2026 — integrada desde otra conversación (manda sobre lo de abajo si chocan)
Fuente: `knowledge/investigacion-2026-10-25/00_RESUMEN_PROYECTO.md` y sus informes `RESULTADOS_*.md`.

**Próxima cuenta: FTMO 2-Step tipo Swing, 100K (o mayor), con `ORB_US100_AGR_v018`**, riesgo 2 % en el reto (`InpRiskP1Pct`, "% de riesgo por trade en Fase 1") y 1,5 % en la fondeada (`InpRiskFundedPct`, "% de riesgo por trade en la cuenta fondeada"). Antes de comprarla: verificar el apalancamiento de la Swing en índices (el ORB al 2 % mueve 9-13× la cuenta, tope 20× por `InpMaxNotionalX`, "Exposicion maxima = X veces la cuenta"); si no llega a ~15×, bajar riesgo o limitar `InpMaxNotionalX`.

**Por qué cambia el plan:** la regla **Consistency** de FTMO (pedidos desde el 12/10/2026, sustituye a la Best Day Rule): mejor día ≤ 50 % del beneficio TOTAL neto, para pasar y para cobrar. Instant 30 %, 2-Step no la tiene. Penaliza al ORB, que concentra el beneficio en pocos días grandes (trailing 3R/1R). Con las reglas oficiales, el 2-Step es mejor producto que el 1-Step. El challenge actual (pedido 24706980 del 13/10/2026) **está bajo Consistency**.

**Challenge actual (1-Step 10K, …8006):** sigue con la v017 BUILD I al 1 %, no se toca. Cierre 23/10: balance 10.137,43 $, suelo 9.137,43 $, faltan 862,57 $. **P(pasar) desde aquí al 1 %: ~52 % (~21 ops).** Es la cifra oficial desde el 25/10: Monte Carlo con todo el histórico 2018-2026 (2.038 ops), coste extra 0,05 R/op y la regla Consistency ya modelada (el reto solo se da por pasado cuando beneficio neto ≥ 1.000 $ y mejor día ≤ 50 % de ese beneficio). La cifra del 66 % (solo 2023-10→2026-09, los mejores años) queda retirada. Consistency hoy: mejor día 429,91 $ → al llegar al +10 % (1.000 $) el límite es 500 $, así que **no frena el pase** salvo que salga un día futuro > 500 $ (~5 R al 1 %); en ese caso no se suspende, solo hay que seguir operando hasta que el beneficio neto llegue a 2 × ese día. El PC tiene que estar encendido antes de las 15:40 España (16:40 servidor); el 16/10 se perdió una sesión por un apagado de Windows.

**Sistemas validados:** ORB US100 (2018-2026: 2.038 ops, PF 1,17, +0,116 R/op bruto, 8 de 9 años positivos, peor DD 37 R; débil en volatilidad extrema, 2020 −0,06 R/op) · ORB US100 + filtro de volatilidad p90 (= v018; paridad MT5 corr R 0,992) · ORB GER40 (PF 1,11, +0,074 R/op, corr 0,017; solo demo/forward, no mejora la cartera).
**Descartados con datos (23-25/10):** PullbackTrend D1, Connors MR, RSI(2) D1, momentum de cierre, cambio de mes, deriva nocturna, pre-FOMC, trend following multiactivo (32 mercados), trend FX con 2 posiciones, búsqueda masiva de 25.422 reglas intradía, breakout de noticias IPC/NFP, ORB en 12 índices más y en FX. Nikkei en el límite (revisar solo si el spread FTMO del JP225.cash a las 02:00 España < 7 pts). Candidatas débiles solo para demo: oro 07:30 España (seguir 2 h) y USDJPY 01:00 servidor (contra 1 h). Detalle: doc `01-historial-decisiones.md` y carpeta de informes.

**Economía (1 año, 2-Step 100K, cuota 439 € = precio con promoción, recompra ilimitada; con la tarifa de 540 € restar ~600-880 € al neto medio: Swing + v018 ≈ +18.700 €, P10 ≈ −1.700 €, caja ≈ −1.600 € / −5.400 €):** Swing + v018 → neto medio +19.382 €, P10 −813 €, mediana +16.841 €, 89 % de años positivos, 7,5 cuotas. Swing base +18.272 €; Standard con cierre 15:57 España en días de noticia +16.772 €; Standard sin protección +14.699 €. Caja: peor momento del año ~−1.300 € (mediana), hasta ~−4.400 € en el 10 % peor. 2,5 % de riesgo es un precipicio (deslizamiento > 1,2 R rompe el diario). 1-Step 10K con Consistency y 632 €: 1 % +789 €, 1,5 % +965 €, 2 % +388 €.

**Pendientes nuevos:** (1) apalancamiento Swing antes de comprar; (2) si la fondeada fuera Standard, activar cierre preventivo solo en días de noticia (cerrar a diario a las 15:57 mata el edge, R −0,007); (3) VPS al pasar el primer challenge y comprar la segunda cuenta; (4) gestoría antes del primer retiro; (5) opcional: forward demo GER40 y candidatas débiles; spread JP225; (6) seguimiento semanal real vs simulador.

**⚠️ Contradicciones con lo anterior (pendientes de confirmar con Jorge):**
1. **Resuelto 25/10 (Jorge):** se mantiene 2-Step Swing 100K; falta el apalancamiento. Swing: el 09/10 se descartó (doc 08) por inútil para un intradía y por menos apalancamiento; ahora es la cuenta recomendada (exenta de noticias en fondeada y sin Consistency). El riesgo de apalancamiento sigue abierto.
2. **Resuelto 25/10:** 2-Step. 1-Step vs 2-Step: el 09/10 ganó el 1-Step (simulación con Best Day sobre días positivos); con Consistency gana el 2-Step.
3. ~~Trailing en la fondeada~~ **Resuelto 25/10:** fondeada con BE a +2 R y sin trailing (simulado en 2-Step 100K: +25.157 €/año frente a +17.488 €); v018 corregida. Texto original: el 09/10 "el trailing en la fondeada resta" (v017 pone stop a entrada a +2 R); la v018 activa `InpTrailFunded` y quita el BE (`InpFundedBreakevenR` = 0), respaldada por el ciclo 2-Step 100K y el tester.
4. **Resuelto 25/10:** 1,5 %. Riesgo fondeada: 0,75 % (v017) → 1,5 % (v018).
5. ~~Nº de operaciones (8 vs 6)~~ **Resuelto 25/10:** son 6. Las 6 de la tabla suman exactamente +137,43 $ (= balance 10.137,43 $) y el 24–25/10 es fin de semana; el "8" del resumen era un error y ya está corregido.
6. ~~Precio 2-Step 100K: 540 € vs 439 €~~ **Resuelto 25/10:** la tarifa es **540 €**; 439 € era un precio con promoción (los agregadores lo muestran tachado desde 540 €). La cuota no cambia las operaciones simuladas: con 540 € el neto medio baja ~600-880 € (Swing + v018 ≈ +18.700 €) y las conclusiones se mantienen. El punto de equilibrio 1-Step vs 2-Step (`equilibrio.py`) ya usaba 540 €. `anio_100k.py` queda con 540 € por defecto; falta ejecutarlo en el PC para la cifra exacta.
7. ~~Probabilidad 66 % vs ~52 %~~ **Resuelto 25/10:** probabilidad del challenge actual al 1 % = **~52 %** (2018-2026, incluye 2018, 2022 y el crash de 2020). El 66 % salía de la ventana 2023-10→2026-09, la mejor racha del sistema (+0,11 a +0,29 R/op), y sobrestima. Rango por período: 45 % (2018-20) – 66 % (2023-26).
8. ~~Best Day 50,6 % vs Consistency~~ **Resuelto 25/10:** el 50,6 % (sobre días positivos) era la Best Day Rule antigua y ya no aplica. Con Consistency cuenta el beneficio total neto: hace falta neto ≥ 2 × mejor día (hoy 429,91 $ → ≥ 859,82 $), por debajo del objetivo de 1.000 $, así que hoy no frena. Los dos Monte Carlo (mc3.py y mc4.py) ya aplicaban la regla así, por lo que el ~52 % la incluye.

## Decisiones
- Reinicio desde cero tras una pausa de 4 meses (mayo a septiembre de 2026). Fecha de inicio: 28/09/2026.
- La ruta es un **EA automatizado en MT5** que opera el CFD US100 en firmas forex/CFD que permiten EAs (FTMO, FundingPips, FundedNext).
- Apex queda descartada porque prohíbe toda automatización ("No Automation or Algorithm Usage allowed").
- PropFirmSniper no sirve tal cual para vivir de payouts: tiene esperanza negativa.
- **La reversión a VWAP en M5 queda DESCARTADA**: profit factor 0,83–1,01.
- **Estrategia activa: ORB_US100 v0.16** (v0.15 + cierre antes del FOMC + registro ampliado + bloqueo de entradas tardías + máximo 1 entrada al día + motivo diario en el registro). Rango de apertura de 10 minutos, entrada en la dirección de la vela, stop en el 15 % del ATR diario, sin objetivo y cierre a las 22:30. **Backtest v0.16 con datos de FTMO: PF 1,33, +72,0 %** (v0.15: PF 1,30, +65,3 %). Es el primer sistema del proyecto que supera el umbral de viabilidad fijado en mayo (mean R OOS ≥ +0,10, PF ≥ 1,20).
- **Dos versiones con la misma señal (aclarado con Jorge el 09/10/2026):** la **v0.16 al 0,5 %** es la "vanilla" para la demo (prueba técnica de ejecución); la **AGR v0.17** es la que se usará en los challenges reales, si la demo sale bien (decisión de Jorge, 28/09/2026).
- **Tipo de cuenta elegido (09/10/2026): FTMO 1-Step Standard, en USD.** Simulación (bootstrap, 10K, 12 meses): 1-Step 2 % / 0,75 % → neto medio ~3.240 $, P(pérdida) 4 %, 1.er retiro ≤ 3 meses 73 %; 2-Step 2 % / 2 % / 0,75 % → 2.576 $, 8 %, 57 %. Swing descartada (solo 2-Step y menos apalancamiento). Cuenta en USD para evitar el 0,7 % de conversión. Pendiente de confirmar en la web oficial: precio del 1-Step 10K (~€79) y si se reembolsa la cuota. Detalle de reglas en `claude/08-ftmo-terminos-y-condiciones.md`.
- ~~Riesgo 0,25–0,3 %~~ → 0,5 % (estudio multicuenta) → **para challenges, 2 % en el challenge y 0,75 % en la fondeada** (estudio agresivo del 27/09/2026).
- **Comisión real de US100.cash en FTMO = 0 (confirmado el 28/09/2026 y de nuevo con las operaciones del 02/10 y 05/10)**. El backtest sin comisión (PF 1,33) es el válido.
- **Filtro de noticias del calendario DESACTIVADO (30/09/2026).** Motivo: el 30/09 bloqueó la entrada por el MNI Chicago Business Barometer (16:45 servidor, rojo en MT5) y habría cerrado la posición cada miércoles por los inventarios de petróleo EIA (17:30 servidor, rojo). El backtest no tenía ese filtro. Según FTMO, la restricción de noticias **no aplica en Challenge ni Verification** y en la cuenta fondeada solo aplica a Standard (no a Swing), ±2 min, y solo a una lista concreta (tipos de la Fed, NFP, CPI, PIB; inventarios de crudo solo para petróleo) — https://ftmo.com/en/faq/can-i-trade-news/. Los datos USA de esa lista salen a las 15:30 servidor (antes del rango) y el FOMC se sigue cerrando aparte.
- **Trailing stop por ATR (estilo NNFX) DESCARTADO (09/10/2026).** Simulado con las velas M1 de FTMO, 2021-09 a 2026-09, 1.206 operaciones (la base reproduce el backtest: R medio +0,216, PF 1,31, 30 % de aciertos; 2021–2023 fuera de muestra también positivos). NNFX escalado al stop del ORB (activar a +1,33 R, distancia 1 R) → R medio +0,112 (−48 %); NNFX completo (mitad en +0,67 R, BE, trailing) → +0,067 (−69 %). Las 20 combinaciones de activación 1–4 R × distancia 0,5–3 R empeoran todas; objetivos fijos de 2/3/5 R también. Motivo: 150 operaciones > 3 R aportan +776 R y el resto suma −515 R; el edge está en la cola. Que el 59 % de las que tocan +1 R acaben en −1 R es el coste de esa cola. Único ajuste neutro: breakeven a +2 R (`InpBreakevenR` = 2, ya existe): +0,236 R, PF 1,39, DD 27 R frente a 32 R, pero t = 1,2 (no significativo). No se cambia la demo. **Ampliado el mismo día a otros tipos de trailing** (bloquear 30/50/70 % del máximo, mínimo de las últimas 30/60/120 velas M1, salida al cerrar por debajo de una EMA, trailing solo al final de la sesión desde las 19:00–21:30, stop escalonado): ninguno supera la versión sin trailing; algunos reducen el drawdown (32 R → 21–27 R) a cambio de menos R medio. Corregido un fallo de la simulación (salida al precio del stop cuando el precio ya estaba por debajo) que hacía parecer que el trailing desde las 21:00 duplicaba el R medio.
- **Trailing en la AGR 1-Step: SÍ compensa, pero solo en el challenge (estudio del 09/10/2026).** Monte Carlo con las reglas 1-Step (2 % / 0,75 %, objetivo +10 %, suelo móvil del 10 %, Best Day 50 %, cuota 93 $, retiro cada 10 operaciones al 90 %, recompra al fallar; cuenta "zombi" cuando el colchón deja menos de la mitad del riesgo = perdida), bootstrap por bloques de 20 sobre 1.206 operaciones M1 2021–2026, 10.000 trayectorias, 12 meses. Actual sin trailing: neto medio 2.672 $, P(pérdida) 7 %, pasa el 34 % de los intentos, cuotas p90 11. **Mejor combinación: challenge con trailing que se activa a +3 R a 1 R de distancia + fondeada con stop a entrada a +2 R: 3.123 $ (+17 %), P(pérdida) 2 %, pasa el 44 %, 1.er retiro ≤ 3 meses 76 % (frente a 68 %), cuotas p90 9.** Se mantiene en los dos periodos por separado (2021–2023: 2.138 → 2.483 $; 2024–2026: 3.027 → 3.595 $). Motivo: en el challenge el premio está topado (+10 % = 5 R) y la Best Day Rule penaliza los días enormes; en la fondeada los retiros son lineales y la cola vale dinero. El trailing en la fondeada resta. Pendiente: implementarlo en la AGR y verificarlo en el tester con ticks reales (con distancia 1 R la precisión M1 importa).
- **Regla del PF móvil DESCARTADA (27/09/2026)**: `InpPfControl = false` por defecto.
- **La puerta "40 operaciones con PF ≥ 1,15" queda DESCARTADA (27/09/2026):** con 30 % de aciertos y 2,3 R de desviación por operación, un sistema con el edge real la pasa el 61 % de las veces y uno sin edge el 35 %. El forward valida la **ejecución** (coincidencia operación a operación con el backtest de las mismas fechas, slippage, comisión). La evidencia del edge es el backtest (628 ops, t ≈ 2,5).
- **Varias cuentas iguales a la vez no aumentan la probabilidad de pasar** (mismas operaciones): 3 cuentas 10K simultáneas → 55 % con algún retiro en 3 meses, igual que 1 sola. Solo multiplican dinero y cuotas. Escalonar el inicio 10–25 operaciones apenas cambia (57–59 %).
- **Plan decidido por Jorge el 27/09/2026:** demo de FTMO (prueba técnica) → challenges baratos 10K (ahora 1-Step, ver arriba).
- **Sin VPS (decidido el 27/09/2026):** el EA corre en el PC de Jorge, que queda encendido. Checklist de configuración y riesgos en `claude/06-contexto-personal-y-restricciones.md`.

## Estudio de mejoras (09/10/2026)
Doc: https://claude.ai/code/artifact/14464dbc-1b6d-4a93-933a-5ee8231d084e
- Simulación 1-Step 10K a 12 meses: BUILD F 2.694 $ → BUILD G 3.157 $ → G + fondeada 1 % + 1 % a +8 % → **3.928 $** (P(pérdida) 3 %, pasa 46 %). Fondeada ≥ 1,25 % empeora el peor 10 %.
- Señal sin cambios: salidas 21:30/22:00/23:00 peores; girarse tras el stop inestable; día de la semana, tamaño del rango, cuerpo y volatilidad = ruido. Candidato a validar: gap y día anterior a favor a la vez (+0,44 R frente a +0,14, t ≈ 2, positivo los 6 años).
- Momentum de la última media hora (Gao 2018) probado en US100 M1: −0,8 bp/día → descartado.
- Literatura: Zarattini y Aziz (ORB 5 min QQQ, stop 5 % ATR, mejor sin objetivo, +0,18 R) confirma el diseño.
- El servidor de FTMO va siempre a hora de Nueva York + 7 (la apertura sigue a las 16:30 servidor también en las semanas de desfase del cambio de hora; comprobado con M1 de octubre 2024/2025 y marzo 2025/2026).
- FTMO 1-Step oficial: Best Day por ganancias cerradas diarias, no es infracción; primer retiro a partir del día 14 y luego a demanda; en el 1-Step no se puede dejar el beneficio en la cuenta; cuota no reembolsable (versión US); precio US 10K 89 $. Escalado en 1-Step sin confirmar.
- Herramientas prioritarias: notificaciones push de MT5 y VPS al empezar el challenge.

## Tester de la AGR BUILD H (13/10/2026)
US100.nocom, 2025 completo (año flojo), ticks reales, depósito 10.000, simulador activo (cuota 104 $): 213 ops, 8 cuotas, 2 challenges superados, 7 fallos, 6 retiros por 3.076 $, **neto +2.244 $**; primera fondeada 20/02, primer retiro 06/03. Trailing: 76 modificaciones, 41 stops a entrada; 12 salidas por stop movido con beneficio (+5.488 $). Peor día 2,57 % (< 3 %). Pérdida típica por stop 210–220 $ (spread y deslizamiento del tester). 13 días con "lote < mínimo" = cuentas agotadas cerca del suelo (zombis).
- Paridad con Python: la misma secuencia de 2025 en el simulador Python da 7 cuotas, 2 superados, 6 fallos, 8 retiros, neto +2.661 $. El resultado del tester está en el percentil 47 del Monte Carlo de 2025 (media 2.615 $, P(pérdida) 8 %): resultado típico, la lógica del EA cuadra con el modelo.
- En el tester se arrastraban `InpNewsFilter`/`InpNewsExit` = true y `InpSimFee` = 104 de pruebas anteriores (sin efecto en el tester); en la cuenta real deben ir en false.

Dashboard del proyecto (13/10/2026): https://claude.ai/artifact/HaWMtwyAkxRPP1Hcu92k8i — regla de las 8 cuotas, challenges, retiros, demo, backtest, tester y simulación. Sus datos son copias del Tracker de Excel: al registrar un challenge o un retiro, pedir a Claude que los actualice también aquí.

## CHALLENGE REAL EN MARCHA (desde el 13/10/2026)
- FTMO 1-Step 10K, cuenta …8006. EA `ORB_US100_AGR_v017_BUILD_I` (en MT5 aparece como `..._BUILD_I_1`) cargado el 13/10 a las 21:17 servidor: BUILD I verificada, "Challenge 1-Step | suelo 9000.00", riesgo 1,8 % = 180 $, avisos push llegando al móvil. Primera operación posible: 14/10 a las 16:40 servidor (15:40 España).
- Parámetros revisados en capturas: modelo 1, fase 0, tamaño 10000, fondeada 0,75 %, noticias false/false, FOMC true, trailing 3 R / 1 R, +8 % → 1 %, cuenta agotada 50 %, push true.

## T&C de FTMO actualizados (12/10/2026)
Comparados palabra a palabra con la versión del 4/08/2026: el único cambio de fondo es un producto nuevo, la **FTMO Instant Account** (cuenta sin challenge: se paga, se opera con objetivos propios y, al cumplirlos, el beneficio pasa a la FTMO Account como primer reward; solo una a la vez; activación en 30 días; cuenta para el tope de 400K). Reglas del challenge, reembolsos, inactividad, normas de riesgo (7.4–7.6) y tope de 400K sin cambios. Precio y objetivos de la Instant Account sin consultar.

## Operativa del challenge (13/10/2026)
- No tocar el EA ni operar a mano durante el challenge; no cambiar parámetros salvo `InpStage` = 2 al pasar a fondeada.
- Cambio de hora: 25/10–1/11/2026 Europa ya en horario de invierno y EE. UU. no → la entrada es a las 14:40 hora de España esa semana (el servidor sigue NY+7). Desde el 2/11 vuelve a las 15:40.
- 28/10/2026 FOMC: el EA cierra la posición a las 20:55 servidor. 26/11 y 27/11 festivo/cierre anticipado: no opera.
- Windows Update solo se puede pausar unas 5 semanas: renovar la pausa a mediados de noviembre.
- Tope de cuotas (análisis 13/10/2026, 18 meses, 3.000 trayectorias): regla propuesta **parar y revisar si se compra la cuota n.º 8 y el neto acumulado (retiros − cuotas) sigue negativo** (~710 $ gastados). Con el edge del backtest eso ocurre el 4 % de las veces; con la mitad del edge, el 16 %; sin edge, el 39 %. Con 6 cuotas: 10 % / 24 % / 46 % (demasiadas falsas alarmas); con 10: 2 % / 11 % / 32 %. **ACEPTADA por Jorge el 13/10/2026: regla fija, no se renegocia en caliente**; consultar gestoría antes del primer retiro (IRPF/RETA y compatibilidad con el paro si no renuevan el contrato en diciembre).

## Challenge: operaciones (actualizado 23/10/2026)
| # | Fecha | Lado | Lotes | Entrada | Stop | Salida | Resultado |
|---|---|---|---|---|---|---|---|
| 1 | 14/10 | Compra | 2,77 | 30.362,98 | 30.298,40 | SL 30.297,63 | −181,02 $ (−1,01 R) |
| 2 | 15/10 | Compra | 2,62 | 29.609,48 | 29.546,04 | SL 29.536,83 (9 pts de deslizamiento) | −190,34 $ (−1,06 R) |
| 3 | 16/10 | Venta | 2,52 | 29.693,83 | 29.765,38 | Trailing (5 movimientos) 29.523,23 | +429,91 $ (+2,38 R) |
| 4 | 19/10 | Venta | 2,38 | 29.560,63 | 29.633,44 | SL 29.633,78 | −173,15 $ (−1,00 R) |
| 5 | 22/10 | Compra | 2,33 | 29.347,38 | 29.271,77 | SL 29.275,13 | −168,34 $ (−0,96 R) |
| 6 | 23/10 | Compra | 2,19 | 28.870,58 | ~82 pts | Trailing 29.062,63 | +420,37 $ (+2,34 R) |
A 23/10: 6 ops, 2 ganadoras, +0,69 R; balance 10.137,43 $ (+1,37 %); suelo 9.137,43 $; faltan 862,57 $ (~4,8 R al 1,8 %; ~8,5 R al 1 % actual). Best Day (regla antigua, sobre días positivos): 429,91 de 850,28 = 50,6 %. ⚠️ Desde el 25/10 se mide con Consistency (sobre beneficio total neto): con objetivo de 1.000 $ el límite es 500 $ y 429,91 $ lo cumple. Sin operación el 17, 20 y 21/10 (motivo pendiente de comprobar en Expertos). Trailing verificado en real.

## NNFX puro frente al EA actual (16/10/2026)
Misma señal ORB, 1.206 días M1 FTMO 2021–2026. NNFX = stop 1,5 ATR diario, mitad cerrada a 1 ATR, resto a break even, trailing a 1,5 ATR tras moverse 2 ATR.
- Intradía (cierre 22:30): R medio +0,014 (por 1,5 ATR de riesgo), PF 1,11; solo el 5 % llega a 1 ATR en el día. Challenge 12 m: neto −47 $, P(pérdida) 74 %, casi nunca cobra en 3 meses (1 %).
- Multi-día (mantiene la posición, cierra el viernes): 369 ops, R medio −0,052, PF 0,85; neto 12 m −186 $, P(pérdida) 87 %.
- EA actual: +0,216 R, neto 12 m +3.188 $, P(pérdida) 2 %. **NNFX descartado**: el stop de 1,5 ATR es 10 veces más ancho, el lote 10 veces menor y la ventaja de la apertura se diluye.

## Trailing más permisivo en el challenge (16/10/2026)
13 variantes (activación 3–6 R, distancia 1–3 R, bloquear 50–60 % del máximo), Monte Carlo 12 meses 1-Step 10K, 3.000 trayectorias. Más permisivo sube el R medio por operación (actual +0,174 → hasta +0,201) pero baja el neto del challenge: actual 3 R / 1 R 3.182 $ (pasa 47 %); 3 R / 1,5 R 3.164 $ (equivalente); 3 R / 2 R 3.074 $; 4 R / 3 R 2.972 $; 6 R / 3 R 2.978 $; sin trailing 2.978 $. En la fondeada, el stop a entrada a +2 R sigue siendo lo mejor (sin trailing 3.043 $; 5 R / 3 R 2.765 $). **Se mantiene 3 R / 1 R.**

## Tester AGR periodo completo (13/10/2026)
BUILD H, US100.nocom, 2024-01-01 a 2026-09-24, depósito 10.000, cuota 89 $ (FOMC desactivado por error en ese test): 520 ops, 11 cuotas (979 $), 3 challenges superados, 10 fallos, 23 retiros por 9.948 $, **neto +8.969 $ (~3.300 $/año)**; primera fondeada 08/01/2024, primer retiro 06/02/2024. Trailing 172 modificaciones, 143 stops a entrada.
- **Problema: 107 días con "lote < mínimo"** (cuentas zombi pegadas al suelo), incluido un hueco de 155 días sin operar (26/03–28/08/2026). En real la cuenta se perdería por inactividad. → **BUILD 13/10/2026-I**: si el margen hasta el suelo es menor que el 50 % del riesgo normal (`InpExhaustPct`), la cuenta se da por perdida (aviso "CUENTA AGOTADA", el EA deja de operar; en el tester el simulador compra otro challenge).
- **Peor día 2,99 %** (límite 3 %): 07/02/2025, stop a las 17:00:05 servidor (dato de las 10:00 NY) con 29 puntos de deslizamiento → −298,81 $. Otro caso: 04/06/2025 −285,72 $. Riesgo conocido (~2 de 520 operaciones).

## Segundo tester periodo completo (13/10/2026, aún BUILD H, FOMC desactivado)
Neto +7.185 $ (3 cuotas, 2 superados, 2 fallos, 16 retiros por 7.452 $), pero **sin ninguna operación desde abril de 2025**: una cuenta fondeada quedó zombi justo encima del freno total (327 días "lote < mínimo"). Confirma la necesidad de la BUILD I. Peor día **3,02 %** (07/02/2025, −302,42 $: 1,5 R por deslizamiento en el dato de las 10:00 NY) → en real habría roto el 3 % diario. **BUILD I: riesgo del challenge por defecto 2 % → 1,8 %** (Monte Carlo: neto medio 3.207 $ → ~3.190 $, pasa 46–47 %; con 1,5 R de deslizamiento la pérdida queda en 2,7 %).

## Demo FTMO (desde el 28/09/2026)
- Cuenta demo 1514759483 (FTMO-Demo, "$100k FTMO Free Trial Swing"). EA v0.16 en US100.cash M5, riesgo 0,5 % (≈500 $, ~7 lotes con stop ~70 puntos). PC encendido.
- Operaciones válidas (las del 28/09 fueron pruebas/errores y no cuentan):

| Fecha | Lado | Entrada (servidor) | Stop | Riesgo | Salida | Resultado |
|---|---|---|---|---|---|---|
| 02/10 | Venta 6,97 | 16:40:00 a 30.855,33 | 71,8 pts | 500 $ | SL 16:45 a 30.927,68 (slippage 0,56 pts) | −504,28 $ (−1,0 R) |
| 05/10 | Compra 6,99 | 16:40:01 a 30.917,83 | 70,6 pts | 494 $ | Cierre por hora 22:30 a 31.101,03 | +1.280,57 $ (+2,6 R) |
| 07/10 | Venta 7,06 | 16:40:01 a 30.932,83 | 71,0 pts | 501 $ | SL 17:20 a 31.003,13 (0,69 pts mejor que el stop) | −496,32 $ (−1,0 R) |
| 09/10 | Venta 6,89 | 16:40:01 a 30.889,63 | 72,5 pts | 499 $ | Cierre por hora 22:30 a 30.888,78 | +5,86 $ (+0,01 R) |

- Neto de la demo sin las pruebas (a 09/10): +286 $ (+0,61 R en 4 operaciones; esperado con el backtest ≈ +0,9 R ± 4,6 R). Balance 100.472,58 $ incluidas las pruebas del 28/09. Entrada puntual, lote correcto (0,5 % del balance), slippage < 1 % del stop, comisión 0, cierre por hora correcto.
- Días sin operación: 29/09 (reinicio de Windows Update; "entrada tardia descartada"), 30/09 (filtro de noticias, ya desactivado), 01/10 (**motivo pendiente de comprobar en Expertos**), 06/10 (vela del rango sin cuerpo: 2,6 de 109,2 puntos — correcto), 08/10 (vela sin cuerpo: 1,9 de 77,0 puntos — correcto).
- 09/10 21:55 (hora de España): Jorge cargó por error una AGR antigua en el gráfico de la demo en lugar de la v0.16; con `InpAccountSize` 10000 sobre 100K se dio por "FASE SUPERADA" y se bloqueó sin operar. Hay que volver a poner la v0.16 (mejor la BUILD E).
- 05/10: el EA se reinició a las 07:21 y arrancó solo (inicio automático funcionando).
- Incidencias de configuración ya resueltas: contraseña de inversor ("Read Only" → "[Trade disabled]"); icono del EA gris tras cambiar de cuenta (Permitir Algo Trading + desmarcar desactivar al cambiar de cuenta/perfil).
- Cómo verificar la versión cargada: línea `*** BUILD ... ***` en la pestaña Expertos. En la demo corre BUILD 01/10/2026-D; disponible **BUILD 09/10/2026-E** (instalar después de las 21:30 hora de España, sin posición abierta).
- El calendario de MT5 muestra la hora del servidor (España + 1 h). Prioridad: icono rojo = alto, amarillo = medio, gris = bajo.

## ORB_US100 v0.16 (27/09–09/10/2026)
Archivo: `Claude outputs/ORB_US100_v016.mq5`, BUILD 09/10/2026-E.
- **Cierre antes del FOMC:** 24 fechas 2024–2026 en el código, 5 min antes de las 21:00 servidor; funciona también en el tester. Nunca cierra dentro de los 150 s previos al dato. Desde BUILD D no depende de `InpNewsExit`. **Faltan las fechas de 2027** (añadir antes de enero).
- **Filtro de noticias del calendario:** `InpNewsFilter = false` y `InpNewsExit = false` por defecto. Si se activa: bloquea la entrada solo con noticia USD de alto impacto entre 5 min antes de la apertura y 10 min después de la entrada (16:25–16:50 servidor), e ignora las que contienen "EIA; Crude; Natural Gas; Baker Hughes; Member" (`InpNewsExclude`).
- **Motivo diario en Expertos:** "ORB: hoy no opera: ..." (festivo, sin datos de apertura, vela del rango sin cuerpo con sus puntos, noticia, spread, lote mínimo, tendencia).
- **Entradas tardías:** `InpMaxEntryDelayMin = 5`; además no repite entrada si ya hubo una de este EA ese día (según el historial).
- **BUILD E (09/10/2026):** las funciones de órdenes pendientes ignoran la orden de cierre a mercado que MT5 crea al cerrar → desaparecen los avisos `CTrade::OrderSend: cancel ... [invalid request]` de las 21:30 (eran inofensivos).
- **PF móvil:** desactivado por defecto (`InpPfControl = false`).
- **Comisión en el tester:** `InpCommInTester = false` → en el tester PnL_neto y R ignoran la comisión irreal de FTMO. En demo/real siempre se cuenta.
- **CSV** `ORB_live_v16.csv` / `ORB_backtest_v16.csv` (Common\Files). La AGR escribe `ORB_AGR_live.csv` / `ORB_AGR_backtest.csv` con el mismo formato.
- Script `Claude outputs/analizar_forward.py`: compara el CSV de demo con el backtest de las mismas fechas, operación a operación (coincidencia ≥ 90 %, slippage < 10 % del stop, comisión ~0).
- Frecuencia en el backtest: 628 operaciones en 705 días evaluados (89 % de los días, ~19 al mes). Días sin operación: 26 festivos/cierres anticipados, 51 velas del rango sin cuerpo.

## Versión agresiva ORB_US100_AGR v0.17
Archivo: `Claude outputs/ORB_US100_AGR_v017.mq5` (magic 261017), **BUILD 09/10/2026-H** (H = G + avisos push al móvil con `InpPush` + fechas FOMC y festivos de 2027; preparada para comprar el 1-Step 10K el lunes 12/10; **compilada y verificada en el MT5 de Jorge el 09/10 (línea BUILD H, suelo móvil y Best Day reconstruidos bien desde el historial, aviso push recibido en el móvil)**; valores por defecto: challenge 2 %, trailing 3 R / 1 R, 1 % a +8 %, fondeada 0,75 % con stop a entrada a +2 R). G = F + trailing 3 R / 1 R en el challenge, stop a entrada a +2 R en la fondeada, riesgo al 1 % al llegar a +8 % en el challenge; parámetros `InpTrailChallenge`, `InpTrailActR`, `InpTrailDistR`, `InpTrailStepR`, `InpFundedBreakevenR`, `InpNearTargetPct`, `InpNearTargetRiskPct`). Adaptada a FTMO 1-Step; sigue admitiendo 2-Step. Copia de la BUILD F en el espacio de trabajo de Claude del PC (~/sim/AGR_backup_F.mq5). **Pendiente de compilar y de probar el simulador.** Para instalarla: copiar el contenido en `MQL5\Experts\ORB_US100_AGR_v017.mq5` desde MetaEditor, compilar y comprobar en Expertos la línea BUILD y la línea de inicio "modelo FTMO 1-Step | limite diario 3.0% | suelo ...".

**Modelo de cuenta (`InpModel`: 1 = 1-Step, por defecto; 2 = 2-Step).** `InpStage`: 0 = challenge (o Fase 1 en 2-Step), 1 = Fase 2 (solo 2-Step; con 1-Step el EA no arranca), 2 = fondeada. Riesgo 2 % en challenge y 0,75 % en fondeada (`InpRiskP1Pct`, `InpRiskFundedPct`). `InpAccountSize` obligatorio (10000 para el 10K).

**Reglas 1-Step implementadas en la BUILD F:**
- **Pérdida diaria 3 %** (`InpFirmDaily1StepPct`): el freno diario del EA salta al 2,5 % (límite de la firma − 0,5) y el lote se recorta para que una operación no lo supere.
- **Pérdida máxima 10 % con suelo móvil:** el suelo es (balance máximo − 10 %). El EA reconstruye el máximo desde el historial de operaciones cada día y al arrancar (`RebuildFromHistory`), lo actualiza tras cada cierre (más conservador que FTMO, que lo mide al final del día) y lo reinicia tras un retiro. Freno total al 9,5 % desde ese máximo.
- **Best Day Rule (50 %):** el EA lleva el resultado de cada día. Al llegar al +10 % solo da el challenge por superado si el mejor día ≤ 50 % de la suma de los días positivos; si no, avisa una vez y sigue operando con el riesgo normal hasta cumplirla.
- **Tras el objetivo:** riesgo 0,25 % (`InpRiskAfterTargetPct`) en lugar de lote mínimo; en real se bloquea con el mensaje "CHALLENGE 1-STEP SUPERADO".
- **Simulador (tester):** en 1-Step pasa directo a fondeada (sin Fase 2 ni reembolso), retiros cada 14 días al 90 % y solo si se cumple la Best Day Rule; tras cada retiro reinicia base, máximo y estadísticas diarias. `InpSimFee` = coste del challenge en $ (~93 para el 1-Step 10K a confirmar).

**Comunes a ambos modelos:**
- **Colchón:** el lote se recorta para que ninguna operación deje la cuenta a menos del 0,5 % del límite total o diario de la firma.
- **Cierre antes del FOMC** independiente de `InpNewsExit` (corregido en BUILD E).
- `InpMaxNotionalX` = 20 (al 2 % la exposición mediana es 8,5 veces la cuenta; FTMO da 1:50 en índices Standard).
- Modo 2-Step (`InpModel` = 2): límites 5 % diario / 10 % estático, objetivos +10 % / +5 %, 4 días mínimos, reembolso en el primer retiro al 80 %.
- La lógica propia de la AGR (modelos, colchón, suelo móvil, Best Day, objetivo) **no se ha probado en la demo**: hay que verificarla en el tester (simulador) antes del challenge, o tratar el primer challenge 10K como su prueba.
- Al 2 %, 5 pérdidas seguidas = −10 %; con el suelo móvil del 1-Step, también −10 % desde el máximo. El backtest tuvo rachas de hasta 20. Por eso se cuenta con recompras (mediana ~5 cuotas, p90 ~9).
- Copia de la BUILD E en el espacio de trabajo de Claude (no en la carpeta de Jorge).

**Simulación con las 628 operaciones reales (bootstrap por bloques de 20, 10K, recompra al fallar, 12 meses):**

| Configuración (challenge / fondeada) | 1.er retiro ≤ 3 meses | ≤ 6 meses | Neto 6 meses (mediana) | Neto 12 meses (media) | P(pérdida 12 m) | Cuotas (mediana / p90) |
|---|---|---|---|---|---|---|
| 2-Step 0,5 % / 0,5 % | 10 % | 40 % | −104 $ | 1.008 $ | 26 % | 1 / 2 |
| 2-Step 2 % / 0,75 % | 57 % | 88 % | 823 $ | 2.576 $ | 8 % | 5 / 9 |
| 2-Step 3 % / 0,75 % | 67 % | 93 % | 911 $ | 2.673 $ | 8 % | 6 / 12 |
| **1-Step 2 % / 0,75 %** | **73 %** | – | – | **~3.240 $** | **4 %** | – |

- Con la mitad del edge (2-Step 2 % / 0,75 %) → neto medio 1.233 $, P(pérdida) 27 %. Sin edge: ~0 $ y ~12 cuotas quemadas.
- Por tamaño (2-Step 2 % / 0,75 %, 12 meses, neto medio): 10K 2.687 $ · 25K 6.601 $ · 50K 13.854 $ · 100K 28.341 $. Con 1.500 € de bankroll: empezar con 10K y escalar con los retiros.

## Símbolo sin comisión para el tester (27/09/2026)
Script `Claude outputs/CrearSimboloSinComision.mq5` (MQL5\Scripts): crea **US100.nocom**, copia de US100.cash (velas M1 y ticks reales 2023-12 a 2026-09-27) sin la comisión irreal del servidor demo de FTMO. Permite backtests con depósito realista (10.000 / 100.000) y frenos activos. Para fechas posteriores, volver a ejecutarlo con otra fecha "Hasta".
- Con depósito 10.000 hay que poner "Tamano nominal cuenta" = 10000 (o 0). Si se deja en 100000, el freno total salta al arrancar o no hay margen para los lotes.
- US100.nocom es solo para el tester: en demo/real el EA va en US100.cash.

## Backtest ORB_US100 v0.16 (27/09/2026)
US100.cash, datos de FTMO, M5, ticks reales, 2024-01-02 a 2026-09-24, riesgo 0,5 % sobre 100K nominal, depósito 1.000 M, frenos al 100 %, comisión del tester ignorada (resultados en bruto, recalculados desde la lista de operaciones).

**Pasada 2 (PF móvil desactivado) — la válida:**

| | Operaciones | Profit factor | Neto (% de 100K) | Máx. drawdown | Racha máx. de pérdidas |
|---|---|---|---|---|---|
| **Total** | 628 | **1,33** | **+72,0 %** | 17,4 % | 20 |
| 2024 | 231 | 1,55 | +42,9 % | 7,0 % | – |
| 2025 | 227 | 1,14 | +11,2 % | **17,4 %** | – |
| 2026 | 170 | 1,31 | +18,0 % | 10,6 % | – |

- R medio +0,23 por operación, desviación 2,3 R, 31 % de aciertos. 422 salidas por stop, 206 por cierre del EA.
- Stop medio = 0,23 % del precio (p10 0,17 %, p90 0,37 %). 1 lote de US100.cash = 1 $ por punto.
- 11 cierres antes del FOMC. La salida por FOMC mejora ligeramente frente a la v0.15.
- Comisión de equilibrio: ~6 $ por lote y lado. La real es 0 (confirmado 28/09/2026).
- El informe del tester muestra 628 operaciones perdedoras por la comisión irreal (~2.200 $ por lote y lado, 26,4 M$ en total); en bruto son +72.038 $.

**Pasada 1 (PF móvil activado):** el EA se detuvo el 25/10/2024 tras 189 operaciones, con PF móvil de 0,85, en un año que cerró con PF 1,55. En simulación con el edge real, una ventana de 60 operaciones cae por debajo de 0,9 en el 97 % de las trayectorias de 450 operaciones; ninguna combinación de ventana y umbral probada separa bien un sistema con edge de uno sin edge.

## Estudio multicuenta (27/09/2026)
Documento completo: https://claude.ai/artifact/NSGVD4ZdbistyUEU6eUZRq

Monte Carlo calibrado con el ORB, FTMO 2-Step 100K, riesgo igual en todas las fases. Por cuenta 100K en 24 meses: 0,3 % → 11.000 $ · **0,5 % → 19.700 $** · 1 % → 14.800 $. (La versión agresiva por fases lo supera: ver arriba.)

Conclusiones:
- Varias cuentas con el mismo EA se mueven juntas: diversifican riesgo de impago de la firma, no de mercado.
- Hedging entre cuentas/firmas: prohibido y detectable. Descartado.
- Firmas: FTMO principal (hasta 400K por trader, sumando todas las cuentas incluidos challenges). FundingPips segunda (EA propio con código fuente). FundedNext casi descartada (EAs solo < 50K).
- FTMO 2-Step: 10K €89, 25K €250, 50K €345, 100K €540, 200K €1.080. Apalancamiento en índices 1:50 (cuenta Standard).
- Fiscalidad: rendimientos de actividad económica (036, IAE 831.9, RETA, modelo 130, modelo 349 + ROI por FTMO en la UE). Cuotas de challenges deducibles.

## Validación v0.15 con datos de FTMO (referencia)
628 operaciones, PF 1,30, +65,3 %, máx. DD 11,8 %, racha 20. 2024 PF 1,52 · 2025 1,09 (DD 16 %) · 2026 1,29. MetaQuotes limpio: 535 ops, PF 1,27.

## Historial de estrategias descartadas
- VWAP Mean Reversion: profit factor 0,83–1,01.
- ORB con stop en el extremo del rango: profit factor 1,05.
- ORB 5 min / 10 % ATR (limpio): ~1,17.
- ORB 15 min / 20 % ATR (limpio): 1,20, pero cae a 1,09 en 2026.
- Optimización: la zona estable está en 10–15 minutos de rango y un stop del 10–20 % del ATR. Fuera de muestra (2026), la mejor combinación es 10 min / 15 %.
- Regla de PF móvil (60 ops, < 1,0 reduce / < 0,9 para): descartada el 27/09/2026.
- Filtro de noticias USD de alto impacto del calendario MT5 (±30 min de la entrada + salida antes de noticia): desactivado el 30/09/2026.
- Anteriores (abril–julio): NNFX, Donchian, MR índices, Asian breakout, PropFirmSniper → ver `claude/01-historial-decisiones.md` y `claude/07-investigacion-previa-en-pc.md`.

## Aprendizajes del tester y de MT5
- El tester conserva los valores de los parámetros de la prueba anterior. Hay que comprobar siempre los valores del informe. Al instalar un build con parámetros nuevos o con valores por defecto cambiados, revisar la pestaña de parámetros del EA en el gráfico (MT5 puede conservar los valores anteriores).
- El tester muestra el comentario del parámetro, no el nombre de la variable.
- Tras compilar un EA nuevo, hay que elegirlo en el desplegable y refrescar la lista si el tester estaba abierto.
- MT5 compila la copia de `MQL5\Experts`, no la de la carpeta del proyecto: pegar el código nuevo desde MetaEditor (Navegador > Experts) y comprobar la línea BUILD en Expertos.
- Los parámetros de texto se cortan a 255 caracteres. Por eso los festivos van dentro del código.
- Al cambiar de servidor, el símbolo vuelve a EURUSD. El EA se niega a arrancar si el símbolo no es el Nasdaq.
- El tester de la cuenta demo de FTMO cobra una comisión irreal en US100.cash → usar US100.nocom.
- El calendario económico de MT5 no funciona en el tester (el filtro de noticias nunca estuvo en el backtest).
- "Read Only" en el título de MT5 = conectado con la contraseña de inversor → todas las órdenes salen "[Trade disabled]".
- Icono del EA (gorro) gris = ese EA no tiene permiso para operar aunque Algo Trading esté activo. Al cambiar de cuenta MT5 puede desactivarlo (opción en Herramientas > Opciones > Asesores Expertos).
- Cambiar de cuenta o recompilar reinicia el EA (OnInit): por eso hacía falta el bloqueo de entradas tardías.
- "balance management has been disabled - demo account" en el Diario es informativo (no hay depósitos/retiros desde el terminal en demo).
- Al cerrar una posición, MT5 crea un instante una orden de cierre a mercado; el EA la confundía con una pendiente (aviso "cancel ... [invalid request]"). Corregido en BUILD E.

## Cambio de riesgo en el challenge (23/10/2026)
Jorge baja el riesgo por operación del challenge de 1,8 % a **1 %** (`InpRiskP1Pct`, "% de riesgo por trade en Fase 1"). Monte Carlo 12 meses (4.000 trayectorias) desde el estado actual (10.137 $, mejor día 429,91 de 850,28): con 1 % la cuenta actual pasa el 66 % de las veces (frente al 55 %) pero tarda una mediana de 16 operaciones (frente a 6); neto medio a 12 meses 2.727 $ (frente a 3.232 $), peor 10 % 563 $ (frente a 1.059 $), primer retiro ≤ 3 meses 56 % (frente a 79 %), P(pérdida) 4 % (frente a 2 %), cuotas medias 3,1 (frente a 4,3). Con 1 % la regla "bajar al 1 % a +8 %" deja de tener efecto. Al objetivo faltan ~8,6 R de 100 $. ⚠️ Nota 25/10: el 66 % de este párrafo queda sustituido por **~52 %** (histórico 2018-2026); ver sección ⭐.

## Siguiente paso (revisado 23/10/2026)
Hecho: AGR BUILD I compilada y en el challenge desde el 13/10; tester 2025 y 2024-26; demo terminada; regla de las 8 cuotas aceptada; dashboard y Tracker en marcha.

**Ahora (octubre-noviembre)**
1. Coste del challenge confirmado: 79 € (23/10).
2. 26-30/10: Europa en horario de invierno y EE. UU. no → entrada a las 14:40 y cierre a las 20:30 hora de España. 28/10 FOMC: cierre a las 18:55 hora de España si hay posición.
3. PC encendido 24/7 (decisión de Jorge 23/10); pantalla apagada y sin suspensión. El equipo no tiene soporte de Windows Update (no hay reinicios por actualizaciones).
4. Pasar a Claude las operaciones cada pocos días para el dashboard y el estado del proyecto.

**Al pasar el challenge**
5. **Claude debe recordárselo a Jorge al pasar a fondeada.** Cuenta fondeada nueva: EA con `InpStage` 2 (fase de esta cuenta), `InpRiskFundedPct` 0,75 (o 1,0 si se decide). Primer retiro a partir del día 14 y luego a demanda.
6. **Claude debe recordárselo a Jorge cuando llegue el primer retiro.** Antes del primer retiro: consulta con gestoría (IRPF como actividad económica, alta en RETA o no con ingresos < SMI, modelo 036/349/130) y compatibilidad con el paro si no renuevan el contrato en diciembre.

**Más adelante**
8. Escalar con los retiros: challenges más grandes (25K-100K) sin pasar de 400K en total en FTMO. Confirmar si el plan de escalado (+25 % cada 4 meses) aplica al 1-Step.
9. Más adelante (Jorge, 23/10): repetir el tester 2024-26 con la BUILD I y `InpFomcClose` en true para ver el efecto de "cuenta agotada".
10. Regla fija: si se compra la cuota n.º 8 con el neto (retiros − cuotas) negativo, parar y revisar.

## Proyección 400K simultáneos (23/10/2026)
MC bloques 20, 228 trades/año, mismas operaciones en todas las cuentas (100% correladas), fondeada 0,75%, split 90%, recompra al suspender.
| Escenario | Neto medio | Mediana | p10 | p90 | P(pérdida) | Cuotas año (mediana / p90) | Inversión inicial |
|---|---|---|---|---|---|---|---|
| 1×10K, 1% | 2.694 $ | 2.551 | 486 | 5.071 | 4% | 267 / 445 | 89 |
| 4×100K, 1% | 111.665 $ | 105.656 | 25.484 | 205.344 | 3% | 6.948 / 11.580 | 2.316 |
| 1×10K, 1,8% | 3.219 $ | 3.109 | 1.056 | 5.510 | 2% | 356 / 712 | 89 |
| 4×100K, 1,8% | 134.266 $ | 129.379 | 50.155 | 223.198 | 1% | 9.264 / 18.528 | 2.316 |
2×200K ≈ igual que 4×100K. Mediana 5-6 meses del año sin cobrar. Riesgos: T&C 7.5 (Risk per Trade Idea, 400K con misma idea), correlación total, capital de recompras > bankroll, fiscalidad alta (IRPF tramo alto + RETA obligatoria). Pre-impuestos y sin slippage extra.

## Otras firmas compatibles con el EA (investigación 23/10/2026, fuentes de terceros ago–oct 2026, verificar en web oficial)
- Encajan: E8 Markets (EA de estrategia propia en One/Pro/Signature forex, MT5, NAS100; noticias libres salvo E8 One fondeada ±5 min), FundingPips (EA propio con prueba de autoría; fondeada: beneficios ±5 min de noticias restringidos; 1-Step disponible), The5ers (EA con código propio, SL visible; sin copy trading), Atlas Funded (EA ok, mínimo 3 min por trade; fondeada ±5 min noticias puede quitar beneficio).
- Problemáticas/descartadas: FundedNext (EA solo < 50K, add-on de pago, ≥50K solo manual), Alpha Capital (solo EAs de gestión, no automáticos), Blueberry (prohíbe EAs totalmente autónomos y noticias ±2 min), FXIFY (EA con preaprobación, solo evaluaciones).
- Choques del EA a revisar: hora servidor (EA asume NY+7), nombre símbolo (US100.cash vs NAS100/USTEC), trade abierto durante datos 10:00 NY y cierre FOMC 13:55 NY (borde de ventana de 5 min).
