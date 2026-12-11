---
name: ger40-ema20
description: 26/10/2026: EA GER40_EMA20_v100 (retroceso EMA20 M30, NNFX) revisado y descartado: +0,15 R 2022-26 (diseño) pero −0,05 R/op fuera de muestra 2018-21
metadata:
  type: project
  modified: 2026-10-26T13:05:03.926Z
---
- Jorge creó `GER40_EMA20_v100.mq5` en otro proyecto (réplica de scalping_nnfx/coste_bajo.py; la tabla del LEEME es bruta, sin costes). Copia y scripts en el PC: `cartera\ger40_ema20\` (ema20_bt.py replica el EA minuto a minuto; anio_ema20.py = anio_segundo.py con HC=0 y tope diario −2,2 R).
- Resultado neto (spread + 0,05): 2022-26 FTMO +0,152 R/op (550 ops); **2018-21 Dukascopy −0,050** (444 ops; 2019 −33 R); 9/9 parámetros vecinos negativos en 2018-21. Corr. con ORB US100 +0,07. Mismo patrón que [[orb-ger40]] → no sirve como segundo sistema ([[segundo-sistema-busqueda]]).
- Año 2-Step 100K aparte (540 €): +5.900 € 2018-26 vs control sin edge +2.900 € (opera pocos días → poco efecto estructura).
- Bugs anotados en /mnt/project-files/analisis/2026-10-26-ger40-ema20.md (reinicio pierde entryAtr/beDone y contador, lastBar antes de CopyBuffer, sin tope de nocional para 1:15, sin guarda de pérdida diaria).
- Spread FTMO GER40 a las 10h: 0,6 (2022) → 1,4 pts (2025-26), similar a Dukascopy 2018-21.
