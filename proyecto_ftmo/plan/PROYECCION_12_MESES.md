# Proyección a 12 meses (actualizada el 17/11/2026)

Reparto decidido el 17/11: **3 cuentas FTMO 2-Step Swing 10K activas a la vez**, cada una con el ORB US100 v021
(2 %/2 %/1,5 %) y el ORB "en juego" V2 al 0,5 % dentro. Recompra a 71 € con cupón, sin reserva. Simulación
`segundo_sistema_v13/sim_v2_combinado.py` (4.000 caminos, 252 sesiones, secuencia 2022-26, recorte por margen de la
v021 incluido). Antes de impuestos. Las versiones anteriores (26/10 con GER40; 16/11 con 2 cuentas) están en `_Archivo`.

| Escenario (3 cuentas, 12 meses) | Media | Mediana | Peor 10 % | Mejor 10 % | Años negativos | Cuotas perdidas | Cuotas pagadas |
|---|---|---|---|---|---|---|---|
| Base, solo US100 | +6.320 € | +5.460 € | −1.170 € | +14.670 € | 16 % | 18,0 | ≈ 1.490 € |
| **Base, US100 + V2 (el plan)** | **+7.620 €** | **+6.660 €** | −680 € | +16.990 € | 13 % | 19,1 | ≈ 1.570 € |
| Pesimista, solo US100 | +4.590 € | +3.710 € | −1.700 € | +12.040 € | 23 % | 19,9 | ≈ 1.620 € |
| **Pesimista, US100 + V2 (referencia)** | **+5.700 €** | **+4.660 €** | −1.490 € | +14.140 € | 19 % | 21,5 | ≈ 1.740 € |
| Pesimista, V2 sin ventaja | +4.570 € | +3.540 € | −1.930 € | +12.370 € | 25 % | 22,8 | ≈ 1.830 € |

Base: US100 +0,07 R en reto y +0,15 en fondeada; pesimista: +0,04 y +0,10. V2 con su R neta de 2022-26 salvo donde
se indica.

## Comparación con el reparto anterior (pesimista)
| Reparto | Mediana | Peor 10 % | Cuotas pagadas |
|---|---|---|---|
| 2 cuentas US100 + V2 dentro, 3.ª de reserva (16/11) | +3.150 € | −930 € | ≈ 1.160 € |
| **3 cuentas US100 + V2 dentro (17/11)** | **+4.660 €** | **−1.490 €** | **≈ 1.740 €** |

Más mediana (+1.500 €) a cambio de un peor caso más profundo (−560 €) y ~580 € más al año en cuotas.

## El resto del plan
- **1-Step actual (v019):** sola; si se pierde, no se recompra.
- **Darwinex Zero (ORB US100 solo), primeros 12 meses** (Monte Carlo SILVER/GOLD de `yes-lab/darwinex/gold.py`, 45 €/mes y 535 € de la permanente ya restados):

| Darwinex, 12 meses | Media | Mediana | Peor 10 % | Años negativos | Coste |
|---|---|---|---|---|---|
| Base, sin permanente | +270 € | −50 € | −540 € | 53 % | 540 € |
| Base, con permanente | +1.010 € | +320 € | −1.075 € | 45 % | 1.075 € |
| Pesimista (costes ×2), sin permanente | +20 € | −280 € | −540 € | 67 % | 540 € |
| Pesimista, con permanente | +330 € | −530 € | −1.075 € | 61 % | 1.075 € |

  El primer año rinde poco: GOLD solo es posible desde el mes 9. En los años 2-3, de media ≈ +1.700 €/año con GOLD y
  ≈ +3.800 €/año con GOLD y permanente (base). **Total en media, 3 FTMO + Darwinex: ≈ +5.700-6.000 € (pesimista) o
  +7.900-8.600 € (base).** Las medianas no se suman: Darwinex opera la misma señal del US100.
- **Lucid Flex 50K (MNQ)** desde diciembre y **The5ers 10K** desde enero: solo US100 por ahora.
- Proyección de retiros mayo-octubre 2027 con todo el plan (14/11, 2 FTMO solo US100): media neta 6.950 €; con 3 FTMO
  y la V2 sería mayor, pero no está recalculada con Lucid y The5ers juntos.

## Lecturas
- La tercera cuenta activa sube la mediana, pero las tres operan la misma señal: un mal mes del US100 les pega a todas.
- Si la V2 no tiene ventaja, el plan queda como 3 cuentas solo US100 con algo más de cuotas perdidas (25 % de años negativos).
- Todo depende del US100: si su R real cae a 0, el plan entero se para por la regla SPRT del informe diario.
