# Segundo sistema para diversificar el ORB US100: resultados (25/10/2026)

**Veredicto: ningún candidato vale como segundo sistema, y la prueba fuera de muestra debilita al GER40. Seguir solo con el ORB US100 v018.**

Informe completo y scripts en el PC: `Prop Firm Challenges\segundo_sistema\RESULTADOS_SEGUNDO_SISTEMA.md` (orb2.py, spread_ftmo.py, btc_mom.py, anio_segundo.py, mt5_*.py). MT5 usado solo en lectura.

Protocolo: parámetros fijos del US100, rejilla de 72 combinaciones, selección 2018-2023 / validación 2024-2026, coste = spread real + 0,05 R/op.

## ORB en otros mercados (R/op)
| Candidato | Bruto | Neto | Rejilla > 0 | Nota |
|---|---|---|---|---|
| Oro, apertura COMEX 08:20 NY (M1 FTMO 2018-26) | +0,092 | −0,002 (PF 1,00) | 15/72 | selección +0,010 → validación −0,029; 2026 −0,30 |
| Oro 09:30 NY (spread FTMO) | | −0,126 | | ya descartado |
| WTI 09:00-14:30 NY (FTMO 2021-26) | −0,020 | −0,154 | 0/72 | |
| Plata 08:25 NY | +0,015 | −0,393 | | el spread se come 0,15 R |
| US500 (spread FTMO 0,56 = 1,10× Duka) | | −0,053 | 24/72 | |
| US30 (spread FTMO 2,38 = 1,17× Duka) | | −0,067 | 2/72 | |
| Nikkei (spread FTMO 20,9 pts a las 09:10 Tokio = 3,2× Duka; umbral < 7) | | −0,256 | 0/72 | cerrado |
| BTC momentum intradía (Shen et al. 2022) | ≈0 | negativo en 16/16 | | FTMO solo tiene datos desde 10/2024 |
| ORB 09:30 NY en EURUSD / GBPUSD / USDJPY | | −0,072 / −0,118 / −0,009 | 31 / 0 / 51 de 72 | otro hilo |

## GER40 fuera de muestra (Dukascopy 2018-2021)
Bruto +0,044, neto −0,044, los 4 años negativos (spread parecido al de FTMO). Unido 2018-2026: −0,004 R/op (PF 0,99). Lo bueno del GER40 está concentrado en 2025-26. Pasa de "débil" a **sin edge estable**.

## Correlación con US100
Oro +0,005 diaria / +0,11 mensual; GER40 +0,02 / +0,05. Independientes, pero sin edge.

## Año FTMO 2-Step Swing 100K (cuota 540 €, 10.000 años)
Un sistema **sin edge** ya da ~+8.000-10.000 €/año en cuenta aparte: es la convexidad de la cuota (~10 cuotas/año), no edge. Hay que comparar con el control.
| Cartera | Neto medio/año | Control sin edge | Diferencia |
|---|---|---|---|
| Oro, cuenta aparte | +10.056 € | +9.812 € | +244 € (ruido) |
| Oro + US100 misma cuenta | +19.509 € | +19.285 € | +224 € |
| GER40 2018-26, cuenta aparte | +7.870 € | +8.285 € | −415 € |
| GER40 2018-26 + US100 misma cuenta | +20.790 € | +21.190 € | −400 € |
| GER40 2022-26, cuenta aparte | +13.328 € | | +4.400 € sobre control, periodo que no se repite |
Con 1:15, compartir cuenta obliga a bajar el US100 a 7,5× de nocional: cuesta ~3.300 €/año (17.528 → 14.227 € en esta simulación).
