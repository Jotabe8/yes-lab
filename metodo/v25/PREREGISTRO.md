# v25 — Preregistro de las dos candidatas a cesta de la vigía (04-12-2026)

Escrito y subido antes de correr nada sobre estas reglas. Jorge aprobó probarlas el 04-12-2026. Camino: cesta
preregistrada (`metodo/cesta.py`): los miembros se fijan aquí, entran todos y la cesta pasa `embudo()` entera como
una sola estrategia. Origen "publicada" (previa 5 %). Una prueba por cesta (n_pruebas = 2: dos cestas en el hilo).
No se toca ningún EA ni cuenta.

## En qué se diferencia de lo ya descartado

- Momentum de cierre US100 (25-10, `momentum-cierre`): última media hora siguiendo el signo del día, sin condición,
  solo CFD FTMO 2021-26 → cero. Aquí b1 solo opera los días con rebalanceo grande (|r| en el tercio alto de los
  250 días previos), añade la pata de reversión del día siguiente y usa 2011-26 (Dukascopy US100 y US500).
- v22 fin de día (rollover CFD) y Baltussen/Vidovich: otra cosa (horquilla al reabrir, no flujo de ETF).
- v9-B (dólar tras el fix del BCE hasta el cierre NY) y fix-londres (reversión condicionada al tramo previo): b2
  prueba las patas ANTES de cada fix (comprar dólar) y las de DESPUÉS de Tokio y Londres sin condición. La pata
  después del BCE no entra (ya probada).

Lectura del paper de b1 (04-12, antes de mirar datos): arXiv 2608.03703 es de Corea y dice que en EE. UU. el
efecto de índices es pequeño. Se prueba igual porque Jorge lo aprobó y es barato, con previa "publicada" sin rebaja.

## b1 — Rebalanceo de ETF apalancados al cierre (US100, US500)

Datos: `metodo/v9/datos` (M1 Dukascopy 2011-2026, precio medio + horquilla real, rejilla 07:00-17:00 NY).
- `C` = cierre de la vela 15:59 NY del día anterior; `r` = apertura 15:30 / C − 1 (lo que los ETF tienen que
  rebalancear: AUM·L(L−1)·r; el AUM cambia despacio, así que el tamaño lo da |r|).
- Día de flujo: |r| ≥ percentil 67 de |r| en los 250 días anteriores (sin mirar el futuro).
- **M1 / M2 momentum** (US100 / US500): entrada a la apertura de 15:31 en el signo de r, salida a la apertura de
  15:59. 1 R = 0,15 × ATR14 diario de días anteriores, stop a 1 R mirado vela a vela.
- **M3 / M4 reversión** (US100 / US500): el día hábil siguiente a un día de flujo, entrada a la apertura de 9:35 en
  contra del signo de r, salida a la apertura de 15:25. 1 R = 0,5 × ATR14, stop a 1 R vela a vela.
- Coste: media horquilla real en la entrada y en la salida (FTMO índices sin comisión). Costes ×2 en P2.

## b2 — W del dólar en los fixings (EURUSD, GBPUSD, USDJPY, XAUUSD)

Datos: M1 Dukascopy 2018-01 → 2026-10 del PC de Jorge (bid + columna spread; ask = bid + spread), 24 h.
"Comprar dólar" = vender EURUSD, GBPUSD, XAUUSD y comprar USDJPY.
- **T_pre**: comprar dólar 7:55 → 9:54 Tokio (fix 9:55 JST).
- **T_post**: vender dólar 9:56 → 11:55 Tokio.
- **E_pre**: comprar dólar 12:15 → 14:14 Fráncfort (fix BCE 14:15 CET).
- **L_pre**: comprar dólar 14:00 → 15:59 Londres (fix WM/R 16:00 Londres).
- **L_post**: vender dólar 16:01 → 18:00 Londres.
Horas locales con cambio de hora de cada sitio. Entrada a la apertura del minuto, salida a la apertura del minuto
final; compra a ask, venta a bid. 1 R = 0,25 × ATR14 diario de días anteriores, stop a 1 R vela a vela.
Comisión FTMO: 0,5 pb ida y vuelta en FX, 0,3 pb en oro. Cada pata × mercado es una operación al día.
Miembros de la cesta = las 5 patas (cada una con sus 4 mercados).

## Puertas (las de `embudo()`, sin cambiar nada)

- `embudo(ops, n_pruebas=2, corte_oos="2023-01-01", placebo=..., origen="publicada", riesgo=0.01/n_miembros)`.
- Placebo: misma entrada y salida con dirección al azar (200 semillas).
- Implicación preregistrada del mecanismo (P1 pide t ≥ 2 en al menos una):
  - b1: la pata de momentum en días de flujo rinde más que en el resto de días (diferencia, t).
  - b2: las patas "antes" (comprar dólar) rinden más que las mismas horas una semana sin fix… no hay semana sin fix;
    se usa la ventana desplazada 3 h (mismas patas 3 h más tarde): diferencia fix − desplazada, t.
- Fuera de muestra 2023-26 abierto una vez. Resultado por miembro solo para leer (no se quita ninguno).
- Si una cesta no pasa: familia cerrada (b1 "flujo de ETF apalancados en índices US", b2 "fixes de divisa", que ya
  estaba cerrada desde v9-B, queda cerrada también en sus patas previas).
