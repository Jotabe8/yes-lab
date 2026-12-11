# ORB US100 v019 (14/11/2026)

Único cambio frente al v018: tope de pausa del filtro de volatilidad.
- InpVolMaxPauseDays = 21 (días naturales sin abrir operación en la cuenta; 0 = como el v018)
- InpVolPauseRiskMult = 0.25 (riesgo de la operación forzada)
Mismo magic (261018) y mismos CSV (ORB_AGR_v018_*.csv): se puede cambiar en el gráfico sin duplicar la operación del día ni romper el informe diario.

## Prueba en el tester (MT5 de laboratorio, US100_FTMO = velas M1 reales de FTMO, 2022-01 a 2026-11, M1 OHLC, simulador 1-Step 10K)
| | v018 | v019 |
|---|---|---|
| Operaciones | 959 | 965 |
| Pausas > 30 días naturales | 2 (34 d ago-2024, 32 d may-2025) | 0 |
| Pausa más larga | 34 días | 22 días |
| R/año (forzadas al 25 %) | 34,6 | 34,2 |
| Balance final (depósito 1.000.000) | 1.017.854 | 1.017.667 |
957 operaciones comunes, mismo lado y misma R en todas. 8 operaciones forzadas o desplazadas en v019, 2 que solo hace el v018 (efecto dominó de las fases del simulador).

## Para ponerlo en la cuenta
Cambiar en fin de semana o antes de las 16:40 servidor: copiar el .ex5 a MQL5\Experts, quitar el v018 del gráfico, poner el v019 con los mismos inputs del v018 y comprobar en Expertos la línea de inicio.
