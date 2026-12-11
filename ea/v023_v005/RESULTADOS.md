# v023 (US100) y v005 (V2): regla de noticias de la fondeada FTMO Standard · 25-11-2026

Todo en el laboratorio (`C:\MT5_Lab`). No he copiado nada a MT5_FTMO_10K_A/B/C, no he tocado la cuenta real y no he usado trade_*.
**Los EAs no están instalados en ninguna cuenta: eso lo decide Jorge.**

## 1. Qué cambia (solo con `InpStandardNews = true`)

| EA | Cambio |
|---|---|
| v005 oro | No abre los días de IPC ni de avance del PIB (el NFP ya estaba). Si la fecha está fuera del calendario embebido, no opera ese día y avisa |
| v005 oro y US100 | Ningún cierre del EA (frenos, hora) en la ventana de un evento; se hace al salir |
| v023 | `InpFomcClose` igual. Días de actas: entre 20:57:00 y 20:57:30 cierra si el stop está a menos de 1,5 R (`InpStdActasR`) |
| v023 | Los cierres por freno, objetivo u hora que caen en la ventana quedan pendientes y se ejecutan al salir |
| v023 | Cierre FOMC también el 2027-11-17 y en 2021-23 (ver avisos) |

La ventana es de ±150 s (los 120 s de FTMO más 30 s). Inputs nuevos: `InpStandardNews`, `InpStdExtraNY` (fechas extra, hora de NY,
p. ej. `2027.02.17 14:00;...`) y, en la v023, `InpStdActasR`. En el oro, una fecha extra bloquea el día entero.
El código se genera con `generar.py` a partir de v022/v004, así que las diferencias son solo esas.

## 2. Compilación (MetaEditor del laboratorio)
- `ORB_US100_AGR_v023`: 0 errores, 1 aviso (versión "0.23" no válida para el Market; ya lo tenían las anteriores).
- `ORB_EnJuego_v005`: 0 errores, 0 avisos.

## 3. Con `InpStandardNews = false`: idéntico

| Prueba | Resultado |
|---|---|
| US100 reto (simulador, 2021-01 → 2026-11, ticks reales) vs v022 del 19-11 | CSV **idéntico byte a byte** (967 ops) |
| US100 fondeada (BE +2R, 1,5 %) vs v022 con los mismos inputs | **Idéntico byte a byte** (980 ops) |
| Oro (ticks reales, 2023-09 → 2026-11) vs v004 | **Idéntico byte a byte** (112 ops) |
| GER40 (ticks reales) vs v004 | 134 ops: **todo igual** menos la columna de beneficio, porque el test del 19-11 usó depósito en EUR y este en USD |
| UK100 y JP225 (OHLC M1) vs v004 | **Idénticos byte a byte** (174 y 159 ops) |

## 4. Con `InpStandardNews = true`

- **Oro:** 106 ops. Faltan exactamente las 6 previstas: 2024-01-11, 2024-07-11, 2025-09-11, 2026-08-12 y 2026-09-11 (IPC) y 2024-07-25
  (PIB). Son las mismas 6 entradas afectadas del informe: las 6 perdían (suma −7,7 R).
- **US100 fondeada:** 970 de 980 operaciones iguales. Cambian 10:
  - **2 días de actas:** 2022-04-06 (stop a 0,96 R: cierra a 20:57 con +0,96 R en vez de −0,01) y 2022-05-25 (1,32 R: +0,32 en vez de +2,26).
    En otros tres (2023-04-12, 2025-08-20 y 2025-10-08; stop a 2,17, 1,86 y 2,84 R) mantiene y la operación no cambia.
  - **8 días de FOMC de 2022-23:** la lista de la v022 empieza en 2024, y la nueva cubre desde 2021. No estaban en la previsión como
    cambio, pero son cierres de las 20:55 correctos. **Desde 2024 no cambia ninguna operación.**
  - Suma de R: 225,4 → 218,4 (−7,0; casi todo de esos FOMC antiguos).
- **UK100 y JP225:** idénticos también con `true`. GER40 con `true` **no lo he corrido**: el filtro mira el nombre del símbolo y no lo toca, igual que en los otros dos.

## 5. Pruebas de los caminos raros

| Prueba | Resultado |
|---|---|
| v023: freno diario (0,5 % para forzarlo) dentro de una ventana, 3 días | El cierre se aplaza y se ejecuta 150 s después del evento (16:46:30, 17:00:30 y 16:47:30) |
| v005: cierre por hora dentro de una ventana (en US100_FTMO), 3 días | Aplazado de 22:25:00 a 22:27:30 |
| v005 oro: calendario agotado (compilación temporal con fin 2024-02-11) | Desde el 12-02 no abre y avisa cada día. Restaurado el .ex5 bueno |

