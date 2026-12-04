# v24 · Un sistema solo para props de futuros (04-12-2026) — DESCARTADO en P1

Preregistro: `PREREGISTRO.md` (commit ca4f85b, subido antes de calcular). Script `prueba.py`, salida `salida.txt`.

## Qué se buscó

Algo que solo se pueda hacer en una prop de futuros (Lucid, Topstep, Apex) y no en una prop de CFD. Repasando lo que
ya está probado (tabla del preregistro), la única ventaja de los futuros que no estaba agotada era esta: **no hay
swap y la sesión dura 23 horas**, así que una operación de varios días se puede llevar cerrando a las 16:45 y
volviendo a entrar a las 18:00. Eso abre la puerta a la reversión de varios días (la de Darwinex, t 5,7), que en las
prop de CFD muere por el swap.

La prop obliga además a poner stop (la pérdida máxima de Lucid es de 2.000 $ y arrastrada). Se preregistró un stop
de 1 ATR (variante B, la candidata) y la versión sin stop (A) solo como referencia.

## Resultado (2003-2022, ES + NQ + YM en micros, coste 1,5 $ + 1 tick por cada entrada diaria)

| Variante | R bruta por op | Coste | Neta | Lectura |
| --- | --- | --- | --- | --- |
| Seguida (como en Darwinex, sin cierres diarios) | +0,189 | — | — | referencia |
| A: cierre diario y vuelta a entrar, sin stop | +0,176 | ~0,057 | ~+0,12 | conserva el 93 % |
| **B: igual con stop 1 ATR (la candidata)** | **+0,081** | 0,057 | **+0,023 (t 0,66)** | **falla** |
| Placebo de exposición (B en días al azar) | media +0,058, p95 +0,090 | | | B no lo supera |

- **P1 NO PASA**: bruto 1,4 × coste (hace falta 3 ×) y por debajo del p95 del placebo. P2 tampoco (neto ×2
  negativo, t 0,66). P3 informativo: 2023-26 neto +0,136 (t 1,89), pero el total 2003-26 da t 1,29 y una
  probabilidad de ser real del 11 %.
- Predicciones del mecanismo: el cierre diario casi no cuesta (A conserva el 93 % de la R seguida) y los días de
  IBS bajo rinden más al día siguiente que los de IBS alto (t 4,4), aunque no de forma estrictamente monótona
  (p 0,22). El mecanismo sigue vivo; lo que lo mata es el stop.

## Por qué falla

La reversión gana precisamente porque aguanta la caída hasta que rebota. Un stop de 1 ATR corta las operaciones que
bajan un poco más antes de girar, que son las que más ganan después: la R bruta pasa de +0,176 a +0,081, poco más
que estar comprado al azar. Sin stop sí queda ventaja, pero en una cuenta con 2.000 $ de pérdida máxima arrastrada
una sola cola como la de febrero de 2018 (−10,6 R) la rompe. Probar ahora otro stop más ancho sería un rescate
(una prueba más elegida tras ver el dato), y no se hace.

## Conclusión

**Descartado (clase B: bruto < 3 × coste y bajo el placebo).** Con esta ronda quedan cerradas todas las ventajas
propias de los futuros que se pueden probar con datos gratuitos: coste (todas las clase B reabiertas), mercados
sin CFD (v21), eventos (v9), y ahora sesión de 23 h sin swap. Para props de futuros sigue valiendo solo el ORB MNQ.
La reversión sigue su camino en Darwinex Zero (sin pérdida máxima, sin stop), que es donde encaja.

Lo único no mirado sigue siendo el intradía con datos de futuros por minuto (Databento, de pago, rechazado el 15-11).

## Pregunta de Jorge (04-12): ¿y si se acepta perder cuentas y se compra otra cada vez?

`lucid_rollover.py` (salida en `lucid_rollover_salida.txt`): versión **sin stop** (A) en LucidFlex 50K, cuenta nueva
(89 $) cada vez que se pierde, 1 año, 10.000 simulaciones, micros enteros (ES, NQ, YM), motor de `lucid_sim.py`.
A no era la candidata: esto es solo P4 informativo sobre la ventaja ya validada en Darwinex (A 2003-26 neto +0,109 R,
t 2,47; 2018-26 +0,169).

| Tamaño (por ATR) | Escenario | Media €/año | Mediana | Años < 0 | Cuentas compradas/año | Perdidas por cada retiro |
| --- | --- | --- | --- | --- | --- | --- |
| 300 $ | 2018-26 tal cual | +764 | +262 | 36 % | 5,4 | 3,1 |
| 300 $ | media 2003-26 | +476 | +96 | 45 % | 5,7 | 4,1 |
| 300 $ | media 2003-26 recortada | +340 | +6 | 50 % | 5,8 | 4,7 |
| 300 $ | control (sin ventaja) | +80 | −238 | 61 % | 6,0 | 6,8 |
| 400 $ | 2018-26 tal cual | +896 | +278 | 40 % | 7,8 | 4,3 |
| 400 $ | media 2003-26 recortada | +394 | −66 | 53 % | 8,1 | 6,3 |

Lectura: sale positivo y por encima del control, pero poco: se pierden 3 a 6 cuentas por cada retiro, la mitad de
los años salen negativos en el escenario prudente y la caja baja hasta −640/−870 € en el 10 % peor. El ORB MNQ en la
misma cuenta Lucid da +2.500-2.900 €/año con ~2,5 cuentas. Correlación diaria con el ORB −0,01. No compensa ocupar
con esto una plaza de Lucid (máx. 5 fondeadas por hogar) mientras quepa otra cuenta del ORB.
