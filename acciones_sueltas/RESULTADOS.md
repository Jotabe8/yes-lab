# Acciones sueltas P1 (06-12-2026): DESCARTADAS ambas reglas en el ajuste

486 acciones del S&P 500 (constituyentes actuales), Yahoo diario ajustado, ajuste 2016-2022. Fuera de muestra **sin abrir** (no hizo falta: no pasan el ajuste).
Salida completa: `salida_ajuste.txt`. Script: `prueba.py`. Reglas y criterios: `PREREGISTRO.md`.

| Regla | Ops/año | Bruto pb | Placebo pb (p95) | Exceso bruto | Coste | Exceso neto | t por días |
|---|---|---|---|---|---|---|---|
| A IBS<0,2, 1 día | 24.781 | 14,6 | 12,8 (13,4) | +1,8 | 7,5 | −5,7 | −0,3 |
| B decil 5 días más bajo, 5 días | 11.880 | 56,0 | 36,9 (38,6) | +19,1 | 13,5 | +5,6 | 1,96 |

- A: casi todo el bruto es la deriva alcista del universo (el placebo aleatorio gana 12,8 pb); la señal añade 1,8 pb, menos que el coste.
- B: el exceso bruto (19 pb) es 1,4× el coste, no 3×; t 1,96 < 2; con coste doble el neto pasa a −8. Además el universo son las acciones que hoy están en el índice: las que cayeron y luego rebotaron están sobrerrepresentadas, así que parte de ese +19 es sesgo de supervivencia.
- Veredicto preregistrado: ninguna pasa a P2. Nada que llevar a Darwinex por ahora.
- Lo que sí aprendimos: hay muchísimas señales (12.000-25.000 al año), el problema ya no son los datos sino que la ventaja diaria de acciones sueltas es menor que su coste.
