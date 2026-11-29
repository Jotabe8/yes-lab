---
name: orb-ger40
description: Estado y cifras clave del ORB GER40 (segundo EA, solo demo) a 25/10/2026 y por qué solo encaja en 2-Step
metadata:
  type: project
  modified: 2026-10-25T16:10:43.792Z
---
- ORB GER40 (EA `ORB_GER40_v100`, magic 261040): 1.012 ops 2021-12→2026-05, acierto 29 %, PF 1,11, +0,074 R/op bruto (+0,024 neto), DD 29 R bruto / ~50 R neto, corr con US100 0,017. Solo demo/forward.
- Recomendación vigente (informe del PC 25/10, copiado a knowledge/investigacion-2026-10-25/informes/cartera__RESULTADOS_GER40_SEGUNDO_EA.md): solo en 2-Step, al 0,5 del riesgo US100 (1 % reto / 0,75 % fondeada). 2-Step 100K: +28.938 €/año vs +23.048 € US100 solo (cuota 439 €). En 1-Step empeora y no cabe en el 3 % diario.
- **Why:** pendiente detectado 25/10: en Swing 1:15 los dos EA abiertos a la vez pueden sumar ~18× de nocional (> 15×); `InpMaxNotionalX` es por EA → repartir (p. ej. US100 9 + GER40 5), sin simular aún.
- **How to apply:** antes de añadirlo a la cuenta Swing, forward demo 4-6 semanas y simular el reparto de nocional con cuota 540 €. Resumen: /mnt/project-files/analisis/2026-10-25-orb-ger40-cifras.md. Ver [[plan-proxima-cuenta-ftmo]]
- 25/10/2026: Jorge aclara que el GER40 sería para una **cuenta distinta** a la del US100 (no cartera en la misma cuenta). Entonces cuentan las cifras del GER40 solo (1-Step 10K: +660 €/año, 71 % años positivos); falta simular GER40 solo en 2-Step 100K (requiere PC).
- Simulado 25/10 (`cartera/ger_solo_2step.py`, cuota 540 €): GER40 solo en 2-Step 100K al 2 %/1,5 % → +13.166 €/año medio, P10 −5.400 €, 78 % años positivos, 10,4 cuotas; sin edge daría +6.351 € (efecto estructura). US100 solo +22.449 €.

- **25/10/2026 tarde: prueba fuera de muestra 2018-2021 (Dukascopy) negativa** (neto −0,044 R/op, 4 años negativos; 2018-26 PF 0,99). Pasa a sin edge estable; no se recomienda como segundo sistema. Ver [[segundo-sistema-busqueda]].
