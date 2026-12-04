# Candidatas a cesta (clase b de la vigía)

Clase b = efecto × 0,42 entre 1× y 3× el coste, o t 2-3, con mecanismo comprobable en varios mercados. Se prueban
solo con el visto bueno de Jorge y por el camino de cesta preregistrada (`metodo/cesta.py`, METODO §10).

## b1 — Rebalanceo de ETF apalancados al cierre (vigía 04-12-2026)

- Fuente: Zhao, ago-2026, arXiv 2608.03703 ("Preying on Leveraged ETFs") y 2611.25762.
- Texto de la vigía: nocional ≈ AUM·L(L−1)·r_día; momentum 15:30-16:00 y reversión al día siguiente; variable =
  rebalanceo predicho / volumen de los últimos 30 min; QQQ, SPY, SOXX, IWM y acciones con ETF apalancado (NVDA,
  TSLA, MSTR); control con acciones sin ETF apalancado; operable en US100/US500; coste 1-2 pb; 60-100 ops/año; en
  Corea revierte el 70 %.
- **Lectura del paper (04-12, hilo de prueba):** 2608.03703 estudia los ETF apalancados de acción única de Corea
  (SK Hynix, Samsung, lanzados el 27-05-2026), no QQQ/SPY. No trae estrategia, pb por operación ni t. Dice que en
  EE. UU. el efecto de los complejos de índices es "modesto" y que su rebalanceo/volumen es 1-2 órdenes de
  magnitud menor; NVDA y AMD no cargan de forma significativa. La reversión del ~75 % es coreana. La ficha de la
  vigía mezcló el mecanismo con un efecto en índices de EE. UU. que el paper no muestra.
- Estado: probada el 04-12-2026 (`metodo/v25/`), ver resultado allí.

## b2 — Patrón en W del dólar en los fixings (vigía 04-12-2026)

- Fuente: SSRN 7388124 (sep-2026, autoría dudosa); mecanismo de Krohn, Mueller y Whelan (BoC SWP 2021-48; J.
  Finance 79(1), 2024): el dólar sube antes de los fixings de Tokio, BCE y WM/R (Londres) y revierte después.
- Texto de la vigía: 9 divisas mayores; Alpaca FXE/FXY/FXB/UUP 10-11 vs 11-12 ET, Dukascopy para otros fixings;
  operable en EURUSD/USDJPY/oro; coste 0,5-1 pb.
- Ya probado antes: v9-B (14-11) solo la pata "después del BCE" hasta el cierre NY (bruto +0,04 pb, DESCARTADA);
  reversión condicionada tras el fix de Londres (fix-londres, bruto ≈ placebo); gotobi (fix de Tokio en días
  5/10). Nuevo aquí: las patas ANTES de cada fix (comprar dólar) y después de Tokio y Londres sin condición, juntas.
- Estado: probada el 04-12-2026 (`metodo/v25/`), ver resultado allí.
