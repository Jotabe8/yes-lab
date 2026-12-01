# Informe v23 · ORB en juego en micro crudo MCL (y micro oro MGC) para props de futuros (01-12-2026)

Preregistro: `PREREGISTRO.md` (commit anterior a cualquier cálculo con coste CME). Script: `analizar.py`. Salida: `salida.txt`.

## Veredicto: DESCARTADO. El crudo no sirve tampoco en futuros. Se cierra sin rescates.

| | Ops | Bruto R | Coste R | Neto R (t semanal) | Costes ×2 | 2023-26 | Veredicto embudo |
|---|---|---|---|---|---|---|---|
| H1 MCL solo | 451 (31/año) | +0,274 | 0,167 | +0,107 (0,83) | −0,059 | −0,089 | DESCARTAR |
| H2 MCL + MGC (oro sin NFP/IPC) | 909 (62/año) | +0,261 | 0,163 | +0,098 (1,11) | −0,065 | +0,149 | DESCARTAR |

Predicciones del mecanismo: dosis por quintiles de rango relativo **no** es monótona (p 0,25 y 0,22); lado contrario < 0 sí;
2.ª mitad > 0 sí pero costes ×2 < 0. Según el preregistro, sin predicciones cumplidas no se pasa a P5, así que la H3
(cuenta Lucid MNQ + MCL) no decide nada y no se simuló.

## Por qué
- **El coste en futuros no es más barato en R.** El stop del V2 en crudo es corto: 0,15 × ATR ≈ 0,28 $/barril, es decir
  ~28 $ por contrato MCL. Comisión 2 $ + 2 ticks = 4 $ por operación son el 17 % del stop (0,167 R). En el CFD de FTMO
  eran ~0,22 R. Bajar de 0,22 a 0,17 R no basta frente a un bruto de +0,27 R (1,6× el coste; el método pide 3×).
- El crudo solo nunca tuvo evidencia propia: en v13 el t era 1,0. Ahora 0,83, con 2023-26 negativo y 8/15 años positivos.
- El micro oro MGC sale **más caro** que el CFD de FTMO (0,16 R frente a ~0,04-0,05 R): el oro del V2 debe seguir en CFD.
- Correlación con el ORB US100 ≈ 0 (+0,01), pero no hay nada que diversificar si el neto no es fiable.

## Lo que no se hizo (y por qué)
- No se probaron CL grande (1.000 barriles, comisión más diluida), otras horas ni otros umbrales: sería rescatar (regla del
  método y del preregistro). CL grande además da 1 contrato con 350 $ de riesgo: el tamaño no se puede ajustar.
- No hay fuera de muestra nuevo: 2023-26 ya se vio en v13.
- No hizo falta el M1 de FTMO del PC: el veredicto no depende de la fuente de datos (cae por coste).

Registro: clase B (coste) para V2 en MCL y MGC.
