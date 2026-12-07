# Pendientes de la operativa en real

Actualizado el 06-12-2026. Sustituye la lista del 19-11 (vigilancia del ORB US100 en la 1-Step), ya cerrada: el SPRT
está en el informe diario y la comprobación diaria la hace `metodo/revisar_reglas.py` en lugar de la réplica del
Strategy Tester.

## Abiertos

| # | Tarea | Quién | Cuándo |
|---|---|---|---|
| 1 | Poner el login de B en `ea/vivo/cuentas.csv` (y la copia del PC, `estado_mt5\inventario\`) | Jorge avisa, Claude lo cambia | Arranque de B, 14-12 |
| 2 | Lo mismo para C | Jorge avisa, Claude lo cambia | Arranque de C, hasta el 21-12 |
| 3 | Al pasar de fase una cuenta: cambiar su `.set` y `fase_log` en `cuentas.csv` | Claude | Cuando FTMO dé el login nuevo |
| 4 | Revisión de la demo de reversión en Darwinex | Claude y Jorge | 16-01-2027 |
| 5 | Informes del ORB US100 a 50 y 100 operaciones | Claude | Hacia el 15-02 y el 17-05-2027 |

## Cerrados

- 19-11: vigilancia con SPRT del ORB US100 (PR #54) en el informe diario.
- 06-12: inventario de lo vivo y revisión diaria de reglas (PR #78).
- 06-12: el informe del PC cuenta cada posición de V2 una vez, aplica la regla de parada vigente de V2 (−10 R por
  cuenta, 232 operaciones contadas una vez) y los workflows de rondas cerradas pasan a `.github/archivo_workflows/`.
