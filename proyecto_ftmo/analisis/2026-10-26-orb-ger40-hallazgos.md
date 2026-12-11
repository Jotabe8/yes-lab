# ORB GER40: hallazgos para revisar (26/10/2026)

Documento autocontenido para discutir con otra persona o IA. Autor: Jorge con Claude. Las cifras salen de simulaciones en Python con datos M1. No es asesoramiento financiero.

## Contexto
- El sistema principal es un ORB en el US100 (Nasdaq 100 CFD, FTMO), EA de MT5 "ORB_US100_AGR_v018". Gana +0,07 R/op en el reto y +0,15 R/op en la fondeada, netos, 2018-2026, unas 208 operaciones al año.
- Se buscaba un segundo sistema descorrelacionado para cuentas de prop firm (FTMO 2-Step Swing 100K, cuota 540 €). El candidato principal fue el mismo ORB aplicado al GER40 (DAX 40), EA "ORB_GER40_v100".
- Objetivo de la revisión: ¿hay algo que se nos escape, o el GER40 debe quedar descartado?

## Reglas del sistema (iguales que en el US100)
- Rango de los 10 primeros minutos desde la apertura de Xetra (09:00 hora de Fráncfort).
- Dirección = la de la vela del rango (cierre − apertura); no opera si el cuerpo < 10 % del rango.
- Entrada a mercado al cerrar el rango (09:10). Una operación al día como máximo.
- Stop = 15 % del ATR diario (14) del día anterior. Tamaño = riesgo % / distancia del stop.
- Reto: trailing que se activa a +3 R y sigue a 1 R. Fondeada: sin trailing, stop a entrada a +2 R.
- Cierre a las 17:25 hora de Fráncfort. Sin filtro de volatilidad.

## Datos y costes
- 2018-01 → 2022-01: Dukascopy (DEU.IDX/EUR, M1, spread real de la barra). 2022-01 → 2026-10: M1 del servidor de FTMO (GER40.cash, spread real).
- 1.956 operaciones. Coste = spread real en la entrada y la salida + 0,05 R de deslizamiento por operación.
- Spread FTMO del GER40 a las 09:10: 0,6-1,5 puntos según el año; el de Dukascopy 2018-21, 1,0-1,4 (ratio ≈ 1).
- Paridad: el simulador coincide con el backtest MT5 real ticks en dirección el 99,7 % de los días (corr R 0,885, periodo 2021-12 → 2026-05).

## Hallazgo 1: el edge depende del periodo
| Periodo | Fuente | R/op neto | PF |
|---|---|---|---|
| 2018-2021 | Dukascopy | −0,044 | 0,94 |
| 2022-2026 | FTMO | +0,046 | 1,06 |
| **2018-2026 unido** | ambas | **−0,004** | **0,99** |

Por año (neto, config del reto): 2018 −0,067 · 2019 −0,047 · 2020 −0,024 · 2021 −0,109 · 2022 −0,030 · 2023 +0,018 · 2024 +0,006 · 2025 +0,085 · 2026 +0,164.
Lo positivo se concentra en 2025-26. El primer estudio (solo 2021-12 → 2026-05) daba +0,074 R/op bruto y parecía un sistema débil pero válido; la prueba fuera de muestra 2018-21 lo contradice.

Rejilla de robustez (72 combinaciones: rango 5/10/15/30 min × cuerpo 0/10/30 % × stop 10/15/20 % ATR × trailing sí/no): 48/72 positivas en 2018-21 y 49/72 en 2022-26, con mediana +0,01-0,02 R/op. Es decir: ligeramente por encima de cero en bruto, que los costes se comen.

## Hallazgo 2: ni el stop más ancho ni otro trailing lo arreglan
Rejilla de 342 combinaciones: stop k × 15 % ATR (k = 1 / 1,25 / 1,5 / 2 / 2,5 / 3), trailing con activación 2-6 R y distancia 0,5-2 R o sin trailing, stop a entrada a 0 / 1 / 2 R. Selección 2018-22, validación 2023-26.

