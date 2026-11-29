# Monte Carlo de 1 año, FTMO 1-Step 10K (anio_mc.py), 24/10/2026
Supuestos: cuota 88 $ (79 €), máx. 8 cuotas, objetivo +10 %, pérdida máx. 10 % trailing, Best Day 50 %, retiro cada 10 días hábiles al 90 %, coste extra 0,05 R/op, bootstrap por bloques de 20 días sobre 2021-12→2026-05, 20.000 años simulados, EURUSD 1,12.

| Escenario | P(pasar ≥1) | Cuotas medias | P(agotar 8) | Retiros medios | Neto medio | P(neto>0) | P10 | Mediana | P90 |
|---|---|---|---|---|---|---|---|---|---|
| GER40 1 % / fondeada 0,75 % con trailing | 96 % | 4,7 | 7 % | 1.032 € | +660 € | 71 % | −471 € | +502 € | +1.983 € |
| GER40 1 % / fondeada 0,75 % sin trailing | 96 % | 5,3 | 10 % | 1.168 € | +753 € | 69 % | −471 € | +534 € | +2.302 € |
| US100 1 % / 0,75 % (referencia) | 99 % | 3,2 | 1 % | 1.551 € | +1.298 € | 88 % | −63 € | +1.184 € | +2.815 € |
| Cartera US100 0,75 % + GER40 0,5 % | 99 % | 2,9 | 0 % | 1.274 € | +1.047 € | 87 % | −117 € | +968 € | +2.302 € |

Límites: periodo 2021-12→2026-05 sin 2020 (peor año del US100 en 2018-2026); el stop a entrada en 2 R de la fondeada no está modelado.
