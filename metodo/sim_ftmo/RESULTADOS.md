# Resultados — simulador FTMO fase 1 (12-12-2026)

Datos: ORB US100, M1 2019-2026 (`metodo/v9/datos/US100_2019_m1.npz`), 1.829 operaciones, sin el filtro de volatilidad
ni el tope de 21 días del EA en real. Cuenta de 100 K y cuota 540 € (los valores por defecto de `ftmo_2step`):
las cifras en € sirven para comparar entre simuladores, no como previsión de las cuentas de 10 K de Jorge.

| Prueba (PREREGISTRO) | Resultado |
|---|---|
| 1 Paridad R bruta con `rapido.orb_r_python` | Pasa (test, dif < 1e-9, mismos 1.829 días) |
| 2 MAE ≤ 0 y R ≥ MAE | Pasa (test) |
| 3 Sin ventaja → EV ≤ 0 | Pasa (test, serie ±1 con media −0,25 R) |
| 4 Sin riesgo intradía reproduce `ftmo_2step` ±3 pt | Pasa con días sueltos: 42,6 % y 43,4 % (dos semillas) frente a 42,7 %. **No** pasa con bloques de semana (47,3 %): el remuestreo por semanas sube la probabilidad de pasar unos 4-5 puntos. Es una diferencia de modelado, no un fallo de código. |
| 5 Efecto de las reglas nuevas (descriptivo) | ver abajo |

## Prueba 5: P(pasar el reto) con el ORB US100
| Riesgo | `ftmo_2step` (criba actual) | Nuevo, solo cierre | Nuevo, con pérdida intradía |
|---|---|---|---|
| 1 % | 42,7 % | 48,6 % | 46,8 % |
| 2 % | 29,0 % | 30,8 % | 27,7 % |

Lectura: contar la pérdida intradía quita 2-3 puntos de probabilidad de pasar, más cuanto mayor es el riesgo. La criba
actual lo ignora y es algo optimista a riesgo alto. El ORB es poco sensible porque su MAE medio es −0,98 R y el stop
corta cada día. Todavía no está medido el efecto en estrategias con stops anchos o varias operaciones abiertas.

## Límites conocidos
- Coste = horquilla de la entrada ÷ distancia del stop; sin comisión (el US100 de FTMO no la cobra) y sin horquilla de salida.
- La serie es la del ORB en bruto con datos Dukascopy, más optimista (+0,146 R neta) que lo esperado en real (+0,07 R).
- El remuestreo por semanas y el de días dan resultados distintos; falta decidir cuál es el correcto.
- No incluye noticias en fondeada, 30 días de activación ni símbolos distintos del US100.

# Ampliación: C, D, E, F y reglas de firma (12-12-2026)
Tests: 9 en `tests/test_sim_ftmo.py`, todos pasan.

- **Noticias en fondeada.** Con el archivo `eventos.csv` (solo NFP/IPC de las 8:30) afecta a 4 de 1.829 operaciones del ORB
  y no cambia el EV. Limitación: no hay calendario de las 10:00 ni de las 14:00 (FOMC, ISM), que sí caen dentro de la
  ventana del ORB; sin él la cifra infraestima el efecto. Hace falta ese calendario antes de fiarse.
- **Activación 30 días.** El ORB US100 no tiene huecos de más de 5 días naturales: no aplica. La regla importa para
  estrategias de pocas operaciones al año.
- **D, ejecutor, con el ORB US100 (EJEMPLO_PREREGISTRO_ORB.md).** Preregistro OK, walk-forward OK (+0,18 R/op, t 2,51,
  100 % de años positivos), simulador OK (EV +6.697 € frente a +1.830 € del control), actividad OK. **Veredicto
  DESCARTAR** por una sola puerta: posterior 75 % con t 2,84 (hace falta 2,94 para 80 %), en 2019-2026 sin
  `t_historia`. Es coherente con cómo se aprobó el ORB (con historia larga); no es una regresión, pero muestra que el
  ejecutor es estricto y que hay que pasarle `t_historia` y `implicaciones` cuando existan.
- **E, P5 automático, con las 15 operaciones reales del US100 (ops_live.csv).** Los 8 stops emparejan al minuto y a
  0,01-0,06 R. No emparejan las ganadoras: el EA real sale antes (p. ej. +2,4 R a las 18:30 de servidor) y la
  simulación de Python sale siempre a las 15:55. La v018/v019 real lleva una lógica de salida (break-even) que el núcleo
  `rapido.py` no tiene. Veredicto P5: NO coinciden. No es un fallo del comparador: la simulación en M1 no es la del EA
  en real. (Corregido en la ampliación 2, abajo.)

