# Plan de los próximos 6 meses (noviembre 2026 a abril 2027)

Escrito el 14/11/2026; actualizado el 16/11 (segundo sistema) y **el 17/11 (3 cuentas a la vez)**.

**Qué cambia el 17/11 (decisión de Jorge):**
- **Las 3 FTMO del Black Friday se arrancan a la vez**, las tres con ORB US100 v021 + V2 al 0,5 %. Ya no hay reserva:
  las cuentas perdidas se recompran con cupón dentro de los 200 €/mes. Instalaciones: `MT5_FTMO_10K_A`, `_B` y `_C`.
- **Darwinex** sigue con el ORB US100 solo.
- Simulación 3 cuentas, 12 meses: pesimista mediana **+4.660 €**, peor 10 % −1.490 €, 19 % de años negativos;
  base +6.660 €. Se pierden unas 21 cuotas al año (≈ 125 €/mes de recompras de media).
- Se deja de aplicar la regla de escalonar para estas 3: arrancan juntas y operan la misma señal.

**Qué cambia el 16/11:**
- **Dos sistemas en las cuentas FTMO:** ORB US100 (v021) + **ORB "en juego" V2** (GER40, UK100, JP225 y oro sin NFP,
  0,5 % por operación, freno diario conjunto 3 %). Aprobó 6 de 6 criterios del preregistro; entra **sin mes en demo**.
  Simulación 2 cuentas, 12 meses, caso pesimista: mediana 3.200 € frente a 2.460 € solo con US100. `INTEGRACION_V2_16-11.md`.
- **v021 = v020 + tope de lotes por margen.** FTMO Swing da 1:15 en índices: con el US100 al 2 % la v020 perdería el
  11 % de las operaciones (25 % de la R) por "No money". La v021 recorta lotes: cuesta ~4 % de la R en reto.
- **Darwinex sigue solo con el US100:** la V2 baja el Sharpe del DARWIN (1,33 → 1,12) porque Darwinex no tiene Nikkei.
- La 1-Step actual (v019) no cambia. Lucid (MNQ) tampoco.

Versión anterior (14/11, 21:15): un solo sistema, el ORB US100.

**Qué cambia en esta versión (14/11 noche):**
- **v019 validada** (tope de 21 días sin operar: si el filtro bloquea 21 días seguidos, opera ese día al 25 % del riesgo). Paseo aleatorio R ≈ 0 (+0,005), 983 de 986 operaciones iguales a Python y 14 de 15 iguales a la cuenta real (falta el 20/10). **Ya está compilada en la cuenta real.** Si el filtro sigue bloqueando, la primera operación forzada sería el **lunes 30/11** al 25 %.
- **v020 = v019 + nº de cuenta en el CSV.** Es la versión para las cuentas nuevas del Black Friday. Está en el PR 38 sin compilar: hay que compilarla y actualizar `estado_mt5.ps1` para que lea los CSV nuevos.
- **Lucid listo:** el ORB para NinjaTrader cuadra con Python (fase 0: 96,2 % de días, correlación 1,000; fase 2: 95,9 %, 0,997). Solo falta comprar la LucidFlex 50K y ponerla con MNQ.
- Ya está en `main` el embudo nuevo (PR 36): paseo aleatorio, `comparar_ops`, revisor y compilación automática.
- Búsquedas cerradas hoy **sin sistema nuevo**: internet (60/40 y zona de ruido descartados) y la revisión de descartados con el motor nuevo. Las small caps se estudian en otro hilo.
- El plan de cuentas **no cambia**.

## Reglas fijas

- Gastar **100-200 € al mes** de tu bolsillo (noviembre es la excepción: ≈ 214 €).
- Comprar **siempre con cupón**. En FTMO, **siempre 2-Step Swing**.
- Retiros: **50 %** a cuentas nuevas, **30 %** al colchón (hasta ~2.000 €), **20 %** para ti.
- **Tope: 6-8 cuentas a la vez** entre todas las firmas. Con el tope lleno, el 50 % para cuentas nuevas solo paga recompras y el resto va al colchón. Sin tope, la regla 50/30/20 lleva a ~35 cuentas en octubre de 2027, con el mismo neto mediano y más riesgo.
- **Retirar en cuanto se pueda** y dejar en cada cuenta solo el colchón mínimo. Lo retirado ya no lo toca el siguiente bache.
- **Escalonar:** las cuentas nuevas que se añadan (no las recompras) se compran y arrancan de una en una, cada 1-2 meses. Excepción decidida el 17/11: las 3 FTMO del Black Friday arrancan juntas.
- **Contar con el bache:** el v018 ha tenido rachas de −33 R y de más de un año (319 operaciones) sin máximos, y le pasa a todas las cuentas a la vez. Perder 3-4 cuotas seguidas entra en lo normal y no es motivo para cambiar el EA.
- La 1-Step actual sigue sola. **Si se pierde, no se recompra.**
- Una instalación de MT5 por cuenta. Nunca lanzar el Strategy Tester en el MT5 de una cuenta real.
- Días sin operar por el filtro de volatilidad son normales. Con la v019, a los 21 días sin operar hace una operación al 25 % del riesgo: también es normal.
- **Parar la V2** si su R media baja de 0 tras 100 operaciones (y quitar el UK100 si tras 40 sigue < 0).
- **Parar** si la R media del US100 baja de 0 tras 100 operaciones (si se aprueba la regla nueva de réplica diaria + prueba secuencial, se usa esa).

## Mes a mes

