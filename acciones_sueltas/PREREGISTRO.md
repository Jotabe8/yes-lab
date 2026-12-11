# Acciones sueltas en CFD (Darwinex Zero Stocks & ETFs): prueba P1 de reversión diaria — preregistro 06-12-2026

**Objetivo (cómo se sabrá):** saber si hay una ventaja pequeña en acciones individuales que, con ~500 valores y
miles de operaciones, supere el coste de un CFD de acción. Solo P1; no se escribe ningún EA.

**Datos:** Yahoo diario ajustado (open, high, low, close), 2016-01 → 2026-12, constituyentes actuales del S&P 500
(sesgo de supervivencia hacia arriba: por eso el veredicto es el exceso sobre el placebo, que usa el mismo universo).

**Reglas (solo estas 2, n_pruebas = 2, sin tocar parámetros después de ver resultados):**
- A: IBS = (C−L)/(H−L) < 0,2 al cierre del día d → comprar al cierre de d, salir al cierre de d+1.
- B: rendimiento a 5 días en el decil más bajo del corte transversal al cierre de d → comprar al cierre, salir al cierre de d+5.
Solo largos (en CFD de acción el corto cuesta préstamo y no hay dato).

**Coste (idea Darwinex, sin confirmar swap):** 6 pb ida y vuelta (comisión 0,04 $/acción ≈ 2-3 pb por lado en una acción de 150 $ + horquilla)
+ financiación 1,5 pb por noche. Sensibilidad: coste ×2.

**Placebo:** mismos días, mismo nº de señales, acciones elegidas al azar del universo, 200 réplicas, mismas salidas.
**Medida:** exceso sobre placebo (pb por operación) y t por días (se promedia por día antes de calcular t).

**Ajuste 2016-2022. Fuera de muestra 2023-2026 se abre UNA vez** al final.

**Se descarta si:** exceso neto sobre placebo ≤ 0 en el ajuste, o exceso bruto < 3× el coste, o t (por días) < 2,
o OOS ≤ 0. **Pasa a P2 solo si cumple todo.**
