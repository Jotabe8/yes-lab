# Segundo sistema descorrelacionado del ORB (19-12-2026) — escrito ANTES de mirar los resultados

Encargo de Jorge (19-12): (1) estresar Centinela y (2) buscar a propósito algo que gane cuando el ORB US100 pierde.
Datos: M1 del PC (`Prop Firm Challenges\sentry\cache\US100/US500/US30.pkl`, bid, hora servidor NY+7; Dukascopy hasta 2022, FTMO después en US100),
operaciones ya calculadas de Centinela (`sentry/01-ruido-limpio/ops_US100_trail.csv`, 2012-26; `Centinela_v002_con.csv`, EA en el tester 2021-26),
ORB v024 en el tester (`sentry/10-comparacion-v024/v024_ops.csv`, 2022-26) y réplica ORB v018 (`sentry/orb_ref.csv`, 2012-26),
operaciones reales (`/mnt/project-files/operaciones-live/ops_live.csv`). Nada se despliega: solo laboratorio.

## Parte 1 · Centinela (no se cambia ninguna regla ni parámetro)
| # | Prueba | Aprobado si |
|---|---|---|
| C1 | Deslizamiento real: medir el exceso de pérdida de los stops reales del ORB (mismo símbolo, stops de tamaño parecido) y el del EA con ticks | Se publica la cifra |
| C2 | Centinela con 0,5 pb por lado de deslizamiento extra sobre el coste del preregistro original | neto > 0 y t semanal ≥ 2,0 en 2012-26 **y** en 2020-26 |
| C3 | Fuera de muestra por años: 2012-2019 no los vio el autor | neto > 0 con t ≥ 2,0; ≥ 70 % de años positivos en 2012-26 |
| C4 | Días malos del ORB: R media de Centinela el mismo día que el ORB v024 pierde (2022-26) y que la réplica v018 pierde (2012-26); y en los 10 % peores meses del ORB | Complemento si la media en días perdedores del ORB ≥ 0 en las dos series. Si es < 0: "no protege" |
| C5 | Cuentas: probabilidad de que A (ORB 2 %) y C suspendan la fase 1 a la vez, con C = Centinela 0,5 % frente a C = ORB 2 % (remuestreo por bloques de 10 días con fechas comunes 2022-26) | Se publica la cifra |

## Parte 2 · Complemento que gane cuando el ORB pierde
No se abre una familia nueva a ciegas. Primero se mide (D1, descriptivo) en qué días pierde el ORB (hueco, IBS de ayer, ATR, día de la semana).
Candidato único, elegido por mecanismo y porque ya pasó P0-P5 en otro sitio: **reversión IBS de índices US** (ficha `darwinex/reversion_dz/PREREGISTRO.md`):
al cierre (15:58 NY), IBS = (C−L)/(H−L) < 0,20 y C < C de ayer → largo; sale al cierre del primer día con C > máximo de ayer o a las 5 sesiones; sin stop; R = mov/ATR20.
Lo nuevo es probarla **con las condiciones de FTMO** en US100, US500, US30 cash:
- vela diaria 9:30-15:58 NY construida con las M1 del PC; entrada y salida al precio de las 15:58;
- coste: 1 horquilla FTMO por operación (0,6 pb US100/US30, 0,8 pb US500) + swap 3 pb por noche (triple el miércoles) — el doble para el estrés;
- **R1 (reto/verificación)**: sin restricción de fin de semana. **R2 (cuenta fondeada Standard)**: FTMO obliga a cerrar antes de cualquier
  pausa de mercado > 2 h → se cierra el viernes a las 15:58 y no se reabre.
n_pruebas: 2 versiones × 3 mercados (la regla no se toca).

| # | Prueba | Aprobado si |
|---|---|---|
| H1 | R1, 3 mercados juntos, 2012-26, t agrupado por fecha de señal | neto > 0, t ≥ 2,6 |
| H2 | R1 en 2023-26 | neto > 0 |
| H3 | R2 (viernes fuera) | neto > 0, t ≥ 2,0 |
| H4 | Estrés coste × 2 (horquilla y swap) | neto > 0 |
| H5 | Complemento: correlación diaria con ORB v024 (2022-26) y v018 (2012-26) ≤ 0,15, y R media de la reversión en días perdedores del ORB ≥ 0 | ambas |
| H6 | Cuenta FTMO 2-Step (ORB 2 % + reversión a 0,3 % por mercado) frente a ORB 2 % solo: ganancia anual / peor racha | sube (se publica también P(aprobar 2 fases)) |

Si H1-H5 pasan, la propuesta a Jorge es añadirla en una cuenta (EA ReversionDZ_v001 ya existe; cambiaría solo el .set y un cierre del viernes en una vNNN).
Si falla cualquiera, se descarta para FTMO y queda solo en Darwinex (revisión 16-01).
