# Regla de parada del ORB en juego V2 en las cuentas A/B/C (fijada el 29-11-2026, antes del arranque de A)

Se aplica a ORB_EnJuego v005 (GER40, UK100, JP225, XAUUSD) al 0,5 % por operación, junto al ORB US100 v023, en las
FTMO 2-Step Standard 10K A, B y C. No cambia parámetros del EA. Se revisa en el informe diario.

## De qué datos sale
Serie v13 con coste FTMO real (GER40 0,0051 %, UK100 0,0079, JP225 0,0155, oro 0,0099), días en juego, 2012-26:
1.706 operaciones, ~116 al año, neto +0,22 R por operación, **σ 2,78 R** (2018-26: +0,14). Monte Carlo por bloques
de 20 operaciones (`calculos.py`).

## Lo que no se puede hacer: decidir si tiene ventaja en meses
Con σ 2,78 R, un SPRT entre +0,10 y 0 tarda más de 4 años en decidir. Y la caída no separa un sistema bueno de uno
muerto:

| Primer año (116 ops) | Ventaja real 0 | +0,10 R | +0,22 R |
|---|---|---|---|
| P(la suma toca −10 R) | 72 % | 61 % | 44 % |
| P(la suma toca −15 R) | 59 % | 46 % | 28 % |
| P(la suma toca −20 R) | 47 % | 33 % | 17 % |

Por eso la regla no intenta "detectar" la ventaja con la caída. Separa tres cosas.

## 1. Fidelidad (decide en semanas): parar V2 en todas las cuentas si
- abre en un símbolo, hora o lado que no toca, o en un día que no está en juego;
- cada semana, frente a la réplica del Strategy Tester con ticks FTMO (terminal de laboratorio, nunca el de la cuenta),
  hay 2 o más operaciones desparejadas de cada 10, o la R real se aparta de la réplica más de 0,15 R de media en 10
  operaciones (deslizamiento o llenados malos, sobre todo oro a las 8:30 NY);
- falla en silencio (un día en juego sin operación ni línea de log que lo explique).
Esto sí se puede medir pronto y es lo que más protege.

## 2. Presupuesto de pérdida por cuenta (protege al ORB US100 que comparte cuenta)
- V2 se **pausa en esa cuenta** cuando su suma de R desde que arrancó en ella llega a **−10 R** (−5 % del saldo
  inicial a 0,5 %). El ORB US100 sigue operando. Se cuenta cada cuenta por separado.
- No significa que V2 no tenga ventaja: con +0,22 R real pasa en el 44 % de los primeros años. Es un tope de
  dinero decidido de antemano para que V2 no se coma más de la mitad del 10 % de pérdida máxima de FTMO.
- El freno diario conjunto del 3 % del EA sigue igual.

## 3. Revisión de ventaja (tarda años)
- A las 232 operaciones reales de V2 (~2 años, contando una sola vez las operaciones repetidas en A/B/C): si la R
  media neta es < 0, V2 se retira de todas las cuentas. Antes de eso no se toca nada por resultados.

## Lo que no hay que hacer
- Cambiar umbral, stop o mercados por una mala racha: las rachas de 10-15 pérdidas son normales (gana 1 de cada 4).
- Reactivar V2 en una cuenta pausada por el presupuesto; sí puede entrar en una cuenta nueva.
