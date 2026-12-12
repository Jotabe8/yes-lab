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
- El remuestreo por semanas y el de días dan resultados distintos; falta decidir cuál es el correcto (ver abajo).
- No incluye noticias en fondeada, 30 días de activación ni símbolos distintos del US100.
