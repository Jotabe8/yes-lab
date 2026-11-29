# Revisión del 29-11-2026: riesgo de la 1-Step, dos EAs por cuenta y qué esperar hasta abril

Solo he leído ficheros. No he tocado el terminal real ni el EA.

## 1. La 1-Step real corre al 1 %: sí
- **Gráfico** (`...\D0E8209F...\MQL5\Profiles\Charts\Default\chart01.chr`): ORB_US100_AGR_**v019**, `InpModel=1` (1-Step), `InpStage=0` (reto),
  **`InpRiskP1Pct=1.0`**, `InpRiskFundedPct=1.5`, trailing activo, `InpVolMaxPauseDays=21`.
- **Operaciones reales** (CSV live):
  - Del 14 al 23-10 (v017), 6 operaciones al **1,8 %** (≈ 180 $ de riesgo).
  - **Desde el 26-10, al 1,00 %** (≈ 100 $ por operación; p. ej. pérdidas de −102,64 $ y −101,80 $ al stop).
- Balance 10.283 $ (+2,8 %), suelo 9.376 $ (−6,2 %). Best Day: cumple.
- Al fondear con este .set pasaría al 1,5 % (con trailing).

## 2. Dos EAs en cada cuenta nueva
- **Es lo que dice el plan:** decisión del 17-11 (PLAN_6_MESES, LISTA_BLACK_FRIDAY): las 3 cuentas llevan ORB US100 + V2 al 0,5 % dentro.
- **FTMO lo permite.** La FAQ de estrategias dice: «no reason for limiting or restricting your trading strategy, whether it's discretionary trading, algorithmic trading or EAs».
  - No hay límite de EAs por cuenta. Solo los del servidor (200 órdenes a la vez, 2.000 al día), que con 5 operaciones al día no se rozan.
- **Lo que FTMO vigila es otra cosa:**
  - Operar igual en varias cuentas cuenta para el tope de 400.000 $ por estrategia. Con 3 × 10K + 1-Step 10K = 40K estamos muy lejos.
  - Está prohibido abrir posiciones contrarias entre cuentas para cubrirse; no es nuestro caso.
- **Standard (nuevo, de la FAQ):** en la fondeada hay que cerrar antes de los cortes de mercado de más de 2 horas (fin de semana incluido).
  - Los dos EAs cierran cada día antes del cierre de su sesión, así que se cumple.
  - Los .set de fondeada ya llevan el filtro de noticias.

## 3. Simulación del 1-12-2026 al 30-04-2027 (104 sesiones, 6.000 caminos)
`sim_dic_abr.py`: mismo método que la simulación del plan.
- Bloques de 20 días de 2022-26, cuota de 62 €, recompras incluidas.
- La cuota se devuelve al fondear y el reparto es del 80 %.
- La 1-Step real va sumada, sin recompra.
- No modela el filtro de noticias: quita unas 6 operaciones del oro en 3 años, que además perdían.

Neto en € a 30-04-2027 (las 4 cuentas):

| Caso | Escenario | P(neto > 0) | Mediana | Peor 10 % | Mejor 10 % | Peor 1 % | Mejor 1 % |
|---|---|---|---|---|---|---|---|
| **Pesimista** (US100 +0,04/+0,10) | **a) 3 × (US100 + V2), lo actual** | **58 %** | **+750** | −930 | +7.740 | −1.490 | +15.370 |
| | b) 2 solo US100 + 1 solo V2 (1,5 %/1 %) | 61 % | +580 | −740 | +5.400 | −1.120 | +11.240 |
| | c) 3 solo US100 | 56 % | +420 | −930 | +7.000 | −1.490 | +14.390 |
| Base (+0,07/+0,15) | a) lo actual | 66 % | +1.570 | −930 | +9.440 | −1.300 | +17.500 |
| | b) | 68 % | +1.060 | −680 | +6.530 | −1.050 | +12.610 |
| | c) | 62 % | +1.060 | −930 | +8.260 | −1.300 | +16.160 |
| Sin ventaja (todo a 0 R) | a) lo actual | 45 % | −260 | −1.120 | +5.020 | −1.670 | +11.950 |

Solo la 1-Step real (sin coste nuevo): retira algo en el 41-46 % de los caminos; mediana 0 y mejor 10 % ≈ +2.000 €.

**Lectura:**
- **a) (lo actual) es lo que más rinde**, en mediana y en media, en todos los casos. No compensa cambiarlo.
- **b) tiene algo menos de riesgo** (peor 1 % −1.120 € frente a −1.490 €) y un par de puntos más de probabilidad de acabar en positivo, a cambio de bastante menos premio.
- c) es peor que a) en todo: añadir la V2 suma sin subir las pérdidas.

## 4. ¿Por qué la 1-Step real va a +0,16 R?
- **Las 14 operaciones son las de la réplica** (validación v019 del 14-11):
  - 14 de 14 con el mismo día y lado.
  - Ejecución real 0,02 R peor de media por deslizamiento.
  - Es decir, el EA hace en real lo mismo que en el backtest.
- **+0,16 R en 14 operaciones no dice casi nada.** Con la desviación histórica (1,82 R), el intervalo del 95 % va de **−0,80 a +1,12 R**.
- Si la ventaja real fuera +0,07, ver +0,16 o más saldría por puro azar el **43 %** de las veces (41 % con remuestreo).
  - Con ventaja 0 saldría el 37 % de las veces.
  - Con la del tester (+0,175), el 51 %.
- No va «por encima de lo esperado» de forma que signifique algo: está dentro del ruido. Hacen falta unas 100-200 operaciones para distinguir +0,07 de 0.
  - Por eso la regla de parada es el SPRT: hoy suma +2,2 R y hacen falta −41 R para parar.
- En dinero va mejor de lo que dice la R porque las dos ganadoras de octubre fueron al 1,8 %.

## 5. Mejor y peor escenario con las 4 cuentas hasta el 30-04 (caso pesimista, plan actual)
- **Peor realista (1 de cada 10):** ninguna fondeada, varias recompras y la 1-Step perdida. Unos **−930 €** de cuotas.
- **Peor extremo (1 de cada 100):** unas **−1.500 €**: unas 21 cuotas perdidas en 5 meses, más de lo que permiten 200 €/mes.
- **Típico:** de **+400 a +1.600 €**, con 1-2 cuentas fondeadas y los primeros retiros en marzo-abril.
- **Mejor realista (1 de cada 10):** **+7.700 a +9.400 €**, con 2-3 fondeadas y la 1-Step retirando.
- **Mejor extremo (1 de cada 100):** **+15.000 a +17.500 €**.

**Honestamente:**
- La probabilidad de acabar abril en positivo está entre el **58 y el 66 %**, si el US100 sigue teniendo ventaja.
- Si no la tiene, baja al 45 % y la mediana es negativa.
- El resultado es muy desigual: la mayoría de las veces se gana poco o se pierde poco, y unas pocas veces mucho.
- Las 4 cuentas operan la misma señal del US100: un mal mes les pega a todas a la vez.
- Euros y dólares se tratan 1:1, y no hay impuestos ni margen de la cuenta Standard en el cálculo.
