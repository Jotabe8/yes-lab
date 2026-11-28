# Preregistro v21 · Ventajas propias en futuros CME no estudiados (28-11-2026, antes de ver resultados)

## Por qué
Jorge pidió una búsqueda amplia y propia en futuros (grano, energía, metales, divisas CME, tipos) para props de
futuros (Lucid/NinjaTrader, FTMO Futuros) o Darwinex Zero. Lección del proyecto: las búsquedas masivas no
encuentran ventajas del tamaño del ORB, así que aquí solo entran **hipótesis con mecanismo** (quién paga y por qué)
publicadas hace ≥ 2 años, pocas y fijadas antes de mirar.

**Restricción de lugar.** Lucid y FTMO Futuros obligan a cerrar antes de las 16:10-16:45 ET: no hay posiciones de
varios días. Lo operable es la **sesión**: entrar a la apertura de Globex (18:00 ET, granos 19:00 CT) y salir en la
liquidación del día (TAS o mercado). Por eso todo se mide **apertura → cierre de la misma sesión** (O→C de las velas
diarias de Yahoo), que además evita los saltos de los rolls de la serie continua.

## Ya descartado (no se repite)
ORB US100/MNQ (existe), ORB en juego crudo/oro (v13, en curso), inventario EIA del crudo (ruido), TSMOM 32 mercados,
tendencia D1 39 mercados, CTA (v12), paridad de riesgo ES+ZN+GC (PR #47), noche de futuros índices (PR #25), bonos de
fin de mes (PR #56), subastas del Tesoro (v4), carry cripto, tendencia cripto (v19). Mapa v17: 4.284 reglas diarias
en estos mismos datos (de ahí solo salió "RB lunes", ver H3).

## Triaje T0 (fuera antes de probar)
| Idea | Motivo |
|---|---|
| Prima del anuncio en bonos (Jones-Lamont-Lumsdaine 1998: ZN largo en NFP/IPC/FOMC) | 32 ops/año < 40 (P0); las réplicas ZF/ZB caen los mismos días y no suman independencia |
| Momentum intradía de la última media hora en materias primas (Baltussen et al. 2021) | Bruto esperado ≈ 0,08-0,10 σ de la media hora frente a coste ≈ 0,04 σ en GC: < 3× coste; además "momentum de cierre" ya descartado en índices |
| Informes USDA (WASDE) | La literatura no da dirección, solo volatilidad; la ruptura en el dato ya cayó en v9 (bruto 0,000 R) |
| Estacional de gas natural (inviernos) | Pocas ops con dirección estable; NG con el coste/vol más alto; sin mecanismo de pagador claro distinto de H2 |
| Diferenciales de calendario (roll en spread) | Haría falta la serie por contrato; no está en los datos y no es operable con la plantilla actual. Si H1 pasa, se pide |

## Datos
`datos_diversificadora/` (Yahoo, futuros continuos =F, diarios OHLC, 2000-08 → 2026-11-16). Ajuste **2001-2022**,
fuera de muestra **2023-2026** abierto una vez. Se excluyen las sesiones con Open = Close de la víspera (apertura
rancia de Yahoo, frecuente en granos) y con High < Low o precios ≤ 0; igual en regla y placebos.

## Regla común (sin optimizar)
- Entrada a la Open de la sesión; salida al Close (liquidación) de la misma sesión.
- 1 R = ATR20 = media de (High − Low) de las 20 sesiones anteriores (solo pasado).
- Stop a 1 ATR20 de la entrada: si el extremo en contra de la sesión lo toca → −1 R (con stop y salida al cierre la
  vela diaria basta: no hay ambigüedad de orden). Si no, R = lado · (Close − Open) / ATR20.
- Coste (CME tamaño estándar, Lucid/NinjaTrader): comisión 5 $ ida y vuelta + deslizamiento 1 tick en total
  (energía, metales, ZN, divisas) o 2 ticks (granos y ganado). coste_r = coste $ / (ATR20 · multiplicador).

| Mercado | tick | $/tick | mult. |
|---|---|---|---|
| CL, BZ | 0,01 | 10 | 1.000 |
| HO, RB | 0,0001 | 4,2 | 42.000 |
| NG | 0,001 | 10 | 10.000 |
| GC | 0,1 | 10 | 100 |
| SI | 0,005 | 25 | 5.000 |
| HG | 0,0005 | 12,5 | 25.000 |
| ZC, ZS, KE (centavos) | 0,25 | 12,5 | 50 |
| ZM | 0,1 | 10 | 100 |
| ZL | 0,01 | 6 | 600 |
| LE, HE | 0,025 | 10 | 400 |

## Hipótesis (3 pruebas; familia `v21-futuros` en el libro)
**H1 · Presión del roll de los índices de materias primas** (Mou 2010, "Limits to arbitrage and commodity index
investment: front-running the Goldman roll"). El S&P GSCI vende el contrato cercano y compra el siguiente del 5.º al
9.º día hábil del mes (BCOM del 6.º al 10.º); quien provee esa liquidez cobra. En la serie continua de Yahoo el
cercano en esos días es justo el que venden los índices (energía: vence después del día 15).
Regla: **corto** O→C en las sesiones 5.ª-9.ª de cada mes en **CL, BZ, HO, RB, NG** (energía, roll mensual).
Réplica informativa (no decide): GC, SI, HG, ZC, ZS, KE, LE, HE con la misma regla.

**H2 · Prima de riesgo climático en granos de verano** (prima por la incertidumbre de polinización/llenado que se
deshace en julio-agosto; documentado como estacional de "cosecha" desde hace décadas). Los coberturistas compran
seguro antes del verano; quien se lo vende cobra cuando el clima se resuelve.
Regla: **corto** O→C en todas las sesiones del 1-jul al 31-ago en **ZC, ZS**; réplica decisiva **ZM, ZL** (derivados
de la soja; deben ir en el mismo sentido). KE informativo (su cosecha es antes).

**H3 · Lunes en gasolina, versión de sesión** (subproducto del mapa v17: RB corto viernes→lunes, t 4,88 → 2,47 fuera).
No es una idea nueva ni hay datos nuevos (el mapa ya miró 2011-2026), así que **solo informa**: si la parte de la
sesión del lunes (operable en prop, sin el hueco del fin de semana) no conserva el efecto, se cierra para props de
futuros. Regla: **corto** O→C en las sesiones de lunes en RB; réplica HO, CL, BZ.

## Placebos (200 réplicas, mismas salidas)
- H1: corto en el mismo número de sesiones por mercado y año, sorteadas entre las sesiones 12.ª-20.ª del mes (fuera
  del roll).
- H2: corto en el mismo número de sesiones por mercado y año, sorteadas fuera de julio-agosto.
- H3: corto en el mismo número de sesiones por mercado y año, sorteadas entre martes-viernes.
Además: el motor sobre velas de paseo aleatorio (`sinteticos`) debe dar R ≈ 0.

## Criterios (H1 y H2 deciden; cartera de los mercados principales, 1 R por op)
1. Bruto ≥ 3 × coste y > p95 del placebo (2001-2022).
2. Neto 2001-2022 > 0 con t agrupado por semana ≥ 2,13 (3 pruebas) y costes ×2 > 0; ≥ 60 % de años positivos.
3. Mismo signo neto en ≥ 4/5 mercados (H1) o en ≥ 3/4 (H2: ZC, ZS, ZM, ZL).
4. 2023-2026 neto > 0 con t ≥ 1.
5. Si pasa 1-4 → P4: EV en LucidFlex 50K / FTMO Futuros y Sharpe del DARWIN con media recortada, corr con ORB < 0,3.
No hay más variantes: ni otras ventanas, ni otros días, ni otro stop. Lo que no pase se descarta (no queda en reserva).
