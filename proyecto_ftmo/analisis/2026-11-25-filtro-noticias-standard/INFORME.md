# Regla de noticias de FTMO Standard (fondeada) en v022 y v004 · 25-11-2026

Solo análisis. No he tocado ningún EA, ni `MT5_FTMO_10K_A/B/C`, ni la cuenta real. No he usado el Strategy Tester ni ninguna herramienta trade_*.

## 1. Resumen

1. **La lista de FTMO es mucho más corta de lo que suponía el encargo.** Para nuestros símbolos solo cuentan, y solo en **US100 y XAUUSD**: tipos de la Fed y comunicado, actas del FOMC, NFP (con paro y salarios), IPC y el **avance** del PIB. IPP, ventas minoristas, PCE, ISM, JOLTS, confianza, Michigan y peticiones **no** están.
2. **GER40, UK100 y JP225 no aparecen como afectados.** BCE y BoE solo restringen pares de divisas con EUR o GBP. No hay ningún evento de JPY.
3. **Oro: aquí está el riesgo.** Entra a las 8:30:00 de Nueva York, el segundo exacto del dato. 14 de 277 operaciones (5,1 %; 1,6 al año) entran dentro de la ventana. No abrirlas **no cuesta nada**: su R media es −0,20.
4. **US100: 1 de 1.633 operaciones** (21-08-2019, un SL a las 21:00 en las actas). El FOMC ya lo cubre el cierre de las 20:55.
5. **Recomendación:** oro, no abrir en IPC ni en avance del PIB (además del NFP). US100, dejar `InpFomcClose` y, en días de actas, cerrar a las 20:57 **solo si el stop está a menos de 1,5 R**. Todo solo en la fondeada.

## 2. Fuente de la lista

