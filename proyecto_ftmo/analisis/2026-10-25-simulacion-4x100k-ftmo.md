# 1 año con 1 a 4 cuentas FTMO 2-Step Swing 100K (ORB US100 v018), cuota 540 € — 25/10/2026

Script `knowledge/investigacion-2026-10-25/scripts/cartera/anio_4x100k.py`, ejecutado en el PC con la serie real (`cartera/fv_R.csv` → `serie_v018_be.csv`, 1.810 ops 2018-01 a 2026-09; reto con trailing 3R/1R, R +0,074 neto; fondeada BE +2 R, R +0,154 neto). Reto 2 %, fondeada 1,5 %, coste extra 0,05 R/op, retiro cada 10 días hábiles al 80 %, cuota devuelta con el primer retiro, recompra inmediata al fallar. 10.000 años, bloques de 20 días. **Todas las cuentas ven las mismas operaciones**; cada una lleva su propio estado. Sin impuestos.
Validación: 1 cuenta con 439 € reproduce exactamente la cifra de referencia (+25.157 €, P10 −1.001 €).

| Escenario | Neto medio | P10 | Mediana | P90 | Años negativos | Cuotas pagadas | Caja peor momento (mediana / 10 % peor / 5 % peor) |
|---|---|---|---|---|---|---|---|
| 1 × 100K | +24.539 € | −1.894 € | +20.496 € | +55.220 € | 12,7 % | 7,8 = 4.224 € | −1.620 / −4.860 / −5.400 € |
| 2 × 100K | +49.079 € | −3.788 € | +40.991 € | +110.440 € | 12,7 % | 15,6 = 8.447 € | −3.240 / −9.720 / −10.800 € |
| 3 × 100K | +73.618 € | −5.682 € | +61.487 € | +165.661 € | 12,7 % | 23,5 = 12.671 € | −4.860 / −14.580 / −16.200 € |
| **4 × 100K (tope 400K)** | **+98.158 €** | **−7.575 €** | +81.983 € | +220.881 € | **12,7 %** | **31,3 = 16.894 €** (P90 44) | **−6.480 / −19.440 / −21.600 €** |
| 4, una nueva cada 20 días | +84.408 € | −7.226 € | +68.275 € | +194.964 € | 13,3 % | 28,1 = 15.149 € | −4.860 / −15.660 / −19.440 € |
| 4, una nueva cada 60 días | +56.741 € | −6.486 € | +44.976 € | +136.757 € | 15,0 % | 21,5 = 11.636 € | −2.700 / −11.340 / −14.210 € |

- Compradas a la vez, la correlación entre cuentas es 1,00: 4 cuentas = 4 veces una cuenta. La probabilidad de año negativo no cambia.
- Escalonar baja la correlación a 0,94 / 0,84, pero el neto cae sobre todo porque las cuentas tardías operan menos días dentro del año.
- 4 × 100K: ~22 retiros y ~7,8 fondeadas perdidas al año; ~31 compras de challenge al año (FTMO T&C 3.14.2 puede frenar compras "inusualmente altas").
- La caja necesaria (−19.440 € en el 10 % peor) supera con mucho el bankroll de 1.500 €.
