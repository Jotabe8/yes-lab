# Preregistro v23 · ORB en juego (V2) en futuros CME de materias primas para props de futuros (01-12-2026)

Escrito antes de calcular nada con costes CME. Petición de Jorge (01-12): mirar si el crudo, que quedó fuera del
V2 en CFD por la horquilla de FTMO (0,089 %), sirve en micro futuros MCL para una prop de futuros tipo Lucid
(cierre diario obligatorio, NinjaTrader, sin MT5).

## Qué ya se sabe (honestidad: no es una prueba virgen)
- v13 (PR #48) usó todo 2012-03 → 2026-11. En crudo, V2 dio bruto +0,27 R y neto +0,13 R **t 1,02** con un coste
  de 0,05 % (≈ 0,035 $/barril a 70 $). El coste CME de abajo es parecido, así que **se espera que el crudo solo NO
  tenga evidencia propia suficiente**. No hay fuera de muestra nuevo: los datos 2023-26 ya se vieron en v13.
- La ventaja de v13 es de la cartera (5 mercados); ningún mercado pasaba solo.
- Por eso la pregunta útil no es "¿el crudo tiene ventaja?" sino "¿añadir MCL (y MGC) a la cuenta de futuros del
  ORB MNQ sube lo que se cobra, contando la suerte de haber mirado?".

## Datos y regla (idénticos a v13, sin tocar nada)
Operaciones de `metodo/v13/datos/USOIL_*.csv` y `XAUUSD_*.csv` (M1 Dukascopy precio medio; el CFD sigue al futuro
del mes cercano y la operación es intradía, así que el camino del precio es el del futuro). Crudo: apertura 9:00 NY,
rango 10 min, entrada min 10, stop 0,15 ATR(14) de sesión, salida 14:25 NY (antes de la liquidación 14:30). Oro:
8:20 → 13:25 NY. En juego = rango ≥ 1,5 × media de 14 días. Ningún parámetro nuevo.

## Coste CME por operación (ida y vuelta)
- **MCL** (100 barriles, tick 0,01 $ = 1 $): comisión + tasas 2,00 $ + 1 tick de horquilla + 1 tick de
  deslizamiento = **4 $ por contrato = 0,04 $/barril**. Costes ×2 = 0,08 $/barril.
- **MGC** (10 onzas, tick 0,10 $ = 1 $): 2,00 $ + 2 ticks = **4 $ = 0,40 $/onza**. ×2 = 0,80.
- Oro en futuros **sin días de NFP e IPC** (entrada 8:30 = minuto del dato; regla ya usada en el EA V2 v003).
  Fechas: `busqueda-v9/eventos.csv`.

## Hipótesis (solo estas 3)
- **H1** MCL solo.
- **H2** materias primas CME: MCL + MGC (1 R cada operación).
- **H3 (uso real)** cuenta LucidFlex 50K: ORB MNQ (350 $) + la pata de H2 a la mitad de riesgo (175 $/op), contra
  el ORB MNQ solo. Mismo simulador que `lucid-mnq/lucid_sim.py` (reglas Lucid 14-11, contratos enteros, tope
  20/30/40 micros en total, consistencia 40 %, 2022-26 y 2018-21).

## Criterios (fijados ahora)
- **A. Evidencia propia** (H1 y H2): `embudo()` estándar con `origen="publicada"`, `familia="orb_en_juego"`,
  t agrupado por semana. Pasa si el embudo pasa (incluye posterior ≥ 80 %, que pide t ≈ 2,94).
- **Predicciones del mecanismo** (deben cumplirse aunque A falle, si no se cierra todo):
  (1) dosis: R neta creciente por quintiles de rango relativo en todos los días ORB (monotonía MR, p ≤ 0,05);
  (2) lado contrario en días en juego < 0; (3) 2.ª mitad (2019-07+) > 0 y costes ×2 > 0.
- **B. Uso real** (H3): EV/año de la cuenta con la pata **recortada** (media neta − (t_req − 1,64)·ee, t_req del
  libro) mayor que el MNQ solo, en 2022-26 y en 2018-21. Informativo: con la pata a media 0 (cuánto cuesta si no
  hay ventaja).
- **Decisión:** MCL (o MCL+MGC) pasa a P5 (port a NinjaTrader) solo si pasa B y las predicciones del mecanismo.
  Si no: se cierra crudo/oro en futuros para el V2, sin rescates (ni otros umbrales, ni otras horas, ni CL grande).
