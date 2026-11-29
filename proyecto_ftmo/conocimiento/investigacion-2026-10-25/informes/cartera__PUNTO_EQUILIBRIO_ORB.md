# Punto de equilibrio ORB US100 (equilibrio.py) — 24/10/2026
Modelo: 1 año, bootstrap por bloques del ORB 2018-2026 (+0,116 R/op bruto), coste extra 0,05 R/op, FTMO 1-Step con reglas reales:
3 % pérdida diaria, 10 % máx. trailing EOD que se BLOQUEA en el saldo inicial, Best Day 50 % sobre días positivos (para pasar y para cobrar),
retiro cada 10 días hábiles al 90 %, recompra tras fallo hasta agotar el presupuesto de cuotas. Retiros convertidos a € (1,12).

## Presupuesto 632 € (regla de las 8 cuotas)
| Producto/tamaño | Mejor riesgo reto/fondeada | Neto medio | Mediana | P(neto>0) |
|---|---|---|---|---|
| 1-Step 10K (79 €, hasta 8 intentos) | 2,0/2,0 % | +3.249 € | +2.922 € | 89 % |
| 1-Step 25K (199 €, 3 intentos) | 1,5/1,5 % | +3.929 € | +2.436 € | 72 % |
| 1-Step 50K-200K (1 intento) | 0,75/1,0 % | alto en media | −cuota | 48 % |
| 2-Step 10K (89 €) | 2,0/1,0 % | +1.267 € | +1.107 € | 76 % |

Rejilla 1-Step 10K (medio / mediana / P>0 / cuotas): 1/1 % +1.300/+1.064/84 %/3,4 · 1,5/1,5 % +2.490/+2.224/92 %/5,9 · 2/2 % +3.249/+2.922/89 %/7,6

## Robustez (10K) si el edge real es menor
| Edge neto por op | 1/1 % | 1,5/1,5 % | 2/2 % |
|---|---|---|---|
| +0,066 R | +1.305 € | +2.498 € | +3.258 € |
| +0,016 R | +843 € | +1.796 € | +2.371 € |
| −0,034 R | +478 € | +1.175 € | +1.619 € |
Lectura: con cuota barata, recompra y retiros quincenales, la estructura de la firma da una opción (pérdida limitada a la cuota, ganancia retirada). Gran parte del valor viene de ahí, no solo del edge: es sensible a cambios de reglas (frecuencia de retiro, Best Day, reglas de "gestión de riesgo").

Recomendación: 1-Step 10K, riesgo 1,5 % en reto y fondeada (2 % deja solo 1,5 R de margen para el límite diario del 3 %).

## Expansión multi-firma
- Mismo ORB en N cuentas = multiplicar tamaño, no diversificar: mismas operaciones, mismas rachas (peor DD histórico 37 R) en todas a la vez.
- FTMO: copia entre cuentas propias permitida hasta 400.000 $ por trader o estrategia. FundedNext: prohíbe operaciones idénticas entre cuentas y limita a 300.000 $ por estrategia EA. Copiar entre firmas distintas puede motivar denegación de retiros en algunas firmas: leer los términos de cada una.
- Descorrelación real: el mismo ORB validado en otras sesiones (GER40 09:00 ya validado; candidatos Nikkei 02:00 y Hang Seng 03:30 hora de Madrid, requieren VPS). Validar cada uno una sola vez con parámetros fijos.

## CORRECCIÓN 24/10/2026 12:45 — error en el suelo del 1-Step
El modelo anterior dejaba el suelo fijo en −10 % (no aplicaba el trailing EOD). Corregido: suelo = min(pico − 10 %, saldo inicial).
Además se modelan dos casos tras un retiro (FTMO no lo publica claro):
- "reset" (optimista): el suelo vuelve a −10 %.
- "keep" (pesimista): el suelo no se mueve; solo se retira lo que deja un colchón del 5 % sobre el suelo.
Con el pesimista, un edge claramente negativo (−0,134 R) pierde dinero: el modelo es coherente.

### Presupuesto 632 € (1-Step 10K) — cifras corregidas
| Riesgo reto/fondeada | Optimista: medio / mediana / P>0 | Pesimista: medio / mediana / P>0 |
|---|---|---|
| 1 % | +1.221 / +976 / 81 % | +821 / +650 / 81 % |
| 1,5 % | +2.101 / +1.810 / 85 % | +1.220 / +881 / 79 % |
| 2 % | +1.833 / +1.238 / 75 % | +998 / +481 / 64 % |

### Sin restricciones (cuotas ilimitadas), neto medio/año por cuenta 1-Step
| Tamaño | 1,5 % pesimista | 1,5 % optimista | 2 % pesimista | 2 % optimista |
|---|---|---|---|---|
| 10K | +1.288 € (cuotas 769 €) | +2.213 € (671 €) | +1.610 € (1.192 €) | +2.776 € (1.113 €) |
| 50K | +7.180 € | +11.709 € | +9.197 € | +14.951 € |
| 100K | +15.712 € | +24.600 € | +20.492 € | +31.859 € |
| 200K | +31.415 € (cuotas 9.722 €) | +49.191 € (8.489 €) | +40.968 € (15.073 €) | +63.704 € (14.070 €) |
2,5 %: con deslizamientos > 1,2 R cada pérdida rompe el límite diario del 3 % → precipicio. Techo práctico: 2 %.
Ideal sin restricciones: 1-Step en el mayor tamaño (límite FTMO 400.000 $ fondeados por estrategia), riesgo 1,5-2 %.

## REGLAS OFICIALES FTMO verificadas en ftmo.com/en/trading-objectives (24/10/2026) y modelo definitivo
- 1-Step pérdida máxima: mayor saldo de cierre de día (o el inicial si es mayor) − 10 % del capital inicial. Sin tope en el saldo inicial.
- 1-Step tras un retiro: FTMO da una cuenta nueva y la pérdida máxima se REINICIA al 90 % del capital inicial (el escenario "pesimista" era el de la cuenta Instant, no el del 1-Step).
- Consistency (sustituye a la Best Day Rule en pedidos desde el 12/10/2026): el mejor día ≤ 50 % del beneficio TOTAL neto, para pasar y para cobrar. Instant: 30 %. 2-Step: no tiene.
- La cuenta actual de Jorge es el pedido 24706980 del 13/10/2026 → le aplica Consistency.
Prueba de sanidad superada: con edge −0,134 R el modelo pierde dinero (−376 a −986 €/año).

### 1-Step con Consistency
| | 1 % | 1,5 % | 2 % |
|---|---|---|---|
| 10K, presupuesto 632 € | +789 € (P>0 66 %) | +965 € (63 %) | +388 € (40 %) |
| 200K, sin límite | +18.552 € (67 %) | +24.579 € (69 %) | +19.293 € (61 %) |

### 2-Step (sin Consistency, pérdida máx. estática 10 %, diaria 5 %, 80 %, cuota devuelta con el 1er retiro)
| reto/fondeada | 10K, 632 € | 200K sin límite |
|---|---|---|
| 1,5/1,5 % | +1.209 € (P>0 73 %) | +28.640 € (80 %) |
| 2,0/1,5 % | +1.368 € (72 %) | +36.194 € (86 %) |
Conclusión: con Consistency, el 2-Step es mejor producto para el ORB (sus beneficios se concentran en pocos días grandes por el trailing 3R/1R). Punto de equilibrio: 2-Step, 2 % en reto y 1,5 % en fondeada, en el mayor tamaño (límite 400.000 $ por estrategia).
