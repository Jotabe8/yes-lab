# Preregistro: carry de curva en el crudo WTI (7-12-2026)

Escrito y subido ANTES de ejecutar la prueba. Aviso honesto: las series de la EIA (`datos_roll/`, vencimientos 1-3
del WTI y 1-2 del gas) se bajaron el 30-11 para el Goldman roll (PR #73, abierto). Entonces solo se miró el spread
2.º − 1.º en los días 1-13 de cada mes; nunca la pendiente 1.º/3.º ni el retorno del futuro según la pendiente.
Como PR #73 no está en `main`, esta rama copia `datos_roll/` de la rama `estrategias-2026-11-30` sin cambios.
Nada de carry de curva de materias primas aparece en DIARIO ni en el registro de ideas.

## Mecanismo
Prima de riesgo, no calendario. Cuando la curva está en backwardation (contado por encima del plazo), los
productores pagan por cubrirse y quien compra el futuro cobra una prima por asumir el riesgo de precio; en contango
la prima cambia de signo (coste de almacenamiento). Literatura: Gorton y Rouwenhorst (2006), Erb y Harvey (2006),
Gorton, Hayashi y Rouwenhorst (2013, la pendiente predice el retorno del futuro). Sus muestras terminan en 2004-2010.

## Datos y retorno
- Se mantiene el **vencimiento 2** (evita el día de vencimiento y abril de 2020). Retorno diario = C2_t / C2_{t-1} − 1,
  salvo el día en que el vencimiento 1 cambia de contrato (el antiguo 2.º pasa a ser el 1.º): ese día se usa
  C1_t / C2_{t-1} − 1. El cambio se detecta por la regla de CME (el futuro vence 3 días hábiles antes del día 25 del
  mes previo a la entrega; si el 25 no es hábil, 3 días hábiles antes del hábil anterior al 25), con los días hábiles
  de la propia serie.
- Señal al cierre del último día hábil de cada mes: pendiente s = ln(C1 / C3).

## Regla (fija)
- Mes siguiente: **largo** del vencimiento 2 si s > 0 (backwardation), **corto** si s < 0 (contango).
- Coste 6 pb del nominal por mes en posición (cambio de contrato del 2.º y un eventual cambio de signo, ~1 tick de
  CL por lado redondeado al alza); ×2 = 12 pb.
- Retorno de exceso (sin intereses del colateral, que no dependen de la señal).

## Prueba principal y criterio
- Periodo principal: 1986-01 → 2024-03 (fin de los datos de la EIA), retornos mensuales.
- **Pasa si:** t neto ≥ 2,4; 2005-2024 (posterior a las muestras de Gorton-Rouwenhorst y Erb-Harvey) neto > 0;
  segunda mitad > 0; costes ×2 > 0; y la regla bate en Sharpe neto a los dos placebos:
  (a) siempre largo del vencimiento 2 (la prima pasiva), y
  (b) la misma regla con la señal de hace 6 meses (información caducada).

## Informativo (no decide)
- Solo largo en backwardation, fuera en contango.
- Gas natural con la pendiente ln(C1/C2) (no hay 3.er vencimiento en los datos), misma regla.
- Por década y peor mes; abril de 2020.

## Dónde se operaría
Darwinex Zero (futuro CL o MCL) o el CFD USOIL de FTMO, que replica el primer vencimiento con swap. 12 operaciones
al año: no llega a las 40 que pide el embudo de EAs de FTMO, así que sería una pata para Darwinex Zero.

## T0
~459 meses. La literatura da del orden de 0,4-0,6 de Sharpe para el carry de un solo producto. Con 0,4 en 38 años,
t ≈ 2,5: la potencia es justa y un "no pasa" con signo correcto será clase C.
