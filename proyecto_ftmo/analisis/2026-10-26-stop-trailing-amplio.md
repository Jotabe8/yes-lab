# ORB US100: ¿stop y trailing más amplios? — 26/10/2026

**Conclusión: no cambiar la config.** Ampliar el stop sube el % de aciertos y acorta las rachas perdedoras, pero el beneficio por operación cae en la misma proporción. No hay mejora fuera de muestra ni en vecindario. Se mantiene stop 15 % ATR, reto con trailing 3R/1R y fondeada con stop a entrada a +2 R.

## Método
- Serie de la v018: ORB US100 2018-01 → 2026-09 (Dukascopy hasta 2021-09, FTMO después), filtro de volatilidad p90, 1.810 operaciones. El simulador reproduce exactamente `fv_R.csv` (corr 1,000 en trailing y en BE +2 R).
- Stop = k × 15 % ATR diario, con k = 1 / 1,25 / 1,5 / 2 / 2,5 / 3. Trailing en R del stop nuevo (como `InpTrailActR`/`InpTrailDistR`): activación 2-6 R, distancia 0,5-2 R, o sin trailing; stop a entrada 0 / 1 / 2 R. 342 combinaciones, rejilla fijada antes de mirar resultados.
- Costes: spread real de la vela + 0,05 R del stop base de deslizamiento (en puntos, así que con stop ×2 son 0,025 R). Prueba de sensibilidad con 0,05 R fijo.
- Tope de exposición `InpMaxNotionalX` = 13 (Swing 1:15): con el stop actual al 2 % recorta el riesgo el 4,6 % de los días; con stop más ancho casi nunca.
- Selección 2018-2022, validación 2023-2026.
- Economía: FTMO 2-Step Swing 100K, cuota 540 €, reto 2 % / fondeada 1,5 %, recompra ilimitada, retiros cada 10 días hábiles, 10.000 años con bloques de 20 días (mismo motor que `fondeada_variantes.py`).

## Por operación (sin trailing y con trailing 3R/1R, coste en puntos)
| Stop (k) | Aciertos | R/op sin trailing | R/op 3R/1R | Peor DD (R) | Racha perdedora máx. | Racha ganadora media / máx. |
|---|---|---|---|---|---|---|
| 1 (actual) | 28-31 % | +0,146 | +0,072 | 40-62 | 20 | 1,35-1,40 / 5 |
| 1,25 | 33-35 % | +0,114 | +0,088 | 34-37 | 13-15 | 1,47 / 8 |
| 1,5 | 37 % | +0,095 | +0,064 | 32-34 | 13 | 1,54 / 8 |
| 2 | 43 % | +0,074 | +0,065 | 20 | 10 | 1,71 / 8 |
| 3 | 48 % | +0,044 | +0,045 | 16 | 10 | 1,88 / 8 |

La intuición de Jorge se cumple en lo psicológico: con stop doble se acierta 43 % en vez de 28 %, la peor racha baja de 20 a 10 pérdidas y el drawdown se reduce a la mitad. Pero **R/op × k es casi constante** (sin trailing: 0,146 / 0,143 / 0,143 / 0,148 / 0,138 / 0,132): el edge está en puntos, y un stop más ancho al mismo % de riesgo solo compra menos contratos. Es lo mismo que bajar el riesgo.

Fuera de muestra (2023-26) todas las combinaciones con k ≥ 1,25 quedan por debajo de la config actual; en 2018-22 la superan, pero solo porque el trailing 3R/1R lo hizo mal ahí (+0,009 R/op). Con k ≥ 1,25, 0-4 % de la rejilla mejora en los dos periodos.

