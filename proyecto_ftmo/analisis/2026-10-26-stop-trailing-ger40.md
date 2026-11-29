# ORB GER40: ¿stop y trailing más amplios? — 26/10/2026

**Conclusión: tampoco.** El GER40 sigue sin edge estable con cualquier stop y trailing. Ampliar el stop mejora algo en 2018-22 y empeora en 2023-26: no pasa la validación.

## Método (igual que el estudio del US100)
- Serie ORB GER40 2018-01 → 2026-10: Dukascopy (DAX) hasta 2022-01, M1 de FTMO después. 1.956 operaciones, rango de 10 min desde las 09:00 Fráncfort. Reproduce `segundo_sistema/orb2_GER40_2018_2026_trades.csv` (corr 1,000). Sin filtro de volatilidad (el EA v100 no lo tiene).
- Misma rejilla: stop k × 15 % ATR (k 1-3), trailing 2-6 R / 0,5-2 R o sin trailing, stop a entrada 0/1/2 R (342 combinaciones). Coste: spread real + 0,05 R del stop base. Tope de exposición 13×.
- Selección 2018-22, validación 2023-26. Año 2-Step Swing 100K, 540 €, reto 2 % / fondeada 1,5 %, en cuenta propia (sin el US100).

## Por operación (neto)
| Stop (k) | Aciertos | R/op sin trailing | R/op 3R/1R | 3R/1R 2018-22 | 3R/1R 2023-26 | Peor DD (R) | Racha perdedora máx. |
|---|---|---|---|---|---|---|---|
| 1 (actual) | 25-29 % | +0,007 | −0,002 | −0,050 | +0,066 | 68-75 | 16-20 |
| 1,25 | 29-31 % | −0,022 | −0,016 | −0,049 | +0,030 | 77-93 | 16 |
| 1,5 | 34-35 % | −0,004 | +0,005 | −0,012 | +0,027 | 65-76 | 15 |
| 2 | 41 % | +0,015 | +0,016 | +0,027 | +0,001 | 61-65 | 15 |
| 3 | 46 % | +0,006 | +0,010 | +0,014 | +0,006 | 54 | 10 |

- Todo está entre −0,03 y +0,03 R/op: el ruido de un sistema sin ventaja.
- Con k ≥ 1,25, ninguna combinación (0 %) mejora a la actual en los dos periodos. k = 2 es positivo en toda su rejilla, pero solo gracias a 2018-22; en 2023-26 cae a +0,001-0,010.
- Trailing más holgado con el stop actual: entre −0,005 y +0,012 R/op, sin patrón.

## 1 año, 2-Step Swing 100K (neto medio €, cuenta solo GER40)
| Config | 2018-26 | 2018-22 | 2023-26 | P10 | Cuotas |
|---|---|---|---|---|---|
| **Actual (k1, 3R/1R, BE 2R, 2 %/1,5 %)** | +11.066 | +8.426 | +14.047 | −6.503 | 11 |
| *Control actual sin edge* | *+10.137* | | | *−6.779* | *11* |
| k1,25 | +8.355 | +6.973 | +9.856 | −6.480 | 10 |
| k1,5 | +7.853 | +7.209 | +8.884 | −5.400 | 8 |
| k2 | +7.929 | +8.513 | +7.702 | −4.320 | 6 |
| k3 | +4.929 | +5.557 | +4.570 | −3.240 | 4 |
| k2 misma posición (4 %/3 %) | +17.189 | +17.869 | +17.010 | −8.028 | 16 |
| *Control k2 4 %/3 % sin edge* | *+14.399* | | | *−8.948* | *16* |
| Trailing reto 4R/2R / 8R/3R / sin trailing | +11.030 / +10.638 / +10.523 | | | | 12-13 |
| Fondeada con trailing (3/1, 5/2, 8/3, sin gestión) | +8.249 a +10.313 | | | | 10-11 |

- Casi todo el dinero sale de la estructura de la cuota (el control sin edge da +10.137 € frente a +11.066 €), como ya se vio el 25/10.
- k2 al 4 %/3 % aporta ~+2.800 €/año sobre su control, pero con P10 de −8.000 €, 16 cuotas al año y un edge que en 2023-26 es prácticamente cero. No es un sistema, es apalancamiento sobre ruido.

## Lectura
Confirma el veredicto del 25/10: el GER40 no vale como segundo sistema, y cambiar el stop o el trailing no lo arregla. Scripts y CSV en `analisis/2026-10-26-stop-trailing-ger40-scripts/` y en el PC en `cartera/stop_amplio/ger40/`.
