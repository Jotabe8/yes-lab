# ORB GER40 como segundo EA (25/10/2026)

Datos: ticks de GER40.cash de FTMO 2021-11 → 2026-05 (Documentos, 2,8 GB) pasados a M1, 1.120 sesiones,
spread mediano 0,8 puntos. Coste extra 0,05 R por operación, como en el resto del proyecto.
Scripts en `Prop Firm Challenges/cartera/`: `ger_ticks_a_m1.py`, `prep_ger_v2.py`,
`ger_fondeada_variantes.py`, `cartera_2step_ger.py`. Nada de esto es una recomendación de inversión.

## 1. Gestión en la fase fondeada: no hay que cambiar nada

| Gestión (1.010 operaciones) | R/op neto | PF | Peor DD |
| --- | --- | --- | --- |
| Challenge actual: trailing 3R/1R | +0,022 | 1,03 | 52 R |
| **Fondeada actual: BE a 2R, sin trailing** | **+0,032** | 1,05 | 74 R |
| Sin gestión | +0,007 | 1,01 | 86 R |
| BE a 1R | +0,001 | 1,00 | 80 R |
| BE a 3R | +0,021 | 1,03 | 81 R |
| Trailing 2R/1R | −0,011 | 0,98 | 47 R |
| Trailing 3R/1R + BE 2R | +0,024 | 1,04 | 47 R |
| Trailing 4R/1,5R | +0,035 | 1,05 | 65 R |

Las diferencias (±0,02 R) son menores que el error estadístico (unos 0,04 R con 1.010 operaciones).
La nota anterior de que el BE a 2R "probablemente resta" no se confirma: la fondeada actual está entre
las mejores. La diferencia de MT5 (+0,02 R en fondeada frente a +0,22 R en challenge) es ruido del periodo.

Lo que sí deja claro: **el edge del GER40 es fino**, +0,07 R bruto y +0,02-0,03 R después del coste extra,
con rachas de 50-80 R. Solo, no vale como EA.

## 2. Junto al US100 sí suma (FTMO 2-Step 100K)

Monte Carlo de 1 año, 10.000 simulaciones, bootstrap por bloques de 20 días sobre 2021-12 → 2026-05.
US100 al 2 % en reto y 1,5 % en fondeada; GER40 a una fracción de ese riesgo. Cuota 439 €, devuelta
con el primer retiro, retiros al 80 % cada 10 días hábiles, recompra ilimitada.

| Cartera | Neto medio/año | Mediana | P10 | P(neto > 0) | Cuotas/año |
| --- | --- | --- | --- | --- | --- |
| US100 solo | +23.048 € | +20.882 € | +1.548 € | 92 % | 7,8 |
| + GER40 al 0,25 | +25.063 € | +22.768 € | +2.642 € | 93 % | 8,1 |
| **+ GER40 al 0,5** | **+28.938 €** | +26.558 € | +4.018 € | 95 % | 9,2 |
| + GER40 al 0,75 | +34.676 € | +31.794 € | +6.436 € | 96 % | 11,2 |
| + GER40 al 1,0 | +38.497 € | +35.325 € | +6.107 € | 95 % | 13,9 |

Controles, para saber si suma por el GER40 o solo por arriesgar más:

| Control | Neto medio | P10 |
| --- | --- | --- |
| US100 solo con la misma volatilidad que + GER40 al 0,5 (riesgo ×1,12) | +25.596 € | +2.324 € |
| GER40 al 0,5 con su edge borrado | +23.539 € | +618 € |
| US100 solo con la misma volatilidad que + GER40 al 1,0 (riesgo ×1,41) | +32.035 € | +3.314 € |
| GER40 al 1,0 con su edge borrado | +28.695 € | +92 € |

El GER40 gana a subir el riesgo del US100 y, sobre todo, mejora el 10 % de peores años. Parte del valor
es la opción que da la estructura de la firma (más varianza con la pérdida limitada a la cuota), pero
sin su edge el P10 se hunde, así que el edge cuenta.

**Límites.** El edge del GER40 se mide en el mismo periodo que se simula (optimista). Solo 4,5 años
de datos FTMO. Sin regla de noticias en la fondeada Standard.

## 3. Recomendación

- **GER40 al 0,5 del riesgo del US100**: 1 % en reto y 0,75 % en fondeada, con la gestión actual
  (trailing 3R/1R en reto, BE 2R en fondeada). No se toca el código del EA.
- **Solo en 2-Step.** Con los dos stops el mismo día y deslizamiento de 1,5 R, la pérdida llega al 4,5 %:
  cabe en el 5 % diario del 2-Step, pero no en el 3 % del 1-Step (la cuenta actual de Jorge es 1-Step).
- Primero **forward en demo FTMO** 4-6 semanas con esos riesgos, comparando operación a operación con
  el simulador. Si la dirección coincide en más del 95 % de los días, pasarlo a los challenges 2-Step.
