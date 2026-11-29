# Preregistro v22 · Reversión de fin de día en índices fuera de EE. UU. (29-11-2026, antes de ver los datos)

## Origen y por qué
Ronda pequeña pedida por Jorge el 29-11: un paper reciente (2024-26) sobre la apertura o el cierre de índices,
llevado a mercados de FTMO que el paper no estudió. Es la única combinación que ha dado algo en el registro
(ORB en juego, reversión DZ).

**Paper:** Baltussen, Da y Soebhag, *End-of-Day Reversal* (versión sep-2026, muestra 1993-2024, solo acciones de
EE. UU.). El recorrido desde el cierre de ayer hasta las 15:00 (ROD3) se revierte en la última media hora
(15:30-16:00): perdedores suben, ganadores bajan, 3,6 pb por día t 11 ponderado por capitalización. Mecanismo:
presión pasajera de compras minoristas "comprar la caída" y menos ventas en corto cerca del cierre. Se revierte
del todo a la mañana siguiente. El paper no prueba índices ni otros países.

**Lo ya visto (cuenta como intento de la familia):** momentum de la última media hora en US100 (PR #6, 25-10):
sin bruto en 2018-26; en 2024-26 el momentum dio −2,6 pb t −2,5, es decir, reversión. Por eso EE. UU. queda
como informativo y **no decide**. La cartera que decide son 3 mercados que nunca se han mirado en esta ventana.

## Mercados, cierre al contado y coste FTMO por operación (% del precio, tabla v3 medida en MT5)
| Mercado | Dukascopy | Zona | Cierre contado | Coste |
|---|---|---|---|---|
| GER40 | deuidxeur | Europe/Berlin | 17:30 | 0,0052 |
| UK100 | gbridxgbp | Europe/London | 16:30 | 0,0079 |
| JP225 | jpnidxjpy | Asia/Tokyo | 15:00 (15:30 desde 05-11-2024) | 0,0157 |
| US100 / US500 (informativo) | usatechidxusd / usa500idxusd | America/New_York | 16:00 | 0,0049 / 0,0049 |

## Regla (la del paper trasladada al índice, sin optimizar)
Precio medio (bid+ask)/2 de M1 Dukascopy 2012-01 → 2026-11, hora local. `Tc` = cierre al contado.
- `C0` = cierre de la vela `Tc−1` del día hábil anterior. `ROD` = precio a `Tc−60` / `C0` − 1 (se salta
  `Tc−60…Tc−30`, como el ROD3 del paper).
- A `Tc−30` se entra **contra** el signo de `ROD`. Salida al cierre de la vela `Tc−1`.
- Stop de protección 1 R = 0,15 × ATR(14) de la sesión (días anteriores), vela a vela, huecos a la apertura de la
  vela. Una operación al día y mercado, 1 R.
- Coste = tabla × precio de entrada / distancia del stop (en R). Costes ×2 como robustez.

**Variantes (solo estas 2):**
- **V1 (principal):** todos los días.
- **V2:** solo días con |ROD| / (ATR/C0) en el tercil superior, con el corte calculado solo con días anteriores
  del mismo mercado (ventana creciente, mínimo 120 días).

## Criterios (todos a la vez). V1 decide con listón 2,64; V2 solo puede pasar con 2,81 (2.ª prueba)
Cartera = GER40 + UK100 + JP225; t por semana (suma semanal de R), como el embudo desde el PR #52.
1. t neto ≥ listón en 2012-2026.
2. Segunda mitad (2019-07 → 2026-11) neto > 0 **y** 2023-2026 neto > 0.
3. Costes ×2 neto > 0.
4. **Placebo de hora:** la misma regla a media sesión (señal hasta `Tc−210`, operar `Tc−180…Tc−150`) da un bruto
   menor que la mitad del bruto principal.
5. **Placebo de lado:** seguir el recorrido (lado contrario) da < 0 neto.
6. Al menos 2 de los 3 mercados con neto > 0.
7. Correlación diaria con el ORB US100 v018 (serie_v018_be.csv) < 0,3.

Si no pasa: clase en el registro (A sin bruto, B coste, C potencia, D cae en la 2.ª mitad), **sin rescates ni
umbrales nuevos**. Si pasa: P4-P6 del embudo y decide Jorge.

## T0
~250 ops/año por mercado (V1) → ~10.000 ops en 14 años en la cartera. Con σ ≈ 0,6-0,8 R (30 min frente a un stop
de 0,15 ATR) el mínimo detectable con t 2,64 y potencia 80 % es ≈ 3,5 × 0,8 / √10.000 ≈ 0,03 R: pasa T0 de
potencia. **Riesgo claro de clase B:** el coste es ≈ 0,03 R en GER40, 0,05 R en UK100 y 0,07 R en JP225, y el
efecto del paper es de pocos pb. Se espera más probable B que F; se prueba porque es barato (un workflow).
