# Búsqueda sistemática de reglas intradía (ensayo y error controlado) — 24/10/2026
Mercados: US100, GER40, XAUUSD, EURUSD, GBPUSD, USDJPY (barras de 30 min, 2018-2026; GER40 2021-12 a 2026-05).
Regla: en cada media hora, mirar el movimiento de 30 min / 1 h / 2 h / desde el cierre anterior / del día anterior, con umbral (3 niveles),
seguirlo o ir en contra, mantener 30 min / 1 h / 2 h / hasta cierre. Retornos en ATR diario, netos de spread real + 0,01 ATR.
Protocolo: búsqueda 2018-2022 (GER40 hasta 2023-06), filtro 2023, holdout 2024-2026 abierto UNA vez solo para finalistas.

Resultados:
- 25.422 reglas evaluadas. Con t > 2 en búsqueda: 22. Con t > 3: 1.
- De las 22, siguen positivas en 2023: 7 (32 %; una regla al azar, 16 %).
- Holdout 2024-26 de las 7 finalistas: 3 positivas, ninguna con t > 2. Media +0,004 ATR/op (reglas al azar: −0,017; 0,1 % con t > 2).
| Finalista | Búsqueda | 2023 | Holdout | t holdout |
|---|---|---|---|---|
| XAUUSD 08:30 srv, seguir movimiento de 2 h, hasta cierre | +0,114 | +0,082 | +0,052 | 1,09 |
| USDJPY 01:00 srv, contra el movimiento de 1 h, hasta cierre | +0,089 | +0,106 | +0,064 | 1,19 |
| USDJPY 16:00 srv, seguir el día, 30 min | +0,019 | +0,003 | +0,021 | 0,94 |
| EURUSD 11:00, USDJPY 01:00 (2 variantes), USDJPY 15:30 | + | + | negativas | |
Veredicto: ningún sistema nuevo validado. Dos candidatas débiles (oro 08:30 y USDJPY 01:00) positivas en los tres periodos pero sin significación: solo seguimiento en demo/papel.
Patrón: lo que más aparece en la búsqueda es momentum en la apertura de cada mercado, la misma familia que el ORB.