No probados: los avisos push en real, el corte total (usa el mismo código que el diario) y el aviso de caducidad a 45 días. El cierre
aplazado se pierde si el terminal se reinicia justo en la ventana, aunque el freno se vuelve a evaluar.

## 6. Calendario embebido (2021 → 2027-12-31): NO llega a 2028

| Serie | Fuente | Hasta |
|---|---|---|
| IPC | bls.gov (schedule/news_release/cpi.htm y schedule/2027) | 2027-12-10, oficial |
| PIB avance | bea.gov/news/schedule/next-year | 2027-10-28, oficial |
| NFP | el de la v004 (bls.gov) | 2027-12-03 |
| FOMC | federalreserve.gov | 2027-11-17, provisional según la Fed |
| Actas | federalreserve.gov hasta 2026-11-18 | Desde 2026-12-30 son **estimadas** (reunión + 3 semanas) |

BLS y BEA **no han publicado 2028** y la Fed solo una reunión, así que no he inventado fechas: el oro falla cerrado desde el 2028-01-01. Hay
que sacar una versión con 2028 en diciembre de 2027. La v023 no falla cerrada: avisa 45 días antes. Las fechas de actas pueden caer en martes
(pasó en 2023-11-21, 2024-11-26 y 2025-12-30): revisar la web de la Fed tras cada reunión y usar `InpStdExtraNY` si cambia. Ojo: una
fecha extra en la v023 aplaza los cierres del EA en la ventana, pero **no** hace el cierre de 1,5 R de las actas. Las de actas se cambian en el código.

## 7. Avisos (cosas que encontré)
0. **Actualización 25-11 (noche):** Jorge aprobó corregir la fecha FOMC de 2027 también con `false`. El único cambio de código es `2027.12.08` → `2027.11.17` en `FOMC_DATES`.
   Recompilada (0 errores). Reto con `false` 2021-26: otra vez idéntico byte a byte a la v022 (`v023_reto_off_fomc2027.csv`). Como el test no llega a 2027, lo probé con fecha forzada:
   con 2024-01-08 en ese hueco de la lista, la operación de ese día cierra a las 20:55 en vez de a las 22:30 (compilación temporal, ya restaurada). Lo de abajo describe la versión anterior.
1. **La lista FOMC de la v022 tiene un error en 2027:** pone 2027-12-08, pero la Fed no tiene reunión en diciembre; la última es el
   **16-17 de noviembre**. En la v023 con `true` está añadida. Con `false` no la he tocado para que el reto siga idéntico.
2. **El calendario de MT5 tiene mal tres fechas de actas** (pone 2023-11-22, 2024-11-27 y 2025-12-31) y clasifica como avance del PIB el 2024-03-28
   en vez del 2024-01-25. Los EAs llevan las de la Fed y el BEA. En `filtro_noticias_standard` dos de las 14 operaciones «abiertas
   en actas» (2024-11-27 y 2025-12-31) no eran días de actas. Sin ellas, la regla de 1,5 R costó unos +0,05 R/año en la muestra (no +0,47), aunque
   tampoco se miraron los tres días reales. La recomendación no cambia.
3. El símbolo UK100_DUKA y el JP225_DUKA habían desaparecido del laboratorio: los recreé con `CrearDUKA_M1`. Cuatro tests corrieron en silencio
   sobre US100_FTMO y los descarté y repetí.

## 8. Los .set (en esta carpeta)
- `ORB_v023_FTMO_2Step_Standard_10K_{fase1,fase2,fondeada}.set` y `V2v005_{GER40,UK100,JP225,XAUUSD}_..._{fase1,fase2,fondeada}.set`.
- Son los anteriores más los inputs nuevos. `InpStandardNews=true` solo en fondeada. Escribo `InpVolMaxPauseDays=21` e `InpVolPauseRiskMult=0.25`, que
  faltaban en los .set del US100 y son los valores por defecto del EA.
- **Al pasar a fondeada hay que cargar el .set de fondeada en los 5 gráficos**: con el de fase2 la regla estaría apagada.
- El CSV de la V2 en real pasará a llamarse `ORB_EnJuego_v005_<símbolo>_<cuenta>_ops.csv`: `estado_mt5.ps1` tendrá que leer el nombre nuevo (no lo he cambiado).
