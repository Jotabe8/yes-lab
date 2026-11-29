# Filtro de volatilidad del ORB US100 (16/11/2026)

Pregunta de Jorge: cómo afecta el filtro que hace que el ORB no opere estos días.

## Qué filtro es
`InpVolFilter` (v018/v019/v020): no opera si el ATR% diario (ATR14 / precio) está por encima del percentil 90 de los últimos 252 días. Desde el 09/11 el US100 está en el percentil 99-100 (ATR% 3,14 % el 10/11, umbral ~2,46 %). v019: si se llega a 21 días naturales sin abrir operación, opera al 25 % del riesgo (tope por la regla de 30 días de FTMO). Última entrada de la 10K: 06/11 → si sigue filtrando, operación forzada al 25 % el **27/11**.

## Datos
`walkforward/orb_feat.pkl` (PC): 1.919 operaciones ORB US100 2018-01 → 2026-09 con percentil calculado sin mirar al futuro, coste 0,05 R/op. 228 bloqueadas (12 %).

## Resultados
| | n | R/op | Suma R |
|---|---|---|---|
| Días que pasan el filtro | 1.691 | +0,086 | |
| Días bloqueados | 228 | **−0,133** | −30,4 |
| 2018-22 bloqueados | 127 | −0,105 | −13,3 |
| 2023-26 bloqueados | 101 | −0,169 | −17,1 |

Por percentil del ATR%:
| Percentil | n | R/op |
|---|---|---|
| 0-50 | 960 | +0,138 |
| 50-80 | 491 | +0,037 |
| 80-90 | 190 | −0,145 |
| 90-95 | 78 | −0,153 |
| 95-99 | 66 | +0,297 |
| **99-100 (el caso actual)** | 84 | **−0,453** |

- El filtro mejora los dos periodos: R/año 2,4 → 5,0 (2018-22) y 27,7 → 32,2 (2023-26); peor DD 50,7 → 44,9 R.
- El tramo 95-99 positivo es ruido (66 ops); no hay base para afinar el umbral. p95/p97/p99 dan resultados parecidos o peores fuera de muestra; ninguno domina.
- Estadística: t = −1,3 para la media de los bloqueados, pero quitar 228 días al azar solo da un resultado tan bueno el 3,6 % de las veces. Evidencia moderada, coherente en los dos periodos y con 2020.
- Dentro de un episodio: días 1-5 −0,24 R/op, días 6-10 −0,15, día 11+ −0,04. Lo peor es el arranque del episodio; más tarde se acerca a cero pero sigue sin compensar operar.
- Operar los días bloqueados con riesgo reducido en vez de saltarlos: 25 % → −7,6 R en total; 50 % → −15 R. Saltar es mejor.
- Episodios (≥3 ops): 15 en 8,7 años, mediana ~17 días hábiles / 24 naturales; el más largo 32 ops (feb-abr 2020). Las 20 operaciones siguientes al fin del episodio suman ~0 en conjunto: no hay rebote que recuperar ni castigo posterior.

## Conclusión
El filtro evita unos 4-5 R/año de pérdidas y los días de percentil 99-100, como ahora, son los peores de toda la serie. Coste: tiempo (12 % de días, en bloques de 3-5 semanas). En la 1-Step 10K no hay plazo y el v019 ya cubre la regla de 30 días. Recomendación: no tocarlo. Se reevalúa solo con muchas más operaciones forward.
