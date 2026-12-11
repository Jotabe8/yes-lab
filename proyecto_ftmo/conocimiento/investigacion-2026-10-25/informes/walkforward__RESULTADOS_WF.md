# Walk-forward ORB US100 (21/10/2026)

Simulador Python (`sim.py`) sobre US100.cash M1 de FTMO, 2021-10 → 2026-09 (1.287 sesiones).
Paridad con MT5: 100 % de días y dirección coinciden con ORB_AGR_backtest.csv y ORB_backtest_v16.csv; correlación del R 0,82–0,89.

## Config actual (OR 10 min, cuerpo 10 %, stop 15 % ATR D1, trailing 3R/1R)
| Año | PF | R medio |
|---|---|---|
| 2022 | 1,12 | +0,08 |
| 2023 | 1,18 | +0,12 |
| 2024 | 1,48 | +0,29 |
| 2025 | 1,18 | +0,12 |
| 2026 (ene-sep) | 1,17 | +0,11 |
Total: 1.191 ops, WR 32 %, PF 1,21, +0,143 R/op, peor DD 23,8 R.
Largos PF 1,28 / cortos PF 1,15.

## Walk-forward (IS 24 meses, OOS 6 meses, 336 combinaciones)
- Reoptimizando cada 6 meses: OOS PF 1,11, +0,065 R/op → optimizar EMPEORA.
- Parámetros fijos actuales en las mismas ventanas OOS: PF 1,28, +0,179 R/op.
- Las 336 combinaciones tienen R medio > 0 (mediana +0,12): el edge es amplio, no un pico.

## Monte Carlo FTMO 1-Step 10K (objetivo 10 %, pérdida máx. 10 % trailing, diaria 3 %, Best Day 50 %)
Coste extra realista 0,05 R/op (slippage en vivo medio ≈ 0,03 R):
| Riesgo | Pasa (OOS 23-26) | Pasa (solo 2025) | Ops medianas |
|---|---|---|---|
| 0,5 % | 76 % | 59 % | ~80 |
| 0,75 % | 65 % | 51 % | ~40 |
| 1,0 % | 60 % | 50 % | ~25 |
| 1,8 % (actual) | 40 % | 34 % | ~13 |
El trailing 3R/1R mejora la tasa de pase frente a sin trailing (1,8 %: 40 % vs 27 %), por la Best Day Rule.
