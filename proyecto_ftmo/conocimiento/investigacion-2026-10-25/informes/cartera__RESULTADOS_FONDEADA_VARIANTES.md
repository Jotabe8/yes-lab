# Gestión de la fondeada: trailing vs BE +2 R vs nada (fondeada_variantes.py) — 25/10/2026

Serie ORB US100 2018-2026 (Dukascopy hasta 2021-09, FTMO después) con filtro de volatilidad p90 (los días de la v018), 1.810 operaciones, coste extra 0,05 R/op. Las tres variantes se recalculan sobre las mismas velas M1 (la de trailing reproduce el fichero `orb_news_vol90.csv` con corr 0,9999).

## Por operación (neto)
| Gestión | R/op | PF | Peor DD | R/op 2018-22 | R/op 2023-26 |
|---|---|---|---|---|---|
| Trailing 3 R / 1 R | +0,074 | 1,10 | 59 R | +0,013 | +0,152 |
| **Stop a entrada a +2 R** | **+0,154** | **1,23** | **35 R** | +0,104 | **+0,219** |
| Sin gestión | +0,147 | 1,20 | 40 R | +0,112 | +0,193 |

## 1 año, FTMO 2-Step 100K (cuota 439 €), reto 2 % con trailing, recompra ilimitada, Swing (10.000 años, bloques de 20 días)
| Fondeada | Riesgo | Neto medio | P10 | Mediana | P90 | Años > 0 | Cuotas | Fondeadas perdidas/año |
|---|---|---|---|---|---|---|---|---|
| Trailing (v018 original) | 1,5 % | +17.488 € | −2.063 € | +14.886 € | +40.266 € | 86 % | 7,8 | 1,9 |
| **BE +2 R** | 1,5 % | **+25.157 €** | **−1.001 €** | **+21.101 €** | +55.559 € | **89 %** | 7,8 | 1,9 |
| Sin gestión | 1,5 % | +25.009 € | −1.706 € | +20.350 € | +57.190 € | 87 % | 8,1 | 2,1 |
| Trailing | 1,0 % | +13.037 € | −1.117 € | +11.604 € | | 87 % | 6,2 | 1,3 |
| BE +2 R | 1,0 % | +19.545 € | +165 € | +17.247 € | | 90 % | 6,1 | 1,2 |

Por periodos (1,5 %): 2018-22 trailing +10.769 € / BE +17.467 €; 2023-26 trailing +26.781 € / BE +35.517 €. BE gana en los dos.

## ¿Y el reto? (fondeada_variantes_reto.py)
| Reto \ fondeada | BE +2 R | Trailing |
|---|---|---|
| Trailing 3R/1R | **+25.157 €** | +17.488 € |
| BE +2 R | +24.542 € | +16.901 € |
| Sin gestión | +24.861 € | +17.183 € |
En el reto las tres gestiones dan casi lo mismo (el premio está topado al +10 %/+5 %); se mantiene el trailing 3 R / 1 R.

## Conclusión
En la fondeada, el trailing 3 R / 1 R corta la cola de operaciones grandes, que es justo donde está el edge, y además no reduce el drawdown (59 R frente a 35 R). Se vuelve al stop a entrada a +2 R de la v017: `InpTrailFunded` = false ("Trailing stop tambien en la fondeada (v0.18)") e `InpFundedBreakevenR` = 2 ("Fondeada: stop a entrada al ganar X R (0 = off)"). Confirma el estudio del 09/10 en el contexto 2-Step al 1,5 %.

Efecto secundario: las cifras económicas del 24-25/10 (Swing + v018 +19.382 €) usaban trailing en la fondeada y quedaban cortas. Con BE +2 R el año medio sube a ~+25.000 € (mismos supuestos, sin la regla de noticias porque es Swing).