| Mes | Qué haces | Qué compras | Coste |
|---|---|---|---|
| **1. Noviembre** | Desde el **lunes 23/11** mirar ftmo.com y el correo. Comprar el primer día de la venta. 3 instalaciones de MT5 ya preparadas (A, B y C) con la **v021 + V2 v003** y sus .set; en cada cuenta, 5 gráficos. Arrancar **las 3 cuentas a la vez** (decidido el 17/11). Hecho el 16/11: tester de la v021 y `estado_mt5.ps1` con los CSV de la V2. En las primeras sesiones, buscar "v0.21 margen" en el diario. **30/11:** comprobar si la cuenta real hizo la operación forzada (log «tope de pausa»). | 3× FTMO 2-Step Swing 10K. Si no hay descuento ≥ 15 % hasta el 30/11: solo 1 a 89 € y las otras 2 con la oferta de Año Nuevo. | ≈ 214 € |
| **2. Diciembre** | Abrir **Darwinex Zero CFD** y cargar el ORB US100 (v021) **solo**, sin la V2. Comprar **Lucid Flex 50K** (ya validado en NinjaTrader) y ponerlo a operar con MNQ siguiendo `LEEME_NINJATRADER.md` §3. | Darwinex Zero (cuota mensual) + Lucid Flex 50K con cupón (DLL activada, consistencia 40 %) | 45 € + ~80 $ ≈ 120 € |
| **3. Enero** | Comprar **The5ers High Stakes 10K** (si las recompras del mes lo dejan dentro de 200 €; si no, en febrero). Antes de arrancar, comprobar que su servidor va a NY+7 (la vela de las 8:30 NY debe salir a las 15:30 servidor). Usar la v020 y el .set de The5ers. Revisar la oferta de Año Nuevo de FTMO si en noviembre solo compraste 1. | The5ers 10K + Darwinex Zero | 78 $ + 45 € ≈ 115 € |
| **4. Febrero** | Seguir. Cada FTMO perdida se recompra con cupón. Primeros retiros posibles: aplicar el reparto 50/30/20. | Darwinex Zero + recompras solo con cupón y dentro del presupuesto | 45 €-200 € |
| **5. Marzo** | Igual que febrero. Si Darwinex sube un **10 %**, pedir la asignación permanente. | Igual | 45 €-200 € |
| **6. Abril** | **Revisión de los 6 meses conmigo**: R real frente a lo esperado, retiros, dinero gastado y qué firmas siguen. Decidir si se sube de tamaño (meta futura: 3×100K FTMO; tope 400K) sin pasar de 6-8 cuentas. Apuntar para 2027: **ampliar la lista de festivos** del EA (MT5 y NinjaTrader) antes de 2028. | Lo que salga de la revisión | — |

## Qué revisar

- **Cada día:** el informe de las 23:05. Si no hubo operación, comprobar que el log dice "volatilidad extrema". Si hubo una al 25 %, es la forzada por el tope de 21 días.
- **Cada mes (primer fin de semana):** pasarme los CSV de operaciones. Miro la R media de cada cuenta.
  - Esperado: **+0,07 R/op** en reto y **+0,15 R/op** en fondeada (US100); V2 **+0,10 a +0,16 R/op**.
  - Alerta: por debajo de **+0,04** (reto) o **+0,10** (fondeada).
  - Con menos de 100 operaciones la R se mueve ±0,35 por azar: no cambiar nada por una mala racha.
- **Antes de cada compra:** cupón vigente, que el EA esté permitido y que la cuenta quepa en el presupuesto del mes.

## Qué se puede esperar (mayo a octubre de 2027)

Simulación del 14/11 (`retiros-2027/RETIROS_MAY_OCT_2027.md`). Supone 2 FTMO 10K y Lucid 50K desde diciembre y The5ers 10K desde enero, recomprando cada cuenta que se pierda y sin comprar cuentas nuevas.

| Escenario | Retiros brutos (media) | Neto tras recompras (media / mediana) | Prob. neto < 0 |
|---|---|---|---|
| Base (mercado 2022-26) | 7.850 € (≈ 1.300 €/mes) | 6.950 € / 5.400 € | 16 % |
| Costes ×2 | 6.480 € | 5.450 € / 3.770 € | 23 % |
| Mercado tipo 2018-21 | 5.780 € | 4.630 € / 2.780 € | 29 % |

- En 1 de cada 10 casos no llega ningún retiro en esos 6 meses.
- **Con 3 FTMO y la V2 (17/11):** mediana a 12 meses de las 3 FTMO +4.660 € (pesimista) y +6.660 € (base), frente a +2.320 € / +3.540 € del plan de 2 cuentas solo US100. Detalle en `PROYECCION_12_MESES.md`. La tabla de arriba es la del 14/11 (2 FTMO solo US100).
- Darwinex Zero suma unos +280 € de media, o +1.300 € si consigue la asignación permanente.
- Tu 20 % sería de unos 1.400 € de media en el caso base.
- El rango es muy ancho porque todas las cuentas llevan el mismo EA.

## Fuentes

`validacion-v019/INFORME_VALIDACION_V019.md`, `lucid-mnq/VALIDACION_NINJATRADER.md`, `busqueda-internet/INFORME_BUSQUEDA_INTERNET.md`, `retiros-2027/RETIROS_MAY_OCT_2027.md`, `segundo-sistema/RESULTADOS_SEGUNDO_SISTEMA.md`, `busqueda-alternativa/INFORME_V7.md`, `donde-operar/DONDE_OPERAR.md`, `lucid-mnq/LUCID_Y_SEGUNDA_FIRMA.md`, `ruta/LISTA_BLACK_FRIDAY.md`. Versiones anteriores: `ruta/PLAN_6_MESES_v1_14-11-1157.md` y `ruta/PLAN_6_MESES_v2_14-11-1620.md`.