- [FAQ «Can I trade news?»](https://ftmo.com/en/faq/can-i-trade-news/), leída hoy.
- [Calendario de FTMO](https://ftmo.com/en/calendar/), 5 semanas (26-10 → 25-11-2026, última parcial). Las etiquetas «Restricted event» de USD dicen literalmente «USD + US Indices + XAUUSD + DXY»; las de BCE, BoE e IPC británico dicen solo «EUR» o «GBP».
- En esas semanas tenían etiqueta: FOMC 28-10, avance del PIB 29-10, NFP 6-11, IPC 10-11 y actas 18-11. Hoy 25-11 **no** la tenían el PIB preliminar, el PCE, los bienes duraderos ni las peticiones.
- FTMO puede cambiar la lista. La semana del 7-12 el calendario de FTMO aún no tenía datos.

## 3. Calendario histórico 2018-2026 (`datos/eventos.csv`)

Fuente: calendario económico de MT5 (terminal del laboratorio), descargado entero. Comprobaciones:
- NFP 106/106, IPC 106/106 y FOMC 70/70 coinciden en fecha con `eventos_v9.csv` del yes-lab. MT5 añade las dos reuniones de urgencia (3 y 15-3-2020), que no se pueden evitar por adelantado.
- Horas: 105 de 106 NFP a las 8:30 NY, 106 de 106 IPC a las 8:30, 72 de 72 actas a las 14:00.

Lo que falta o es aproximado:
- El «avance» del PIB es la primera publicación de cada trimestre (36).
- Un NFP, un IPP y una venta minorista, y dos PCE, salen a las 7:30 NY en MT5 (hora dudosa).
- BoJ no tiene hora fija: MT5 guarda la hora real, que no se conoce de antemano.
- IPC británico: en MT5 falta octubre-noviembre de 2026. Una actas (31-12-2025) tiene fecha poco habitual pero así está en la fuente.
- La lista es la de **hoy** aplicada hacia atrás.

## 4. Método

Motor M1 propio con las reglas de los EAs (`analisis.py`). Gestión de fondeada: US100 con BE +2 R, sin trailing, 1,5 % (0,375 % las forzadas por el tope de 21 días), cierre FOMC a las 20:55; V2 al 0,5 %, oro sin NFP. Costes: US100, horquilla del M1; V2, horquilla FTMO medida + 0,03 R. Años: US100 7,8 (Dukascopy hasta 2021-08, FTMO después); V2 8,5-8,7.

Validación frente a lo ya validado:

| | Comunes | Mismo lado | Corr. R | Salida a ±2 min |
|---|---|---|---|---|
| UK100 vs tester v004 | 174 de 174 | 100 % | 1,000 | 100 % |
| JP225 vs tester v004 | 159 de 159 | 100 % | 1,000 | 100 % |
| XAUUSD vs tester v004 (ticks FTMO) | 106 de 109 | 100 % | 0,994 | 88,7 % |
| GER40 vs tester v004 (ticks FTMO) | 125 de 134 | 100 % | 0,976 | 95,2 % |
| US100 vs tester v022 | 962 de 967 | 99,4 % | 0,831 | 72,2 % |

En US100 la R no tiene por qué coincidir: el tester corrió con el trailing del reto y aquí uso la gestión de fondeada. **No hay test de MT5 de la gestión de fondeada con el que cruzarla.**

Ventana: la ejecución cae en [evento −2 min, evento +2 min). Con M1 la hora es exacta al minuto.

## 5. Resultado con la lista oficial de FTMO (la que cuenta)

Coste positivo = R que se pierde; negativo = R que se gana. «% cuenta» = R/año × riesgo.

| | US100 | XAUUSD | GER40 | UK100 | JP225 |
|---|---|---|---|---|---|
| Ops (al año) | 1.633 (209) | 277 (32) | 253 (29) | 262 (30) | 249 (29) |
| R neta/op · R/año | +0,184 · +38,4 | +0,132 · +4,2 | +0,169 · +4,9 | −0,094 · −2,8 | +0,186 · +5,5 |
| **Ops afectadas** | **1 (0,06 %)** | **14 (5,1 %)** | 0 | 0 | 0 |
| % de días de bolsa afectados | 0,05 % | 0,6 % | 0 | 0 | 0 |
| Entradas / salidas dentro | 0 / 1 | 14 / 11 | 0 | 0 | 0 |
| R media afectadas / resto | −1,00 / +0,185 | −0,20 / +0,150 | — | — | — |
| **(a) No abrir si hay evento antes del cierre:** quita | 102 | 14 | 0 | 0 | 0 |
| coste R/op · R/año · % cuenta | −0,008 · −1,61 · −2,4 % | −0,010 · −0,33 · −0,2 % | 0 | 0 | 0 |
| **(b) Cerrar 3 min antes y no abrir:** no abre / cierra | 0 / 14 | 14 / 0 | 0 | 0 | 0 |
| coste R/op · R/año · % cuenta | +0,004 · +0,93 · +1,4 % | −0,010 · −0,33 · −0,2 % | 0 | 0 | 0 |
| ejecuciones dentro que quedan | 0 | 0 | — | — | — |
| **(c) Solo no abrir en la ventana:** no abre | 0 | 14 | 0 | 0 | 0 |
| coste R/op · R/año | 0 · 0 | −0,010 · −0,33 | 0 | 0 | 0 |
| **SL/TP/BE que caen dentro igualmente** | **1 (SL)** = 0,13/año | 0 | 0 | 0 | 0 |

Cómo leerlo:
- La regla (a) del US100 «gana» 1,6 R/año porque los 102 días FOMC y actas fueron flojos (R media −0,11). Desde 2022 **cuesta** 0,87 R/año. Es ruido: no la pondría por rendimiento.
- El coste histórico de (b) en las actas sale de 14 operaciones (diferencia +0,62 R por cierre, t 1,63). Cerrar a las 20:57 un día **cualquiera** cuesta +0,167 R (442 casos, t 2,72), así que lo esperable son unos 0,3 R/año.
- Las tres reglas son la misma en el oro: ningún evento cae entre las 8:32 y las 13:25 salvo el de la propia entrada.

### Oro
- Las 14: 11 de IPC y 3 de avance del PIB. 11 de las 14 **salieron también** dentro de la ventana.
- Con **ticks FTMO** (tester v004, 2023-09 → 2026-11) son 6: 5 IPC y 1 PIB. Las **seis** perdieron, en 1 a 5 segundos, con R media −1,29 por deslizamiento (hasta −1,73). Evitarlas habría sumado +7,7 R.
- El NFP ya lo filtra la v004 en todas las fases.

### US100 en las actas (8 al año, 14:00 NY = 21:00 servidor)
- Posiciones aún abiertas a las 20:57: 14 en 7,8 años (1,8 al año). 1 SL dentro de la ventana (7 %, con un intervalo muy ancho por ser 1 de 14).
- Movimiento máximo 20:58-21:02 en 69 actas, en R: mediana 0,52; p90 0,88; p95 1,01; máximo 2,23.

| Cerrar a las 20:57 si el stop está a menos de… | Cierres | Coste R/año (muestra) |
|---|---|---|
| 1 R | 2 | −0,20 |
| **1,5 R** | **7** | **+0,47** (esperable ≈ +0,15 por el placebo) |
| 2 R | 9 | +0,39 |
| Siempre | 14 | +1,11 sin ponderar (+0,93 contando las forzadas a 0,25) |

El umbral de 1,5 R sale del movimiento de las 69 actas, no de optimizar esas 14 operaciones. Aun así es una comprobación a posteriori. Con 1,5 R queda un riesgo residual: en al menos una de las 69 actas el movimiento pasó de 2 R.

### FOMC (`InpFomcClose`, ya puesto)
52 operaciones en días FOMC. Con el cierre, R −0,128; sin él, −0,204: el cierre **no cuesta** (t −0,44). Sin él habría **6 ejecuciones dentro** (5 SL y 1 BE). Con él, 0. Imprescindible en la fondeada. La lista de fechas del EA llega a 2027.

## 6. Sensibilidad: la lista larga del encargo (por si FTMO la ampliara)

| | US100 | XAUUSD | GER40 | UK100 | JP225 |
|---|---|---|---|---|---|
| Afectadas | 22 (1,3 %) | 89 (32 %) | 0 | 0 | 0 |
| R media afectadas / resto | −0,98 / +0,20 | +0,03 / +0,18 | — | — | — |
| (a) coste R/año | **+19,4** | +3,6 | +0,4 | −0,8 | −1,1 |
| (b) coste R/año | **+15,6** | +2,2 | +0,3 | −0,6 | 0 |
| (c) coste R/año | 0 | +0,8 | 0 | 0 | 0 |
| (c) infracciones que quedan | 22 (2,8/año) | 4 (0,5/año) | 0 | 0 | 0 |

Con la lista larga, (a) o (b) se llevarían el 40-50 % de la R del US100 (los datos de las 10:00 NY caen 20 min después de la entrada) y el US100 dejaría de merecer la pena en Standard. **No hay que meter un filtro de «alto impacto» genérico**: ni `InpNewsFilter` ni `InpNewsExit`, que usan la importancia de MT5 y no la lista de FTMO.

## 7. Recomendación para v022 / v004 (solo fondeada Standard)

1. **v004 XAUUSD (obligatorio):** no abrir si hay IPC o avance del PIB a las 8:30 NY, además del NFP ya puesto. Lista de fechas en el código como la del NFP. Bloquear de −2 min 30 s a +2 min 30 s basta y sobra: el EA solo intenta entrar entre las 8:30 y las 8:32. Coste: ninguno (−0,33 R/año, es decir, gana).
2. **v022 US100 FOMC:** `InpFomcClose = true`, como está. El EA cierra entre las 20:55:00 y las 20:57:30 y, si no lo logra, aguanta: correcto para FTMO.
3. **v022 US100 actas (recomendado):** lista de fechas de actas; entre las 20:57:00 y las 20:57:30 cerrar si la distancia del precio al stop es < 1,5 R. Coste esperable 0,15-0,5 R/año (0,2-0,7 % de la cuenta). Alternativa más simple: cerrar siempre, 0,3-1,1 R/año (0,5-1,7 %). Sin hacer nada: 0,13 infracciones al año por cuenta, y las 3 cuentas a la vez, porque hacen la misma operación.
4. **Otros cierres:** el freno diario (3 % de la v004, 4,5 % de la v022) y el corte total también son ejecuciones a mercado. Ningún cierre del EA debería enviarse dentro de la ventana en los símbolos afectados.
5. **GER40, UK100 y JP225:** ningún cambio.
6. **Operativa:** mirar el calendario de FTMO cada lunes y, si la lista cambia, repetir esto con la columna `ftmo` de `datos/eventos.csv`. Un evento de la Fed no programado no se puede evitar.
7. **Antes de fondear:** pedir a FTMO por escrito que BCE, BoE y BoJ no afectan a GER40.cash, UK100.cash y JP225.cash. La tabla es clara, pero un error cuesta la cuenta.

## 8. Límites

- 14 operaciones en el oro y 1 en el US100: las frecuencias son inciertas.
- Las salidas tienen precisión de un minuto. En el borde de ±2 min puede cambiar alguna.
- UK100 sale negativo en 2018-26 (−0,094 R/op neta; el preregistro daba −0,067). No es por las noticias, pero queda dicho.

## Ficheros
`calendario.py` + `calendario_salida.txt`, `analisis.py` + `salida.txt`, `actas_us100.py` + `actas_salida.txt`, `resumen.csv`, `ops_marcadas.csv` (cada operación: entrada, salida, tipo, evento y resultado con cada regla), `datos/eventos.csv`.

## Corrección (25-11-2026, noche)
El calendario de MT5 tiene mal tres actas (2023-11-22, 2024-11-27, 2025-12-31; las buenas, según la Fed: 2023-11-21, 2024-11-26, 2025-12-30) y un avance del PIB (2024-03-28; el bueno es 2024-01-25). Dos de las 14 operaciones abiertas en actas no lo eran: sin ellas la regla de 1,5 R cuesta +0,05 R/año en la muestra. La recomendación no cambia. Ver black_friday_ea\v023_v005\RESULTADOS.md.
