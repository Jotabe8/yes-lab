# Trend following FX D1 con 2 posiciones (engine.py, grid.py) — 24/10/2026
7 mayores Dukascopy D1 2010-2025. Posición A con TP, posición B runner (break-even + trailing), mismo stop. Resultado en R (1R = riesgo total, máx. 2 %).
Costes: 1,2 pb por posición + 1 %/año de financiación sobre nocional. Intrabarra conservador (stop antes que objetivo).

Especificación original (Donchian 20, SL 2,5 / TP 1,5 / BE 2 / trailing 2): 1.004 ops, PF 0,77, −0,10 R/op, negativo 12 de 16 años.
Rejilla 1.536 combinaciones (entradas Donchian 20/55, EMA 20/50 y 50/200; SL 1,5-3; TP 1-3; BE 0/1/2; trailing 0/2/3/4; salida por señal contraria):
- 2010-19: solo 14 con R > 0; mediana −0,097 R.
- 2020-25: mediana −0,084 R. Las 15 mejores de 2010-19 pierden todas en 2020-25 (de −0,19 a −0,52 R).
- Ningún parámetro aislado es positivo en mediana (TP, trailing, entrada).
Veredicto: sin edge. No se construye el EA.

## Añadidos: filtro de volumen y salida por indicador (grid2.py) — 24/10/2026
Volumen Dukascopy D1: solo entra si volumen del día > k × media de 20 días (k = 0, 1,0, 1,2). Salida: cierre cruza EMA 20 en contra o rompe Donchian 10 en contra.
432 combinaciones. 2010-19: 130 con R > 0 (mediana −0,056). 2020-25: 61 con R > 0 (mediana −0,073).
| Filtro volumen | R 2010-19 | R 2020-25 |
|---|---|---|
| sin | −0,085 | −0,075 |
| > media | −0,050 | −0,098 |
| > 1,2 × media | +0,034 | −0,056 |
| Salida | R 2010-19 | R 2020-25 |
|---|---|---|
| ninguna | −0,051 | −0,084 |
| EMA 20 | −0,060 | −0,048 |
| Donchian 10 | −0,056 | −0,078 |
Especificación original + volumen 1,2 + salida EMA 20: 2010-19 +0,034 R (PF 1,12), 2020-25 −0,026 R (PF 0,92).
Top 10 de 2010-19: 2020-25 entre −0,12 y +0,03 R (las positivas con ~43 ops, ruido).
Veredicto: el volumen mejora la selección pero no se sostiene fuera de muestra; la salida EMA 20 recorta pérdidas pero no da edge. Sin EA.
