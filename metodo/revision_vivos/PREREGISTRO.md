# Revisión de los 3 sistemas vivos con las puertas nuevas (29-11-2026)

Escrito antes de mirar ningún resultado nuevo. Pedido por Jorge tras el PR #68 (`metodo/hipotesis.py`).

## Datos
- ORB US100 y ORB en juego: `metodo/v14/base/*.csv` (una fila por día y mercado, 2012-26; `r` = R bruta del ORB
  v018 sin filtro, `rrango` = rango de apertura / media 14 días, `rvol` = volumen relativo).
  ORB US100 con el filtro vol p90 del EA (misma lógica que `metodo/filtro_vol/revisar.py`), coste 0,007 % del precio.
  ORB en juego = V2 (rrango ≥ 1,5) en GER40, UK100, JP225 y XAUUSD, costes de `metodo/v13/robustez_v2.py`.
- Reversión DZ: regla y costes de `darwinex/reversion_dz/reversion.py` en ES/NQ/YM (RTY fuera, como en P5), 2003-26.
- Factores diarios: rendimiento del NDX comprado (`datos_reversion_dz/NDX.csv`) y las R diarias de los otros dos sistemas.

## Predicciones del mecanismo (2 por sistema)
| Sistema | Fecha de publicación | I1 | I2 |
| --- | --- | --- | --- |
| ORB US100 (Zarattini y Aziz 2023) | 2023-05-01 | R neta crece de forma monótona con `rrango` (quintiles, prueba MR) | R neta crece de forma monótona con `rvol` |
| ORB en juego (Zarattini, Barbon y Aziz 2024) | 2024-03-01 | En los 4 mercados y TODOS los días, R neta crece de forma monótona con `rrango` | Días en juego − días con rrango < 1: diferencia con t ≥ 2 |
| Reversión DZ (Connors 2008; IBS) | 2009-01-01 | Con la misma salida, en todos los días con cierre bajista e IBS < 0,5, R crece de forma monótona al bajar el IBS (quintiles) | R crece de forma monótona con el VIX del día de la señal |

La prueba MR cuenta como implicación cumplida si p ≤ 0,05 (se convierte a t = Φ⁻¹(1 − p) para el embudo).

## Puertas (las de `embudo()`)
- Al menos una implicación cumplida (t ≥ 2).
- Posterior por origen ≥ 80 % (origen 'publicada').
- Alfa de expansión t ≥ 1,64 frente a NDX y los otros dos sistemas.
- Antes / después de publicar: aviso; se informa el ratio frente al 0,42 esperado.
- n_pruebas: los de cada estudio original (ORB US100 50, ORB en juego 10, reversión 10).

## Qué se hace con el resultado
Nada automático. Si un sistema vivo falla una puerta, se informa a Jorge con el detalle; parar o cambiar riesgo lo
decide él. No se ajusta ninguna regla para que pase (sin rescates).
