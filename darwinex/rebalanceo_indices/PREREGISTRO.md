# Preregistro: presión del rebalanceo anual de los índices de materias primas (21-12-2026)

Escrito y subido ANTES de ejecutar. Los datos son los de `datos_diversificadora/` (futuros continuos de Yahoo,
2000-2026, bajados por otro hilo para la diversificadora de Darwinex). Nunca se han mirado las ventanas de enero ni
este cálculo. Nada del rebalanceo de índices de materias primas aparece en DIARIO ni en el registro de ideas.

## Mecanismo
Flujo forzado. El BCOM y el S&P GSCI vuelven a sus pesos objetivo cada enero, en la ventana del roll (BCOM días
hábiles 6-10; GSCI 5-9). Entre dos rebalanceos el peso de cada materia prima deriva con su rendimiento relativo, así
que en enero los fondos indexados venden lo que más subió el año anterior y compran lo que más bajó, además de
aplicar los cambios de peso objetivo (que no tengo para todos los años). Se estima que siguen al BCOM más de 60.000
millones de dólares.

## Evidencia previa (en contra)
- Yan, Irwin y Sanders (2016), GSCI 2004-2016: sin efecto medio; regresión retorno-cambio de peso t 1,13; solo el
  último día del rebalanceo, coeficiente negativo significativo (t −3,46).
- Schmid, Mayer, Wanner y Rathgeber (2023, European Journal of Finance), BCOM y GSCI 2006-2021: efecto claro en
  volumen e interés abierto, ninguno robusto en precios.
Tramo nuevo: 2017-2026, posterior a Yan et al.; 2022-2026, posterior a Schmid et al.

## Datos y ventana
- 13 futuros que están en el BCOM y en el GSCI y tienen datos: GC, SI, HG, PL*, CL, BZ (desde 2008), HO, RB, NG, ZC,
  KE, HE, LE. *PL no está en el BCOM; se mantiene porque está en el GSCI.
- Se excluyen ZS, ZM y ZL (soja, harina y aceite): tienen un contrato de enero que vence el hábil anterior al día 15,
  dentro de la ventana, y el continuo de Yahoo metería el salto de contrato. Los demás no vencen entre los días
  hábiles 6 y 10 de enero (CL feb. vence ~20 ene.; HO, RB, NG, GC a final de mes; BZ mar. a final de ene.; HE feb. el
  10.º hábil de febrero; LE, granos, metales en marzo o después).
- Días hábiles = días con dato de GC.

## Regla (fija)
- Señal al cierre del 5.º día hábil de enero del año Y: deriva_i = ln(P_i, cierre 5.º hábil de enero de Y) −
  ln(P_i, cierre 10.º hábil de enero de Y−1), menos la media de la sección cruzada. Es el rendimiento relativo
  desde el fin del rebalanceo anterior, es decir, cuánto ha derivado su peso.
- Posición: corto del tercio con mayor deriva (4 mercados; los que el índice vende) y largo del tercio con menor
  deriva (4; los que compra), a partes iguales. Se cierra al cierre del 10.º día hábil de enero.
- Retorno anual = media de los largos − media de los cortos, en la ventana (5 sesiones).
- Coste: 10 pb ida y vuelta por pata (≈1-2 ticks en los granos y la carne, menos en energía y metales) → 20 pb
  sobre el retorno largo-corto; ×2 = 40 pb.
- Años: 2002-2026 (25 eneros).

## Prueba principal y criterio
- **Pasa si:** t neto ≥ 2,4 sobre los 25 eneros; 2017-2026 neto > 0; costes ×2 > 0; y enero supera al placebo:
  la misma regla en los días hábiles 6-10 de los otros 11 meses (con la deriva medida desde el 10.º hábil del mismo
  mes del año anterior), con diferencia enero − placebo de t ≥ 2 (Welch).
- Informativo: regresión agrupada del retorno de cada mercado en la ventana sobre −deriva (pendiente y t por
  años); el último día de la ventana por separado (lo único que vio Yan et al.); solo 2022-2026.

## Dónde se operaría
Darwinex Zero (futuros GC, SI, HG, CL, HO, RB, NG, ZC, KE, HE, LE y micros donde existan). Una operación al año:
como mucho una pata pequeña de una cartera, nunca una estrategia sola.

## T0 (potencia)
Con 25 eneros, pasar exige un efecto enorme: si el largo-corto diera +1 % por enero con una desviación del 4 %,
t ≈ 1,25. Lo esperable, por los dos estudios, es que no pase. Si el signo y el placebo salen bien pero t < 2,4, clase
C; si no hay bruto, clase A. n_pruebas = 1.
