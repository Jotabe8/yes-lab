# Preregistro — simulador fiel a FTMO (fase 1 del motor mejor)

Fecha: 12-12-2026. Alcance: solo código nuevo en `metodo/sim_ftmo/`. No toca `embudo.py`, `rapido.py` ni ningún EA.

## Qué se construye
`simulador.py`: cuenta FTMO 2-Step sobre la serie diaria de una estrategia, con tres cosas que `embudo.ftmo_2step` no tiene:
1. **Pérdida diaria y máxima dentro del día**, usando la peor excursión intradía de la operación (MAE en R), no solo el cierre.
2. **Días mínimos de operación** contados en días con operación (no en días de calendario).
3. **Coste real**: spread de la entrada de cada día (columna `spr` de las M1), no un coste medio.
Remuestrea **semanas** (no días sueltos) para conservar rachas. Mide `p_pasar` y `€ retirados por € de cuota`.

## Cómo se sabrá que está bien (criterios fijados antes de mirar resultados)
| # | Prueba | Aprobado si |
|---|--------|-------------|
| 1 | Paridad: la R bruta del cálculo de MAE coincide con `rapido.orb_r_python` en todos los días | diferencia máxima < 1e-9 |
| 2 | MAE ≤ 0 y R bruta ≥ MAE en todos los días operados | 100 % |
| 3 | Serie sin ventaja (R de signo aleatorio, mismo MAE) | `ev_cuota` ≤ 0 y p_pasar bajo |
| 4 | Serie sin riesgo intradía (MAE = min(R,0)) reproduce a `ftmo_2step` | p_pasar dentro de ±3 puntos |
| 5 | Efecto de las reglas nuevas en ORB US100 (informe, sin umbral) | se publica la cifra, sea la que sea |

La prueba 5 es descriptiva: no se ajusta ningún parámetro a su resultado. Reglas de firma fijas: reto +10 %, verificación +5 %, pérdida diaria 5 %, máxima 10 % estática, mínimo 4 días, fondeada 80 %.

## Fuera de alcance (fases siguientes, si Jorge las aprueba)
Noticias en fondeada, regla de 30 días de activación, comisiones por símbolo distintos de US100, ejecutor del embudo, P5 automático.

## Ampliación (12-12-2026, "hazlo todo" de Jorge): piezas C, D, E, F + reglas de firma
Criterios fijados antes de mirar resultados:
| Pieza | Aprobado si |
|---|---|
| Noticias fondeada (`aplicar_noticias`) | Un test con un evento a 1 min de la entrada quita la ganancia y no toca el resto |
| Activación 30 días (`max_dias_sin_operar`) | Devuelve el hueco máximo en días naturales; > 30 = serie no operable |
| C Preregistro (`preregistro.py`) | Rechaza fichas sin secciones, con < 2 predicciones u origen no válido |
| D Ejecutor | Sin preregistro válido devuelve DESCARTAR sin correr nada; con él encadena embudo, walk-forward, simulador y hueco |
| E P5 (`p5.py`) | Genera ops de Python con hora de salida y las pasa por `comparar_ops` |
| F Walk-forward | Elige con el pasado: con una variante buena y otra mala, solo opera la buena; con una mala no pasa |
