# v24 · Un sistema solo para props de futuros (04-12-2026) — PREREGISTRO

Escrito y subido antes de calcular nada con estas reglas. Jorge aprobó una ronda (04-12, "hacemos una ronda por
probar"). Lo esperable es que no salga nada.

## 1. Qué tienen los futuros que no tienen los CFD (T0, sin datos)

| Ventaja propia de futuros | ¿Abre algo nuevo? | Motivo |
| --- | --- | --- |
| Coste menor por operación (micros) | No | Ya se reabrieron con coste de futuros todas las clase B del registro: ORB cripto (cerrado por réplica, v6), ORB JP225 (NKD 0,010 %, muerto), deriva nocturna 1-4 NY (bruto t 1,5; además la propia Fed publica en 07-2026 "The disappearing overnight drift"), subastas del Tesoro en ZN (≈ coste), MCL/MGC (v23). En MNQ el coste ya era igual que el CFD US100. |
| Mercados que no hay en CFD (bonos, granos, ganado, energía) | No | v21: sin ventaja de sesión que pague el coste (roll, granos, RB lunes). Bonos fin de mes y ciclo de subastas: D. |
| Volumen real y datos de la bolsa | No (sin dato) | Intradía de futuros por minuto solo con Databento (rechazado 15-11). Volumen real del ETF: VWAP v20 = media simple. |
| Eventos 8:30 / FOMC | No | v9 (bruto +0,000 R) y PR #75. |
| **Sin swap y sesión de 23 h: se puede tener la posición de 18:00 a 16:45 todos los días** | **Sí** | **Es lo único que los CFD de una prop no permiten. La reversión de varios días (reversión DZ, t 5,7 por semana) murió en las prop CFD por el swap; en una prop de futuros no hay swap, solo la obligación de cerrar a las 16:45 y volver a entrar a las 18:00.** |

Por tanto la ronda prueba **una sola hipótesis**: la reversión DZ convertida en sistema para props de futuros.
No es una idea nueva de mercado (origen publicado: reversión IBS / Connors, ya validada en DZ); lo nuevo es si
sobrevive a las reglas de Lucid: cierre diario, stop obligatorio por la pérdida máxima arrastrada, micros enteros y
consistencia del 40 %.

## 2. Datos

Futuros continuos de Yahoo ES=F, NQ=F, YM=F (y RTY=F, informativo), diarios, `darwinex/reversion_dz/futuros/`
(vela de sesión Globex 18:00 → 17:00 NY). Ajuste 2003-01-01 → 2022-12-31; fuera de muestra 2023-01-01 → fin de datos.
Aviso honesto: el periodo 2023-26 ya se miró en la versión DZ (con contado y sin las reglas de prop), así que **no es
un fuera de muestra limpio** para la señal; solo lo es para la adaptación a la prop.
Serie del ORB MNQ para la correlación: `informes/lucid_mnq/ref_combinada.csv` (Rf_reto, 2018-26).

## 3. Reglas (fijas)

- Señal al cierre de la vela del día i: IBS = (C − L)/(H − L) < 0,20 y C_i < C_{i−1}. ATR20 de la vela de futuros.
- Entrada a las 18:00 (apertura O_{i+1}), largo. Una posición por mercado; no se abre otra mientras siga la anterior.
- Cada día d en posición: se gana C_d − O_d (se cierra a las 16:45 ≈ cierre de la vela) y se **vuelve a entrar a las
  18:00** si C_d ≤ H_{d−1} y aún no se han cumplido 5 sesiones. Si C_d > H_{d−1} o es la 5.ª sesión, no se vuelve a entrar.
- **A (sin stop)**: referencia, para medir lo que cuesta el cierre diario frente a mantener seguido (DZ).
- **B (con stop, la candidata)**: stop fijo = O_{i+1} − 1,0 × ATR20_i para toda la operación. Si un día abre por debajo,
  sale a la apertura; si el mínimo lo toca, sale al stop. Se termina la operación.
- Referencia "seguido": entrada O_{i+1}, salida C_j, sin cierres diarios (la versión DZ con entrada a las 18:00).
- Coste por cada ida y vuelta diaria en micros (MES, MNQ, MYM, M2K): 1,5 $ de comisión + 1 tick. En puntos:
  ES 0,55 · NQ 1,0 · YM 4,0 · RTY 3,1. Prueba de estrés con ×2.
- R = suma de los movimientos diarios / ATR20_i.

## 4. Puertas (todas sobre B en ES+NQ+YM; la primera que falle descarta)

- **P1 (2003-22):** bruto ≥ 3 × coste; mayor que el p95 de un placebo de exposición (200 réplicas: mismos días en
  posición, entradas al azar en el mismo mercado, mismas reglas de cierre diario y stop); bruto > 0 en ≥ 2 de 3
  mercados. Predicciones del mecanismo (al menos una con t ≥ 2):
  (a) el rendimiento de la sesión siguiente baja de forma monótona con el IBS del día (quintiles de IBS en todos los
  días, prueba MR, p ≤ 0,05); (b) la ventaja vive dentro de las sesiones, no en el hueco 17:00-18:00 ni en el fin de
  semana: A conserva ≥ 80 % de la R del "seguido".
- **P2 (2003-22):** neto t (agrupado por semana) ≥ 2; neto ×2 > 0; ≥ 60 % de años positivos.
- **P3 (2023-fin):** neto > 0 con t ≥ 1. t total agrupado ≥ t requerido (n_pruebas = 6: A, B, coste ×2, placebo,
  RTY informativo, fuera de muestra → 2,39) y posterior por origen "publicada" ≥ 80 % (t ≥ 2,94).
- **P4 (LucidFlex 50K):** Monte Carlo de 1 año por bloques de 20 días (motor de `lucid_sim.py`: objetivo 3.000 $,
  pérdida máxima 2.000 $ arrastrada al cierre con bloqueo en +100 $, consistencia 40 % en el reto, retiros 5 días ≥ 150 $,
  cuota 80 $; la pérdida máxima se comprueba también con el peor punto del día). Micros enteros:
  q = redondeo(riesgo / (ATR20 × valor del punto)), sin operar si q = 0. Riesgo por operación 300, 400 y 500 $.
  EV con la media **recortada** en (2,39 − 1,64) errores estándar > EV de la misma serie con media 0, en el riesgo
  400 $. Correlación diaria con el ORB MNQ < 0,3.

Lo que no pase se descarta y se anota (no queda en reserva). Si pasa P4, lo siguiente sería P5: port a NinjaTrader y
comparación operación a operación, y decide Jorge.
