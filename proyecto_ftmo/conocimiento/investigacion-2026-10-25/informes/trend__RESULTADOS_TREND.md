# Trend following multiactivo (tsmom.py) — resultados preliminares 24/10/2026
Reglas fijas de la literatura: A = media de signos 1/3/12 meses (Hurst-Ooi-Pedersen); B = 20/60 días. Rebalanceo semanal, tamaño por volatilidad, cartera a vol 10 %.
Costes: medio spread por rotación (FX 1 pb … cripto 10 pb) + recargo de financiación CFD 2-3 %/año sobre nocional (cripto 10 %).

## Universo preliminar (17-19 mercados: energía, metales, FX Yahoo, índices FTMO/Dukascopy parciales), 2010-12 → 2026-05
| Regla | Sharpe bruto | Coste anual | Neto @10 % vol | maxDD | 2014 | 2022 |
|---|---|---|---|---|---|---|
| A (1/3/12 m) | 0,15 | 4,2 % | −3,1 %/año, Sharpe −0,23 | −51 % | +11 % | −9 % |
| B (20/60 d) | −0,13 | 3,6 % | −5,4 %/año, Sharpe −0,47 | −65 % | +5 % | −1 % |
Cerrar los fines de semana empeora ambas (más costes, se pierden los huecos a favor).

Auditoría 2022: pesos y signos correctos (largo petróleo y USDJPY, corto índices); ganó en energía y USDJPY pero perdió en cobre, plata, oro y FTSE. Sin bonos (FTMO no los ofrece) falta el mayor contribuidor histórico del trend following.
Datos FX de Yahoo con huecos (60 días sin dato en 2022): se repetirá con el universo completo de Dukascopy cuando acabe la descarga.

## VEREDICTO FINAL (universo completo Dukascopy, 32 mercados, 2010-2025) — 24/10/2026
| Regla | Sharpe bruto | Coste CFD/año | Neto @10 % vol | maxDD |
|---|---|---|---|---|
| A 1/3/12 m, mantiene fines de semana | −0,05 | 6,1 % | −7,0 %/año | −72 % |
| B 20/60 d, mantiene | −0,03 | 6,0 % | −6,7 %/año | −70 % |
| Cerrando fines de semana (ambas) | −0,05 / −0,03 | 11 % | −11 %/año | −85 % |
Contribución bruta (A): índices −1,44 %/año, FX −0,57 %, metales +0,43 %, energía +0,12 %, agrícolas −0,18 %, cripto +1,09 %.
Sanidad por mercado (signo de 12 meses, sin costes): Sharpe medio 0,08 (de −0,35 a +0,58; mejor BTC, soja, trigo, oro). Los datos y la lógica están bien: el efecto es débil en 2010-2025 sin bonos.
DESCARTADO para FTMO: sin edge bruto y con costes de CFD del 6-11 % anual.
