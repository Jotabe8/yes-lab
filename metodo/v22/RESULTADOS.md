# Resultados v22 · Reversión de fin de día en índices (29-11-2026)

**Veredicto: NO PASA (clase A, sin bruto).** Las dos variantes fallan 5 de 7 (V1) y 4 de 7 (V2) criterios. No hay
rescates.

## Datos (desviación del preregistro)
Dukascopy ya no sirve datos a GitHub Actions (los CSV salen de 0 bytes; los dos runs del workflow lo muestran), y
desde el PC también da timeout. Se usó la caché M1 bid/ask de Dukascopy del PC de Jorge, que **empieza en 2018**,
no en 2012: GER40 2018-01 → 2022-01 (la caché se corta), UK100/JP225/US500 2018-01 → 2026-10, US100 2018 → 2022.
Un segundo pase rellena GER40 2022-02 → 2026-10 y US100 2023-26 con M1 de FTMO (ask = bid + spread; falta GER40
sep-nov 2023). El veredicto es el mismo con los dos. Horario verificado por el pico de apertura por minuto en los
5 mercados. Lógica de `fin_de_dia.py` y `analizar.py` sin tocar.

## Cifras (R por operación, solo Dukascopy)
| | n | Bruto | Coste | Neto (t sem) | Seguir el día |
|---|---|---|---|---|---|
| **V1 cartera** | 5.451 | −0,001 | 0,056 | −0,057 (−4,85) | −0,056 |
| GER40 | 1.035 | −0,027 | 0,028 | −0,055 | −0,008 |
| UK100 | 2.230 | −0,015 | 0,053 | −0,069 | −0,041 |
| JP225 | 2.186 | +0,027 | 0,073 | −0,046 | −0,093 |
| US100 (inf.) | 1.234 | −0,012 | 0,020 | −0,032 | +0,051 |
| US500 (inf.) | 2.180 | +0,009 | 0,029 | −0,020 | +0,005 |
| **V2 cartera** (tercil alto) | 1.685 | +0,016 | 0,058 | −0,042 (−1,65) | −0,098 |
| JP225 V2 | 703 | +0,077 | 0,074 | +0,002 (0,07) | −0,151 |

Con relleno FTMO: V1 cartera 6.603 ops, bruto −0,010, neto −0,061 (t −5,69); GER40 completo bruto −0,040.
V2 bruto +0,002, neto −0,051.

## Lectura
- En el índice europeo la última media hora no revierte el día: el bruto es cero o negativo (GER40 va al revés).
  El efecto del paper es de acciones sueltas contra el mercado; a nivel de índice no aparece.
- JP225 es lo único con bruto (+0,08 R en días de recorrido grande), pero el coste FTMO (0,074 R) se lo come
  entero: clase B dentro de una familia A. Mismo patrón que el ORB Asia de v3.
- Correlación con el ORB baja (0,03-0,05), irrelevante sin ventaja.

Salidas completas y CSV en el PC: `Prop Firm Challenges\v22\` (`salida.txt`, `mixto_ftmo\salida.txt`, `datos\`).
