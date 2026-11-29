---
name: orb-challenge-tracker
description: Dónde está el dashboard "ORB Challenge Tracker" de la cuenta FTMO y cómo se actualiza
metadata:
  type: reference
  modified: 2026-10-25T09:07:36.599Z
---
- "ORB Challenge Tracker" = dashboard de la cuenta FTMO 1-Step 10K (…8006): https://claude.ai/artifact/HaWMtwyAkxRPP1Hcu92k8i (tipo Dashboard, creado en el proyecto antiguo el 13/10/2026). Cuando Jorge pide "el artefacto de cómo va la cuenta FTMO", es este.
- Se rellena por su base de datos (ArtifactData): datasets `challenge_trades`, `challenges`, `payouts`, `plan`, `demo`, `backtest`, `tester`, `simulacion`, `nnfx` (CSV subidos como assets) y la página en `files/index.html`. Para añadir operaciones: subir CSV nuevo (asset) y actualizar `url`/`updated` del dataset.
- Estado a 25/10/2026: datos al día hasta la operación 6 del 23/10 (balance 10.137,43 $). Fuente: estado-proyecto.md y `Tracker - Plan 12 meses.xlsx` del PC. **29/10/2026: añadidas las ops 7-9** (26/10 −102,64 $, 27/10 −101,80 $, 28/10 +30,10 $ cierre FOMC) → balance 9.963,09 $; 30/10: añadida op 10 (29/10 corto −97,06 $, −0,98 R) → balance 9.866,03 $; 04/11: añadidas ops 11 (3/11 −9,70 $, cierre por hora) y 12 (4/11 +222,13 $, +2,24 R) → balance 10.078,46 $; 05/11: op 13 (venta, trailing, +297,64 $, +2,96 R, sacada de MT5 del PC por Remote Control antes del informe) → balance 10.376,10 $; 06/11: op 14 (6/11 largo, stop, −92,96 $, −0,93 R; stop inicial 27012,40 = entrada − 11438 pt) → balance 10.283,14 $, suelo 9.376,10 $ (máx. 10.376,10 − 1.000); asset actual /_blob/bd0122494981e4ab37dfb4a25f1f203a (dataset challenge_trades v9). La página (doc `files/index.html`, campo `text`) ya calcula suelo y Consistency sola: solo hace falta subir el CSV. Stop inicial de 8 y 9 calculado desde la distancia en puntos del informe. Fuente de nuevas ops: correos "EAs funcionando" en Gmail (informe diario del PC).
- 25/10/2026: la tarjeta "Best Day Rule" pasó a "Consistency (FTMO)" (mejor día ≤ 50 % del beneficio total neto; estados NO FRENA/FRENA antes del objetivo, CUMPLE/NO CUMPLE AÚN después).
- Relacionado: [[prop-firm-challenges]], [[ea-artefacto]]