## 1 año, 2-Step Swing 100K (neto medio €)
| Config | Riesgo reto/fond. | 2018-26 | 2018-22 | 2023-26 | P10 | Cuotas |
|---|---|---|---|---|---|---|
| **Actual (k1, 3R/1R, BE 2R)** | 2 / 1,5 % | **+24.438** | +16.466 | **+35.093** | −1.996 | 7,8 |
| k1,25 | 2 / 1,5 % | +21.342 | +15.439 | +29.442 | −1.376 | 6,4 |
| k1,5 | 2 / 1,5 % | +15.493 | +12.247 | +19.734 | −2.704 | 5,7 |
| k2 | 2 / 1,5 % | +12.263 | +12.957 | +11.341 | −2.345 | 4,5 |
| k3 | 2 / 1,5 % | +7.342 | +8.632 | +5.801 | −2.160 | 3,1 |
| k1,5 misma posición | 3 / 2,25 % | +24.774 | +19.927 | +31.000 | −2.146 | 10,2 |
| k2 misma posición | 4 / 3 % | +26.548 | +27.529 | +25.178 | −1.949 | 12,3 |
| k1,25 misma posición | 2,5 / 1,875 % | +27.745 | +20.468 | +37.715 | −406 | 9,1 |
| *Control: k1 sin ampliar* | *2,5 / 1,875 %* | *+29.849* | *+20.021* | *+42.997* | *−2.156* | *10,6* |

- Al mismo riesgo, cada ampliación del stop gana menos dinero (menos cuotas quemadas, pero muchas menos fondeadas).
- Subiendo el riesgo para mantener el tamaño de posición, k2 al 4 % gana +2.100 €/año, pero pierde 10.000 €/año en 2023-26, gasta 12 cuotas y con coste fijo de 0,05 R baja a +20.660 €. No pasa el protocolo. Además el 4 % por operación deja poco margen frente al 5 % diario.
- k1,1-1,25 "misma posición" mejora en los dos periodos, pero el control (stop actual con el mismo riesgo más alto) mejora más: la ganancia viene del riesgo, no del stop.
- Trailing más amplio con el stop actual: en el reto da casi igual (5R/1R +25.124 € vs +24.438 €, diferencia dentro del ruido entre semillas de ±900 €), en la fondeada cualquier trailing resta frente a BE +2 R (4R/1R +18.801 €, 6R/2R +21.750 €).

## Qué sí queda abierto
Subir el riesgo (2,5 % / 1,9 %) da más dinero medio en este simulador, pero el 25/10 ya se marcó el 2,5 % como "precipicio" por los deslizamientos frente al límite diario. Es una decisión de riesgo distinta y no la cambia este estudio.

Scripts y resultados: `analisis/2026-10-26-stop-trailing-scripts/` (eng.py, grid.py, mc.py, run_mc*.py, CSV), y copia en el PC en `cartera/stop_amplio/`.

## Anexo: stop actual y trailing con más holgura (pregunta de Jorge, 26/10)
Stop 15 % ATR sin cambios; trailing en el reto con la fondeada en BE +2 R, y trailing en la fondeada (sin BE) con el reto 3R/1R. Neto medio €/año, 2-Step Swing 100K a 540 €.

| Trailing (activa / distancia) | R/op neto | Peor DD (R) | Reto 2018-26 | 2018-22 | 2023-26 | Usado en la fondeada |
|---|---|---|---|---|---|---|
| **3 / 1 (actual)** | +0,074 | 59 | **+24.438** | +16.466 | **+35.093** | +16.184 |
| 3 / 2 | +0,099 | 54 | +23.165 | +15.506 | +33.823 | +18.439 |
| 4 / 2 | +0,106 | 38 | +23.416 | +16.312 | +33.452 | +19.316 |
| 5 / 2 | +0,124 | 41 | +24.505 | +18.071 | +33.827 | +20.984 |
| 6 / 4 | +0,133 | 40 | +24.093 | +18.738 | +31.894 | +22.110 |
| 8 / 3 | +0,137 | 40 | +24.205 | +18.898 | +31.804 | +22.416 |
| Sin trailing | +0,147 | 40 | +24.126 | +18.969 | +31.520 | +23.545 |
| *Fondeada actual: BE +2 R* | | | | | | *+24.438* |

- Por operación, cuanto más holgura mejor, y lo mejor de todo es no tener trailing: el 3R/1R recorta las operaciones grandes.
- En el reto el dinero queda igual con cualquier holgura (22.900-24.500 €, dentro del ruido): el premio está topado en +10 %/+5 %. Más holgura gana en 2018-22 y pierde en 2023-26, sin mejora consistente.
- En la fondeada ningún trailing alcanza al stop a entrada a +2 R.
- Conclusión: no cambiar. Si se quisiera simplificar, quitar el trailing del reto daría lo mismo, pero no hay motivo de datos para tocarlo.
