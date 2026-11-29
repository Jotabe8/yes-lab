# ORB GER40: cifras (25/10/2026)

Fuentes: `knowledge/investigacion-2026-10-25/informes/cartera__RESULTADOS_GER40_SEGUNDO_EA.md` (copiado hoy desde el PC), `cartera__RESULTADOS_CARTERA.md`, `cartera__RESULTADOS_ANIO_MC.md`, y un recálculo hoy sobre `cartera/orb_ger_base.pkl` y `walkforward/orb_news_2018_2026.csv` del PC. Datos FTMO GER40.cash 2021-12 → 2026-05 (4,5 años). Coste extra del proyecto: 0,05 R/op.

## Sistema solo (config US100: rango 10 min desde 09:00 Fráncfort, stop 15 % ATR, trailing 3R/1R)
| | Bruto | Neto (−0,05 R) |
|---|---|---|
| Operaciones | 1.012 | |
| Acierto | 29,2 % (ganancia media 2,6 R) | |
| PF | 1,11 | ~1,03 |
| R/op | +0,074 | +0,024 |
| Peor DD | 29 R | 50 R (otras gestiones: 47-86 R) |
| Racha perdedora máx. | 16 | |
| MT5 real ticks | 937 ops, PF 1,16, +0,107 R/op; paridad dirección 99,7 %, corr R 0,885 | |

Por año (R/op bruto / neto): 2022 +0,060 / +0,010 · 2023 +0,006 / −0,044 · 2024 +0,043 / −0,007 · 2025 +0,132 / +0,082 · 2026 (ene-may) +0,215 / +0,165. Bruto positivo todos los años; neto, dos años en negativo.

Concentración: el 10 % de mejores operaciones suma 5,3 veces el R total (el resto pierde en conjunto).

## Correlación con US100
R diario 0,017 (928 días con ambos); mensual 0,05; por año entre −0,17 y +0,08. Independientes.

## Efecto en challenge e ingresos
**1-Step 10K (cuenta actual, 1 año, 2021-12→2026-05):** GER40 solo +660 €/año (71 % años positivos) vs US100 solo +1.298 € (88 %); cartera US100 0,75 % + GER40 0,5 % +1.047 € (87 %). P(pasar) desde balance actual: US100 0,75 % 59 % → +GER40 0,5 % 55 %. **Empeora.** Además no cabe: dos stops el mismo día con deslizamiento 1,5 R = 4,5 % > 3 % diario del 1-Step.

**2-Step 100K (próxima cuenta; US100 2 % reto / 1,5 % fondeada, cuota 439 €, sin Consistency):**
| Cartera | Neto medio/año | P10 | P(>0) | Cuotas/año |
|---|---|---|---|---|
| US100 solo | +23.048 € | +1.548 € | 92 % | 7,8 |
| + GER40 al 0,5 (1 % / 0,75 %) | +28.938 € | +4.018 € | 95 % | 9,2 |
| + GER40 al 1,0 | +38.497 € | +6.107 € | 95 % | 13,9 |
| Control: US100 con riesgo ×1,12 (misma volatilidad que +0,5) | +25.596 € | +2.324 € | | |
| Control: GER40 0,5 sin edge | +23.539 € | +618 € | | |
Aporte propio del GER40 al 0,5: ~+3.300 €/año sobre subir riesgo al US100, y sobre todo mejor P10. Optimista: edge medido en el mismo periodo que se simula; cuota real 540 €, no 439 €.

## Reglas FTMO
- **Consistency** (1-Step, mejor día ≤ 50 % del beneficio): el GER40 la empeora (ganancias muy concentradas). En 2-Step no aplica.
- **Diaria:** 4,5 % peor caso → solo 2-Step (5 %).
- **Swing 1:15 (margen = 15× cuenta):** nocional por operación (riesgo / stop): GER40 1 % → 5,1× mediana, 7,0× p90; US100 2 % → 7,4× mediana, 10,8× p90. Si ambas están abiertas a la vez (GER40 sigue hasta 17:25 y US100 entra ~15:40 Madrid), suma ~12,5× mediana y ~18× en días de stop estrecho: **supera 1:15**. `InpMaxNotionalX` es por EA y no ve el margen del otro. Hay que repartir: p. ej. US100 = 9 y GER40 = 5 (recorta lotes en días de stop estrecho; no simulado).
- **Noticias:** Swing exenta de la regla ±2 min en fondeada.

## Pendiente antes de usarlo
1. Forward en demo FTMO 4-6 semanas (1 % / 0,75 %), dirección ≥ 95 % igual al simulador.
2. Simular el reparto de nocional (9 + 5) con cuota 540 €.

## GER40 en una cuenta 2-Step 100K propia (separada del US100) — añadido 25/10 16:35
Script `cartera/ger_solo_2step.py` (misma mecánica que `cartera_2step_ger.py`; reproduce el US100 solo en +23.048 €). 1 año, 10.000 simulaciones, 2021-12→2026-05, cuota 540 €. Aproximación: serie del reto (trailing) también en fondeada.
| Cuenta | Neto medio/año | Mediana | P10 | P90 | P(>0) | Cuotas/año | Días a fondeada |
|---|---|---|---|---|---|---|---|
| US100 2 % / 1,5 % (referencia) | +22.449 € | +20.259 € | +708 € | +46.889 € | 91 % | 7,8 | 37 |
| GER40 2 % / 1,5 % | +13.166 € | +10.421 € | −5.400 € | +35.201 € | 78 % | 10,4 | 47 |
| GER40 1,5 % / 1 % | +8.190 € | +6.214 € | −4.320 € | +23.498 € | 73 % | 6,5 | 64 |
| GER40 1 % / 0,75 % | +4.089 € | +1.883 € | −2.700 € | +14.663 € | 59 % | 3,8 | 97 |
| Control: GER40 2 %/1,5 % sin edge | +6.351 € | | −7.560 € | | 62 % | 12,2 | |
Lectura: casi la mitad del resultado al 2 % sale de la estructura de la firma (pérdida limitada a la cuota), no del edge; el aporte propio del GER40 es ~+6.800 €/año, medido en el mismo periodo (optimista). Una cuenta aparte evita el problema de margen 1:15 y de pérdida diaria combinada.
