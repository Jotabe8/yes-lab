---
name: cambio-10k-v018
description: 08/11/2026: análisis y Monte Carlo de pasar la cuenta FTMO 1-Step 10K del v017 BUILD I al v018 (filtro volatilidad); recomendado cambiar al 1 %
metadata:
  type: project
---
**08/11/2026: análisis de pasar la 10K al v018** (analisis/2026-11-08-cambiar-10k-a-v018.md): único cambio de lógica = filtro de volatilidad; opcional, beneficio pequeño; si se cambia, en fin de semana, inputs 1-Step (InpModel 1, InpAccountSize 10000, 1 %, fondeada 0,75 %), quitar el v017 (magic distinto: no ve sus operaciones), revisar que el informe diario lea ORB_AGR_v018_live.csv. MC 08/11 (mismas trayectorias, desde 10.283 $, 1 %): pasar v017 57,4 % vs v018 60,8 % (+3,4 pp; +1 a +6,5 según período), ~2 días hábiles más; 1,25-1,5 % empeora. Recomendado cambiar. 08/11 Jorge pidió el v018 e inputs para cargarlo en la 10K — HECHO: v018 cargado en la 10K el 08/11/2026 19:04 servidor, v017 retirado; arranque verificado (1-Step, suelo 9376,10, riesgo 1 % = 100 $). Desde el 09/11 las ops de la 10K salen del v018 (magic 261018, CSV ORB_AGR_v018_live.csv). Ojo: los mensajes de arranque del v018 aún dicen "v0.17 / BUILD I" (cosmético).

Script: analisis/2026-11-08-mc-10k-v018-scripts/mc_v018_10k.py (datos en el PC: walkforward/orb_news_2018_2026.csv y orb_news_vol90.csv). Relacionado: [[plan-proxima-cuenta-ftmo]], [[orb-challenge-tracker]]

10/11/2026: el v018 no operó el 09/11 ni el 10/11 por el filtro de volatilidad (ATR% diario en percentil 99 y 100, límite 90). Sin fallo técnico: MT5 conectado, EA adjunto, push "Hoy no opera" enviados. Balance 10.283,14 $, suelo 9.376,10 $. Logs de Expertos en MQL5\Logs del PC (hora Madrid, decisión 15:40).
11/11/2026: tercer día sin operar por el mismo filtro (percentil 100). ATR% diario US100 10/11 = 3,14 % (máx. de 252 días); umbral p90 = 2,455 % (ATR14 ~685 pts). Estimación: no volvería a operar hasta ~25-27/11 si los rangos se normalizan. Subir InpVolPct a 95-97 no cambiaría nada (está en 100); la única alternativa es desactivar el filtro. Recomendado esperar (1-Step sin plazo).
16/11/2026: estudio del filtro de volatilidad (analisis/2026-11-16-filtro-volatilidad.md): días bloqueados −0,13 R/op (2018-26, ambos periodos negativos), percentil 99-100 −0,45 R/op; operarlos al 25-50 % resta. Recomendado no tocarlo. Última entrada 10K 06/11 → op forzada al 25 % el 27/11 si sigue filtrando.
