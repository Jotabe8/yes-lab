# Cómo mejorar el rendimiento del laboratorio (29-11-2026)

Parte de la evaluación pedida por Jorge el 29-11. Cifras de `metodo/v3/registro_ideas.csv` (105 familias) y de las
rondas v16-v21.

## Diagnóstico en una línea
El embudo ya es bueno (falsos positivos ≤ 6 %, ha cazado varios errores propios). Lo que falla es la **entrada**
(de dónde salen las ideas) y la **salida** (cuánto tarda en confirmarse algo en real). Mejorar el embudo otra vez
no mueve la tasa: ya hubo 9 hilos de método.

## Rendimiento por fuente de ideas
| Fuente | Ideas | Funcionan | Lectura |
|---|---|---|---|
| Paper publicado, tal cual | 61 | 1 | ya arbitrado o comido por el coste |
| Mecanismo propio (quién está obligado) | 17 | 1 (sin lugar) | mejor tasa, pero sin sitio barato |
| Minería, folclore, gurús | 21 | 0 | cerrar |
| Paper llevado a mercado no estudiado | pocas | 2 (ORB en juego, reversión DZ) | la única vía que ha dado algo |

## Palancas, por orden de impacto esperado
1. **Capacidad antes que descubrimiento.** El EV del proyecto lo mueve el ORB US100 repartido en más cuentas y
   firmas (FTMO hasta 400K por estrategia, Lucid MNQ, The5ers). Un 4.º sistema débil suma menos que una cuenta
   más del ORB. Medida: € esperados por hora de trabajo, no sistemas encontrados.
2. **Una sola vía de ideas, con cuota.** Solo "paper ≤ 2 años + mercado o lugar que el paper no miró", con un
   tope de 1 ronda al mes y 3 ideas preregistradas. La vigía semanal filtra la literatura; las rondas se
   lanzan solo con un candidato de la vigía o un dato nuevo.
3. **Lugar primero.** 14 ventajas murieron por coste (clase B). Antes de probar, elegir el sitio más barato
   donde se podría operar (Darwinex Zero con futuros y sin swap, CME micro, FTMO) y descartar en T0 si el bruto
   esperado no dobla ese coste. La reversión DZ solo existe porque se miró DZ en vez de FTMO.
4. **Validación en real más rápida.** El t de la cuenta real no dirá nada en años (14 ops, t 0,38). Para cada
   sistema vivo: demo o cuenta barata en paralelo desde el día del P5, cruce diario real frente a réplica
   (`metodo/vigilancia.py`) y regla de parada fijada antes. Lo que se mide pronto es la **fidelidad** (real =
   réplica), no la ventaja.
5. **Datos que otros no usan, solo con caso concreto.** Si una idea de la vigía necesita un dato de pago
   (subasta, flujo), pedir presupuesto para esa idea, no una suscripción.
6. **Libro de cuentas del laboratorio.** Añadir al registro: horas por idea, fuente, lugar y resultado, para
   poder medir la tasa por fuente cada mes y cortar fuentes con 0/10.

## Lo que no hay que hacer
- Más rondas masivas o de "matemáticas nuevas" sobre precio (v14-v16: 0/3).
- Reabrir descartados sin un disparador escrito en el registro.
- Rehacer el método: el próximo cambio del embudo solo si la calibración con ventajas plantadas falla.
