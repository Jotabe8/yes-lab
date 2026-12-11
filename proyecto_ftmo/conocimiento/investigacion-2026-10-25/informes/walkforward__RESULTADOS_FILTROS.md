# Mejoras del ORB US100: filtros pre-registrados (filtros.py, orb_feat.py) — 25/10/2026
ORB 2018-2026 (2.038 ops), coste extra 0,05 R/op. Selección 2018-22, validación 2023-26.
| Variante | R/año 18-22 | R/año 23-26 | maxDD R | 2020 R |
|---|---|---|---|---|
| Base | 6,1 | 27,7 | 51 | −26 |
| Vol: saltar si ATR% > p90 (252 días) | 8,8 | 32,2 | 45 | −15 |
| Vol: saltar si > p95 | 8,6 | 29,3 | 43 | −14 |
| Vol: medio riesgo si > p90 | 7,5 | 30,0 | 45 | −21 |
| Gap: saltar si |gap| > 1 ATR | 8,2 | 28,8 | 45 | −19 |
| Gap > 0,5 ATR | −3,0 | 19,6 | 48 | −22 |
| Solo a favor SMA50 | −0,5 | 24,1 | 41 | −17 |
| Solo largos | 7,2 | 20,1 | 27 | −12 |
| Rango > 0,5 / 0,35 ATR | 5,7 / 4,4 | 29,2 / 28,4 | 55 / 56 | −24 / −18 |
| Vol p90 + Gap 1 ATR | 9,9 | 31,4 | 45 | −11 |
Ciclo FTMO 2-Step 100K Swing (1 año, 2 %/1,5 %): base +18.304 € (P10 −1.809, 87 % positivo, 8,7 cuotas); Vol p90 +19.382 € (P10 −813, 89 %, 7,5 cuotas); Vol p90+gap +18.425 €. (Cuota 439 €, precio con promoción; con la tarifa de 540 € restar ~600-880 €: Vol p90 ≈ +18.700 €.)
Elegido: filtro de volatilidad p90 solo. Mejora los dos periodos con las tres variantes, recorta 2020 a la mitad, menos cuotas. Siguiente: implementarlo en una versión nueva del EA (sin tocar la del challenge en curso) y verificar paridad en MT5.

## Paridad EA v018 en MT5 (25/10/2026) — VERIFICADA
Tester: US100.cash M5, real ticks, 2021-10-01 → 2026-09-30, 100.000 $, 1:100, valores por defecto.
- Días saltados por volatilidad: MT5 163, Python 176; los 163 de MT5 están todos en Python. Los 13 de más en Python: 8 en dic-2021 (Python solo tenía historia FTMO desde 2021-01 y el percentil sale distinto) y festivos USA que el EA ya bloquea.
- Operaciones: 1.003 MT5 vs 1.044 sim con el mismo filtro; 1.000 días comunes; dirección 99,4 %; corr R 0,992; mediana ΔR −0,008. Las 53 solo-sim son festivos USA / días bloqueados del EA.
- MT5: PF 1,25 en R, +0,166 R/op. Trailing en fondeada funciona (532 ops al 1,5 %, 107 cierres por trailing con R > 1, máximo 7,9 R).
- Simulador de challenges del tester (orientativo, una sola trayectoria): 35 cuotas (17.115 $), 45 retiros (179.778 $), neto +162.663 $ en 5 años.
