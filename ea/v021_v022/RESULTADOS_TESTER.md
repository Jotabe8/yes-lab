# Tester del laboratorio: v022 (US100) y v004 (V2), 19-11-2026

Todo se hizo en el MT5 de laboratorio (`C:\MT5_Lab`, MetaQuotes-Demo, build 6320, MCP 127.0.0.1:22356).
No toqué MT5_FTMO_10K_A/B/C ni el terminal de la cuenta real. No envié órdenes (ninguna herramienta trade_*).
No copié v022 ni v004 a ninguna cuenta: eso lo decide Jorge.

## 1. Compilación (MetaEditor del lab, build 6320)

| Archivo | Resultado | Cambios |
|---|---|---|
| `ORB_US100_AGR_v022.mq5` | **0 errores**, 1 aviso | Ninguno. El aviso (68: versión "0.22" no válida para el Market) ya lo tenía la v021. |
| `ORB_EnJuego_v004.mq5` | **0 errores, 0 avisos** | Ninguno |

Los fuentes se copiaron a `...\927F99AD...\MQL5\Experts\Lab\`. Los `.mq5` de v021 y v003 del lab coinciden byte a byte con los
de `black_friday_ea\`.

### Montaje (para la próxima vez)
- El lab no veía los .ex5 nuevos. **Reinicié solo el terminal del lab** (PID del lab, ruta `C:\MT5_Lab\terminal64.exe`,
  misma carpeta de datos). Al arrancar hizo un liveupdate, pero el binario no cambió (sigue siendo la build 6320). El MCP volvió a responder en 22356.
- **Trampa:** con un `.ini` escrito a mano, el tester usaba **en silencio el último EA** (pedí v022 y corrió v021).
  Funciona bien con `tester_prepare_config` + `tester_prepare_inputs` + `inputs_path`. Lo comprobé en cada test con
  `tester_get_configuration` (EA y símbolo correctos en los 10 tests que cuento aquí).
- Antes de reiniciar usé una vez el "hueco" `ORB_GER40_v100.ex5` para v022. Dio exactamente el mismo resultado que la
  prueba buena (balance final 387.909,25). El hueco está **restaurado** (SHA-256 17852D0F…).

## 2. US100: v021 frente a v022

US100_FTMO, ticks reales, depósito 100.000 USD, 1:15, historia completa (2021-01-21 → 2026-11-18), mismos inputs que
el test del 16-11 (simulador de fases activado).

| | v021 | v022 |
|---|---|---|
| Operaciones | 1.045 | 967 |
| Primera operación | 2021-09-14 | 2022-01-12 |
| Suma R | +183,7 | +164,1 |
| Balance final | 422.792,54 | 387.909,25 |

- La v021 de hoy es **byte a byte igual** al CSV del 16-11 (`tester_v021_1a15_historial.csv`).
- **Desde el 2022-01-12: 966 operaciones idénticas** (fecha, hora, lado, entrada, salida, stop y R). La v021 suma +163,1 R
  ahí y la v022 +164,1 R. El 99 % tienen los mismos lotes. El 1 % restante cambia porque el balance llega distinto.

### Diferencias y causa
1. **77 operaciones de la v021 entre 2021-09-14 y 2022-01-11 (+20,6 R)** que la v022 no hace. El diario de la v022 tiene
   **85 líneas** `hoy no opera: filtro de volatilidad SIN DATOS (error 4806). v0.22 falla cerrado.`, todas del
   2021-09-14 al 2022-01-11. Es lo esperado, con un matiz:
   **el umbral real no son 120 días, sino 253 velas D1.** `VolTooHigh()` pide `InpVolLookback + 1` = 253 valores
   de ATR y de cierres. Si `CopyBuffer` devuelve menos, falla. El "cnt < 120" solo actúa después. US100_FTMO empieza
   el 2021-01-21, así que la v022 no opera hasta tener 253 sesiones.
2. Tres operaciones posteriores, como **consecuencia del arranque distinto** (no es un fallo):
   - 2022-02-10 20:32 (solo v022) y 2022-02-11 16:46 (solo v021): las dos son la operación forzada por el tope de
     21 días sin operar (`InpVolMaxPauseDays`, riesgo 0,5 %). El contador de días sin abrir empieza en otro momento.
   - 2022-06-01 (solo v021): en la v022, el simulador de fases ya había dado la cuenta por agotada esa mañana
     ("CUENTA AGOTADA… compra otro challenge"), porque el balance era otro.
- Diario de la v022: 0 "sin velas M1 del rango", 0 "sin ATR diario", 0 "ORDEN RECHAZADA".
- El recorte por margen sigue sin verse en el tester: US100_FTMO no aplica el 1:15 (igual que el 16-11).

## 3. V2: v003 frente a v004 (GER40 y oro, ticks reales FTMO)

Configuración: InpLotesFijos=1, límites diario y total al 100 %, depósito 1 M, InpServidorMasNY=7, objetivo 0,
zonas, horas y magic de los `.set` de `black_friday_ea\v2\`.
- GER40_FTMO: zona 0, 9:00, salida 17:25, del 2022-01-01 al 2026-05-08 (como en P5).
- XAUUSD_FTMO: zona 3, 8:20, salida 13:25, InpFiltroNFP=2, del 2023-09-01 al 2026-11-15 (todos los ticks FTMO que hay).

| Mercado | v003 | v004 | ¿Idénticas? |
|---|---|---|---|
| GER40_FTMO | 134 ops, +2,43 R | 134 ops, +2,43 R | **Sí, fila a fila** |
| XAUUSD_FTMO | 112 ops, +48,9 R | 112 ops, +48,9 R | **Sí, fila a fila** |

Diario de la v004: precarga M1 correcta (GER40: 36.886 velas; oro: 1.365, que es lo que hay al principio del test).
En el oro hay 12 avisos `hoy no opera: FALLO DE DATOS (sin historia M1 de 15 sesiones (error 4401))`, del 2023-09-05
al 2023-09-21. Es el arranque de los datos: la v003 da "sin historia" esos mismos 12 días. La v004 reintenta 2 minutos,
avisa y no opera. 0 órdenes rechazadas, 0 recortes por margen y 0 fallos de OrderCalcProfit.

## 4. UK100 y JP225 (primera vez en el tester)

**Datos:** no hay ticks FTMO de UK100.cash ni de JP225.cash en el PC (busqué en Documents y en `Files\Lab`). Creé los símbolos
personalizados **UK100_DUKA** y **JP225_DUKA** en el lab con `Scripts\Lab\CrearDUKA_M1`. La fuente es el M1 bid de
Dukascopy del PC: `data\GBRIDXGBP_M1_DUKA.csv` y `data\JPNIDXJPY_M1_DUKA.csv`, que ya están en hora de servidor
Nueva York + 7 (`descarga_duka_*.py`). Los pasé a `Files\Lab\uk100_duka_m1.bin` y `jp225_duka_m1.bin` con
`reversion_dz\p5\csv_a_bin_duka.py`: 2,03 M y 1,98 M velas, del 2020-10-01 al 2026-10-23, 0 errores.
Modelo **OHLC M1**, horquilla fija de 1 punto, sin costes. Test del 2021-01-01 al 2026-10-24; el cruce se hace desde el 2021-03-01.
- UK100: zona 1, 8:00, salida 16:25. JP225: zona 2, 9:00, InpJP225Salida1525=true. InpLotesFijos=1, límites al 100 %.
- Entradas: todas a las 8:10 de Londres (UK100) y a las 9:10 de Tokio (JP225).
- FALLO DE DATOS por huecos de Dukascopy (rango M1 incompleto, reintenta, avisa y no opera): UK100 el 2023-07-31;
  JP225 el 2021-02-11, el 2024-07-11 y el 2024-09-09. Ninguno es un día "solo Python".

## 5. Paridad v004 frente a Python (`comparar_paridad.py`, `esperado_python.csv`, en_juego = 1)

| Mercado (datos EA) | Periodo | Ops EA | Ops Py | Comunes | Mismo lado | Corr R | R media EA / Py (todas) | R media EA / Py (comunes) |
|---|---|---|---|---|---|---|---|---|
| GER40 (ticks FTMO) | 2022-01 → 2026-05 | 134 | 138 | 129 | **100 %** | **0,999** | +0,018 / +0,019 | −0,011 / +0,026 |
| XAUUSD (ticks FTMO) | 2023-09 → 2026-11 | 112 | 120 | 110 | **100 %** | **0,995** | +0,437 / +0,683 | +0,463 / +0,474 |
| UK100 (Dukascopy M1) | 2021-03 → 2026-10 | 169 | 171 | 166 | **100 %** | **1,000** | +0,094 / +0,142 | +0,101 / +0,101 |
| JP225 (Dukascopy M1) | 2021-03 → 2026-10 | 148 | 149 | 147 | **100 %** | **1,000** | +0,251 / +0,239 | +0,260 / +0,256 |

En las operaciones comunes, la mediana de stop EA / `dist` Python está entre 0,999 y 1,000 en los cuatro mercados. La |ΔR| mediana es
0,020 (GER40), 0,017 (oro) y 0,000 (UK100 y JP225).

### Días que solo están en uno
- **GER40:** son exactamente los mismos 5 + 9 días que en P5 con la v001 (borde del umbral 1,5 y festivos de la media de 14 días).
  La única común con R distinto vuelve a ser el 2025-09-29.
- **Oro:** 10 días solo en Python:
  - **5 son días de NFP que la v004 no opera a propósito (regla v1.02):** 2024-02-02, 2024-04-05, 2025-04-04 (+15,3 R),
    2025-09-05 (+8,7 R) y 2026-08-07. `esperado_python.csv` no filtra el NFP.
  - 2 son del arranque de los datos (2023-09-13 y 2023-09-14, sin 15 sesiones de historia).
  - 3 caen en el borde del umbral o del cuerpo: 2024-05-30, 2025-07-28 y 2026-01-29.

  Solo EA: el 2024-07-11 y el 2026-09-22 (Python 1,39 y 1,48). Común con R distinto: 2024-03-15 (Python −1, EA +2,09).
  **Comparación justa (Python sin NFP y desde el 2023-09-21):** Python 113 ops, +0,503 R/op (+56,8 R); EA 112, +0,437 (+48,9 R).
- **UK100:** solo EA 3 (2024-02-07, 2024-05-14 y 2024-10-23; Python 1,28–1,50); solo Python 5 (2022-06-20, 2024-01-26 **+5,0 R**,
  2024-01-31, 2024-04-25 y 2024-07-26 **+5,5 R**). Los dos de +5 R explican casi toda la diferencia de la media "todas"
  (+0,094 frente a +0,142). En las comunes la media es idéntica. Los datos son la misma fuente Dukascopy, así que la diferencia está en el
  umbral o en la media de 14 sesiones (cómo cuenta cada lado las sesiones o los festivos). No lo investigué día a día.
- **JP225:** solo EA el 2022-02-04 (rrango 1,50); solo Python el 2021-09-29 (1,52) y el 2023-03-09 (1,50). Todos en el borde del umbral.

**Límite de los pasos 4–5:** en UK100 y JP225 el EA y Python usan los mismos datos de Dukascopy. Eso prueba que **la lógica** (horas, zona,
salida 15:25 del JP225, stop, lado) es la misma, pero no prueba el comportamiento con precios y horquillas de FTMO. Para eso
harían falta ticks de UK100.cash y JP225.cash exportados del terminal FTMO.

## 6. Veredicto

- **v022 puede sustituir a la v021: sí.** Con 253 velas D1 o más, las operaciones son idénticas: 966 de 966 desde el 2022-01-12, y las 3
  diferencias vienen del arranque. El único cambio de comportamiento es el previsto: si el filtro de volatilidad
  no tiene datos, ese día no opera y avisa (antes operaba al 2 %). En FTMO el US100.cash tiene años de D1, así que
  no debería pasar. Si un día aparece "FALLO DE DATOS: filtro de volatilidad sin datos" en el móvil, es que el terminal no tenía el D1
  o el ATR diario listos a las 16:40. Ese día se pierde la operación, no se opera a ciegas.
  Ojo: el umbral real son **253** velas D1, no 120.
- **v004 puede sustituir a la v003: sí.** Las operaciones son idénticas fila a fila en GER40 y en el oro. La paridad con Python es igual a la de P5
  (mismo lado el 100 %, correlación de R entre 0,995 y 1,000). Los fallos de datos se registran y se avisa sin consumir el día antes de tiempo.
- **No se han podido probar en el tester** (los símbolos personalizados no rechazan órdenes ni aplican el 1:15): las rutas
  de orden rechazada con 3 intentos, el aviso de orden rechazada de la v022 y el registro del recorte por margen. Hay que vigilarlas en el
  diario de Expertos de las cuentas durante los primeros días.

## Ficheros de esta carpeta
- `tester_v021_1a15_historial_19-11.csv`, `tester_v022_1a15_historial.csv`: US100 (CSV del EA en el tester).
- `ORB_EnJuego_v003_*_ops.csv`, `ORB_EnJuego_v004_*_ops.csv`: V2 en GER40_FTMO, XAUUSD_FTMO, UK100_DUKA y JP225_DUKA.
- `ORB_EnJuego_v004_*_ops_paridad.csv` y `par_*.txt`: cruce con Python día a día y salida del script.
- En el lab quedan los símbolos UK100_DUKA y JP225_DUKA, y los `BF_*.ini/.set` en `Profiles\Tester`.