# Ampliación 2: salida del EA real, FOMC, filtro de volatilidad y noticias de las 10:00 (12-12-2026)
Con el "hazlo" de Jorge. `dias_orb_us100(salida="ea", fomc=..., filtro_vol=True)` replica la v019: trailing (+3 R,
stop a 1 R del máximo, paso 0,1 R), cierre a las 13:59 NY los días FOMC (calendario `eventos.csv`, 110 FOMC) y filtro de
volatilidad p90 (aproximación: ATR de sesión en % del precio, 252 días; el EA usa la barra diaria del bróker; sin tope de 21 días).

- **P5 con las operaciones reales, antes y ahora.** Antes: 8 pares de 15, correlación −0,68. Ahora: 10 pares de 13 en
  Python y 15 reales, **correlación 0,997**, las horas de salida coinciden al minuto. Sigue marcando NO coinciden
  (77 % de pares, mínimo 90 %; 70 % con |ΔR| ≤ 0,1, mínimo 90 %). Quedan dos causas que no puedo cerrar sin ticks:
  (1) las ganadoras salen con +2,4 R reales frente a +3,2 R simulados el mismo minuto: el trailing del EA va tick a tick y
  el simulador por velas de un minuto; (2) 5 días donde el EA operó y el filtro aproximado de Python los saltó (o
  al revés). Con 15 operaciones reales es poca muestra para afinar más.
- **Modelo del EA (2019-2026):** 1.604 ops, R neta +0,107 (más cerca del +0,07 esperado en real que el +0,146 del modelo
  simple). P(pasar) 49 % a riesgo 1 % y 32 % a riesgo 2 %; retirado/cuota 13,7 y 8,7 (100 K, cuota 540 €).
- **Noticias en fondeada.** Con NFP/IPC/FOMC reales afectan a 11 de 1.604 ops. Para las de las 10:00, que no tengo
  en calendario, la **cota superior** (suponiendo noticia a las 10:00 todos los días): 97 ops (6 %) salen a ±2 min de las
  10:00 y el EV baja de +6.858 € a +5.753 € (riesgo 1 %) y de +4.138 € a +3.601 € (riesgo 2 %). Como las noticias de
  las 10:00 no caen todos los días, el efecto real es una fracción de eso. No invento fechas que no tengo.

# Ampliación 3: P5 contra el Strategy Tester real (12-12-2026)
Sin tocar el PC más que leyendo: el CSV del tester v019 con tope de 21 días sobre US100_FTMO (ticks reales de FTMO),
2022-2026.11, ya estaba en el repo (`metodo/pruebas/orb_v019/datos/v019_test_tope21.csv`, 965 ops).
La comparación por hora de salida (`comparar_ops`) empareja solo el 67 %, porque con el trailing la salida real y la
simulada difieren varios minutos. Para sistemas de una operación al día se añadió `p5.p5_por_dia` (empareja por día, mismos
umbrales de METODO P5).

| Criterio P5 | Resultado | |
|---|---|---|
| Pares ≥ 90 % de cada lado | 93 % de Python, 96 % del tester | pasa |
| R media ±20 % | +0,202 (Python) frente a +0,183 (tester): 10 % | pasa |
| Correlación de R ≥ 0,9 | 0,926 | pasa |
| ≥ 90 % de pares con \|ΔR\| ≤ 0,1 | 66 % | **falla** |

Lectura: el lado coincide el 99 % de los días y los stops coinciden a 0,03 R de media. El fallo es solo de las ganadoras: el
tester cobra de media algo menos que Python en las que activan el trailing (p. ej. +4,89 frente a +6,31 R), porque el
trailing real mira ticks y la simulación velas de un minuto, y los datos de precio no son los mismos (Python usa M1
Dukascopy, el tester ticks FTMO). Los 66 días que solo operan en Python y los 38 que solo operan en el tester vienen del
filtro de volatilidad aproximado. Veredicto estricto: no pasa por un criterio de cuatro; en la media y la dirección
la simulación es fiel. Convendría decidir si el umbral de 0,1 R es razonable para ganadoras de 3-6 R (aquí no se ha cambiado).

## Ampliación 4: tolerancia relativa en P5 por día (decidida por Jorge el 12-12-2026)
Regla fijada antes de medir: |ΔR| ≤ máx(0,1 R; 20 % de la R del tester). Una sola pasada, sin ajustar nada después.
Con el tester v019 (US100_FTMO): **81 %** de los pares dentro de tolerancia (mínimo 90 %; con la tolerancia absoluta, 66 %).
P5 por día sigue sin pasar por ese criterio; los otros tres pasan. El error es de ruido, no de sesgo: en las 244 ganadoras de
más de 1,5 R la diferencia media Python − tester es −0,01 R (mediana +0,33), y en conjunto +0,02 R. No se toca el umbral
otra vez: subirlo hasta que pase sería ajustarlo al resultado.