| Stop (k) | Aciertos | R/op sin trailing | R/op 3R/1R | 3R/1R 2018-22 | 3R/1R 2023-26 | Peor DD (R) |
|---|---|---|---|---|---|---|
| 1 (actual) | 25-29 % | +0,007 | −0,002 | −0,050 | +0,066 | 68-75 |
| 1,25 | 29-31 % | −0,022 | −0,016 | −0,049 | +0,030 | 77-93 |
| 1,5 | 34-35 % | −0,004 | +0,005 | −0,012 | +0,027 | 65-76 |
| 2 | 41 % | +0,015 | +0,016 | +0,027 | +0,001 | 61-65 |
| 3 | 46 % | +0,006 | +0,010 | +0,014 | +0,006 | 54 |

- Todas las combinaciones quedan entre −0,03 y +0,03 R/op.
- Con k ≥ 1,25, ninguna mejora a la actual en los dos periodos a la vez.
- Ampliar el stop sube el acierto (29 % → 41 % con k = 2) pero no el beneficio: con el mismo % de riesgo se abren menos contratos.

## Hallazgo 3: en una cuenta FTMO "da dinero", pero casi todo es la estructura de la cuota
Monte Carlo: FTMO 2-Step Swing 100K, cuota 540 €, reto al 2 % y fondeada al 1,5 %, retiro del 80 % cada 10 días hábiles, recompra ilimitada al perder la cuenta, 10.000 años con bloques de 20 días de la serie 2018-26.

| Config | Neto medio/año | P10 | Años > 0 | Cuotas/año |
|---|---|---|---|---|
| GER40 actual | +11.066 € | −6.503 € | 68 % | 11 |
| **Control: misma serie con media 0 tras costes** | **+10.137 €** | −6.779 € | 66 % | 11 |
| GER40 con 0,05 R más de deslizamiento | +6.530 € | −7.560 € | 57 % | 12 |
| GER40 con 0,10 R más de deslizamiento | +2.818 € | −8.640 € | 45 % | 13 |
| Stop ×2 al 4 % / 3 % (mismo tamaño de posición) | +17.189 € | −8.028 € | 76 % | 16 |
| Control del anterior sin edge | +14.399 € | −8.948 € | 72 % | 16 |
| Referencia: ORB US100 v018, misma cuenta | +24.438 € | −1.996 € | 87 % | 8 |

Lectura: un sistema sin edge ya "gana" ~10.000 €/año en este simulador porque la pérdida queda limitada a la cuota y las rachas buenas se cobran (convexidad). El GER40 aporta ~+900 €/año sobre ese control, que es ruido, y desaparece con un poco más de coste.
(Una simulación anterior del 25/10 con la serie de trailing en las dos fases daba +7.870 € frente a +8.285 € del control: la misma conclusión.)

## Hallazgo 4: compartir cuenta con el US100 resta
- Correlación diaria con el US100: 0,017 (mensual 0,05). Diversificaría si tuviera edge.
- Con apalancamiento 1:15 (cuenta Swing) los dos EA abiertos a la vez superan el margen; hay que limitar el US100 a ~7,5× de nocional, que le cuesta ~3.300 €/año. Cartera US100 + GER40 en la misma cuenta: +20.790 €/año frente a +21.190 € del control sin edge.

## Conclusión actual
- El GER40 no se usa como segundo sistema. Queda, como mucho, en demo/forward para comprobar si lo de 2025-26 se mantiene.
- Solo tendría sentido cuando el US100 llegue al tope de FTMO (400.000 $ fondeados por estrategia), y con datos de forward que lo respalden.

## Preguntas abiertas para la revisión
1. ¿Hay alguna razón estructural (cambio de horario, liquidez, sesión de Xetra, participantes) para que el ORB del DAX funcione desde 2025 y no antes?
2. ¿Es razonable empalmar Dukascopy (2018-21) con FTMO (2022-26) para este test, o puede haber un sesgo de datos que explique la diferencia?
3. ¿Habría una variante con fundamento previo (no buscada en los datos) que merezca probarse, por ejemplo otra hora de apertura (08:00 premarket, 15:30 apertura de NY sobre el DAX)?
4. ¿Es correcto tratar el control "sin edge" como la vara de medir en un simulador de prop firm, o hay un sesgo en el simulador que infle ambos?
