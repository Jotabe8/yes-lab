# Resultados · Ampliar gratis las pruebas (16-12-2026)

Preregistro: `PREREGISTRO.md` (commit 01a8000, antes de bajar datos). n_pruebas = 2. **Ninguna de las dos pasa.**
No se ha tocado ningún EA ni .set.

## A · Reversión DZ hacia atrás (1985-2002): NO PASA (0 de 4 criterios)

`prueba_a_reversion.py` / `prueba_a_salida.txt`. Datos Yahoo en `datos_yahoo/` (bajados el 16-12).
Control: con los mismos datos y coste en % del precio, 2003-25 da neto +0,234 R t 8,98, igual que el original.

| Periodo | n | Neto R/op | t | Placebo exposición p95 |
|---|---|---|---|---|
| 1985-10 → 2002 (decide, 4 mercados) | 1.858 | −0,109 | −2,75 | bruto −0,079 vs +0,198 |
| 1985-1993 | 682 | −0,234 | −3,12 | |
| 1994-2002 | 1.176 | −0,036 | −0,81 | |
| S&P 1970-85 (informativo) | 265 | −0,158 | −2,08 | |
| 2003-25 (control) | 2.780 | +0,234 | +8,98 | bruto +0,260 vs +0,142 |

- Años netos positivos 1985-2002: 6 de 18. Solo el Dow (1992-2002) sale positivo (+0,155 t 2,14).
- **Calidad de datos (visto después, informativo):** en Yahoo antiguo el cierre coincide con el máximo del día en el
  16-21 % de las sesiones del Russell antes de 2003 y en el 10 % del S&P 1985-93 (máximos/mínimos reconstruidos), lo
  que estropea el IBS. Con solo los tramos limpios (NDX 1985-2002, Dow 1992-2002, S&P 1994-2002): neto +0,022 t 0,51.
  La conclusión no cambia: antes de 2003 no hay ventaja.
- **Colas sin stop (1985-2002):** peor op −18,5 R (Russell, 16-10-1987), 5 peores entre −9,5 y −18,5 R; peor día de
  señal sumando mercados −22,9 R → con el riesgo de la demo (0,30 % por R) −5,5 % en una op y −6,9 % en un día.
- Lectura: la ventaja existe desde ~2003 (coincide con lo publicado: la autocorrelación diaria del S&P pasó de positiva
  a negativa hacia 2000). Es una ventaja **de régimen**: puede apagarse si el régimen cambia.

## B · ORB en juego V2 en mercados nuevos (2018-26): NO PASA (1 de 4 criterios)

`prueba_b_v2.py` (motor de v13 + lector de los M1 del PC) / `prueba_b_analisis.py` / `prueba_b_salida.txt`.
Control: el lector reproduce GER40 de `metodo/v13/datos` (906 días, mismo lado 100 %, corr R 1,000).

| | n | Bruto R/op | t | Neto FTMO (informativo) |
|---|---|---|---|---|
| En juego, 4 mercados | 962 | +0,068 | 0,84 | −0,046 |
| HK50 | 200 | +0,252 | 1,36 | +0,151 |
| AUS200 | 240 | −0,055 | −0,39 | −0,137 |
| EU50 | 270 | −0,080 | −0,55 | −0,234 |
| FRA40 | 252 | +0,200 | 1,11 | +0,084 |
| Incondicional, 4 mercados | 7.840 | +0,056 | 2,23 | −0,055 |

- Criterios: t ≥ 2 NO; placebo de días (p95 +0,163) NO; 2 de 4 mercados NO; lado contrario < 0 SÍ (−0,104).
- Potencia: con σ 2,54 R, si el bruto real fuera el de la V2 en sus mercados 2018-26 (+0,20) la prueba lo habría
  visto ~65-85 % de las veces. Intervalo 95 % del bruto: −0,10 a +0,23. Es un aviso, no una prueba de que no exista.
- Referencia: la V2 en sus 4 mercados da bruto +0,275 t 4,09 en 2012-26 y +0,200 t 2,48 en 2018-26 (UK100 casi 0).

## Qué cambia (propuesta; decide Jorge)
- Ningún EA cambia. La V2 sigue con su regla de parada del 29-11 y su riesgo actual; no se añaden mercados.
- Reversión: sigue la demo y la revisión del 16-01, sin subir el riesgo de 0,30 %.
