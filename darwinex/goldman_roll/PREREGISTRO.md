# Preregistro: adelantarse al "Goldman roll" en el crudo (30-11-2026)

Escrito y subido ANTES de descargar los datos (`datos_roll/`, EIA) y de ejecutar nada. Nadie en el proyecto ha
mirado nunca spreads de calendario de materias primas (DIARIO y registro de ideas: sin entradas de roll).

## Mecanismo (Mou, 2010, "Limits to arbitrage and commodity index investment: front-running the Goldman roll")
Los fondos que replican el S&P GSCI (y el BCOM) renuevan sus futuros del primer al segundo vencimiento entre los
días hábiles 5.º y 9.º de cada mes, un 20 % cada día. Venden el primer vencimiento y compran el segundo en una
fecha conocida, así que el spread segundo − primero se encarece durante y justo antes del roll. Quien se adelanta
(largo del segundo, corto del primero) cobra esa presión. Mou usa 2000-2010; el efecto debería ser casi nulo antes
del auge de los índices (años 90) y, según trabajos posteriores, menor desde que los índices escalonan el roll.

## Datos
EIA, precios diarios de liquidación del futuro de WTI en Cushing, vencimientos 1 y 2 (RCLC1, RCLC2), desde 1986;
gas natural Henry Hub vencimientos 1 y 2 (RNGC1, RNGC2), desde 1994. Se descargan con un workflow porque el proxy
bloquea eia.gov.

## Regla (fija)
- Cada mes M: largo del vencimiento 2 y corto del vencimiento 1, a igual nominal, del cierre del 1.er día hábil de
  M al cierre del 9.º día hábil de M (8 retornos diarios). Retorno = r2 − r1 diario, sumado.
- La ventana queda antes del vencimiento del contrato (WTI vence ~3 días hábiles antes del día 25 del mes previo a
  la entrega; gas, 3 días hábiles antes de fin de mes), así que no cruza ningún cambio de contrato. Si algún día de
  la ventana tiene un salto de nivel incompatible (|r1| o |r2| > 25 %), se descarta ese mes y se informa.
- Coste: WTI 3 pb del nominal de una pata por operación (spread a 1 tick, ida y vuelta, más comisión), ×2 = 6 pb;
  gas 6 pb (×2 = 12 pb).

## Prueba principal (WTI) y criterio
- Periodo principal: 2000-01 → 2026-10.
- **Pasa si:** t neto ≥ 2,4; 2011-2026 (fuera de la muestra de Mou) neto > 0; segunda mitad > 0; costes ×2 > 0; y el
  placebo por día (spread de los días hábiles 10 a 13, 3 retornos, fuera del roll y antes del vencimiento) da menos
  por día que la regla.

## Informativo (no decide)
- 1990-1999 (antes del auge de los índices; se espera ~0).
- Gas natural con la misma regla.
- Retorno solo de los días del roll (5.º-9.º) frente a los previos (1.º-4.º).
- Por año.

## Dónde se operaría
FTMO no tiene spreads de calendario (solo el CFD de contado USOIL). En Darwinex Zero habría que confirmar si se
puede abrir el spread con futuros CL de dos vencimientos. Si no hay instrumento, el resultado queda como dato.

## T0
~320 meses en 2000-2026. Mou da del orden de 3,6 % anual en el spread en 2000-2010 (no verificado aquí). Si el
efecto medio fuera de ~20 pb por operación con una desviación de ~150 pb, t ≈ 2,4: la potencia es justa y un "no
pasa" con signo correcto será clase C.
