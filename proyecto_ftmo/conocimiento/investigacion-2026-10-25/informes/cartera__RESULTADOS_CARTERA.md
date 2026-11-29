# Plan por fases: resultados (23/10/2026)

## 1. Riesgo del challenge actual (desde balance 10.137,43 $, suelo 9.137,43 $)
Monte Carlo (walkforward/mc3.py), coste extra 0,05 R/op:
| Riesgo | Pasa OOS 23-26 | Pasa 2025 | Ops medianas |
|---|---|---|---|
| 0,5 % | 79 % | 63 % | 69 |
| 0,75 % | 69 % | 56 % | 35 |
| 1,0 % | 66 % | 55 % | 21 |
| 1,25 % | 59 % | 48 % | 16 |
| 1,5 % | 53 % | 44 % | 13 |
| 1,8 % (actual) | 47 % | 38 % | 11 |
Decisión pendiente de Jorge. Parámetro: InpRiskP1Pct.

> ⚠️ Nota 25/10/2026: esta tabla usa solo 2023-10→2026-09 (los mejores años). La cifra oficial del challenge actual al 1 % es **~52 %**, la del histórico completo 2018-2026 (sección 2). Ambas tablas ya incluyen la regla Consistency sobre beneficio total neto.

## 2. Datos 2018-2020 (Dukascopy, descargados 23/10)
Paridad con FTMO en el solape: 96 % mismas senales, corr R 0,954. Dukascopy sale 0,04 R/op peor por spread (1,4 vs 0,6 pts) -> ajustado +0,04.
ORB parametros actuales, sin tocar (walkforward/orb_2018.py, mc4.py, orb_R_2018_2026.csv):
| Ano | PF | R/op |
|---|---|---|
| 2018 | 1,17 | +0,114 |
| 2019 | 1,22 | +0,143 |
| 2020 | 0,91 | -0,062 (crash feb-abr: -0,33 R/op) |
| 2021 | 1,17 | +0,114 |
| 2022 | 1,12 | +0,080 |
| 2023-26 | 1,17-1,48 | +0,11 a +0,29 |
Total 2018-2026: 2.038 ops, PF 1,17, +0,116 R/op, peor DD 37 R (antes se creia 24 R).
Conclusion: el edge NO depende del mercado alcista (2018 y 2022 positivos). Su punto debil es la volatilidad extrema (2020).

MC desde balance 10.137 $ con historico completo:
| Riesgo | 2018-26 | 2018-20 | 2020 |
|---|---|---|---|
| 0,5 % | 61 % | 50 % | 15 % |
| 0,75 % | 55 % | 48 % | 22 % |
| 1,0 % | 52 % | 45 % | 24 % |
| 1,25 % | 47 % | 43 % | 26 % |
| 1,5 % | 43 % | 41 % | 23 % |
| 1,8 % | 38 % | 34 % | 19 % |

## 3. Segundo sistema
| Candidato | Resultado | Veredicto |
|---|---|---|
| VWAP MR US100 | MT5 2024-26: PF 0,88 (376 ops) | Descartado |
| MR índices (ETFs) | +0,03 R/op OOS | Descartado |
| PullbackTrend D1 | Reconstrucción (pb.py/pb2.py): PF 0,86-1,21 en 10 variantes; config EA con datos FTMO PF 0,93 | Descartado: el PF 2,03 del informe no se reproduce |
| ORB GER40 (Fráncfort 09:00, mismos parámetros que US100) | 2021-12→2026-05: 1.012 ops, PF 1,11, +0,074 R/op, positivo todos los años; 64/72 combinaciones con R>0 | Edge real pero fino. Confirma que el ORB no es casualidad del US100 |

## 4. Cartera US100 + GER40 (cartera_mc.py)
Correlación de R diario 0,017 (independientes). Pero GER40 no sube la probabilidad de pasar, solo acelera:
| US100 | GER40 | Pasa (coste 0,05R) | Pasa (coste 0,02R) | Días |
|---|---|---|---|---|
| 0,75 % | 0 | 59 % | 66 % | ~45 |
| 0,75 % | 0,25 % | 58 % | 65 % | ~40 |
| 0,75 % | 0,5 % | 55 % | 61 % | ~32 |
| 1,0 % | 0 | 54 % | 59 % | ~27 |
| 0,75 % | 0,75 % | 50 % | 56 % | ~24 |
Conclusión: añadir GER40 equivale a subir el riesgo del US100. No compensa integrarlo ahora; queda como candidato para forward en demo.

## 5. Archivo
Ver Projects/_Archivo/LEEME_ARCHIVO.md. Nada borrado, solo movido.
