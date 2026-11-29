# Lo que vivía fuera de yes-lab y cómo afecta (29-11-2026)

Hasta hoy el proyecto FTMO tenía tres sitios: **yes-lab** (investigación y vigilancia), la **carpeta compartida del
proyecto de Claude** (análisis, decisiones, EAs, conocimiento del 25-10) y la **memoria del proyecto** (notas cortas
con las decisiones). Este documento resume lo que solo estaba en los dos últimos, señala dónde no cuadran entre sí o
con el repo, y qué cambia ahora que está todo aquí.

## 1. Resumen en una línea por tema

| Fecha | Tema | Qué se decidió o se encontró | Dónde está ahora |
|---|---|---|---|
| 25-10 | Próxima cuenta | FTMO **2-Step Swing 100K** con v018: 2 % en el reto y 1,5 % en la fondeada. Fondeada **sin trailing y con stop a entrada a +2 R** (+25.157 €/año frente a +17.488 € con trailing, simulado con cuota de 439 €; con 540 € ≈ +24.400-24.600 €). Motivo: la regla Consistency del 1-Step castiga al ORB. Swing: índices 1:15, así que `InpMaxNotionalX` = 13 | `decisiones/2026-10-25-tipo-cuenta-y-fondeada.md`, `memoria/plan-proxima-cuenta-ftmo.md` |
| 25-10 | ORB GER40 | 2021-26 parecía bueno (+0,074 R/op bruto), pero **2018-21 fuera de muestra sale negativo** (−0,044 neto). Sin ventaja estable. **Descartado el 15-11**: no se evalúa en los informes | `analisis/2026-10-25-orb-ger40-cifras.md`, `analisis/2026-10-26-orb-ger40-hallazgos.md`, `memoria/orb-ger40.md` |
| 25-10 | Segundo sistema | Búsqueda cerrada **sin candidato**: oro (COMEX y Londres), WTI, plata, BTC, US500, US30, Nikkei (con el spread real de FTMO se muere), ORB NY en forex | `analisis/2026-10-25-segundo-sistema.md`, `memoria/segundo-sistema-busqueda.md` |
| 25-10 | Varias cuentas o firmas | Correlación ≈ 1: N cuentas multiplican ganancia y pérdida igual. 4 × 100K: +98.000 €/año de media pero caja de −19.440 € en el 10 % peor. Recomendado: escalar primero dentro de FTMO (máx. 400K por estrategia) y una segunda firma solo como protección frente a impago | `analisis/2026-10-25-orb-varias-cuentas-y-firmas.md`, `analisis/2026-10-25-simulacion-4x100k-ftmo.md` |
| 25-10 | Retiros FTMO | Primer retiro el día 14, luego a demanda; 1-Step 90 %, 2-Step 80 % (cuota devuelta); mínimo 20 $; factura propia; Consistency se reinicia tras cada retiro. Gestoría antes del primer retiro | `memoria/ftmo-retiros.md`, `conocimiento/claude/03-firmas-y-reglas.md` |
| 26-10 | GER40 EMA20 | EA de retroceso a EMA20 descartado: +0,15 R/op 2022-26 pero −0,05 R/op en 2018-21. Bugs anotados | `analisis/2026-10-26-ger40-ema20.md`, `ea/ger40/GER40_EMA20_v100.mq5` |
| 26-10 | Stop y trailing más amplios | Descartados. Con stop ×2 se acierta más (43 %) pero la R por punto es la misma; un stop más ancho al mismo riesgo es bajar el riesgo. No tocar `InpStopDailyAtrPct` (15) ni el trailing | `analisis/2026-10-26-stop-trailing-amplio.md` (+ scripts y versión GER40) |
| 26-10 | Firmas compatibles con EA | Encajan Goat Funded, E8, BrightFunded, FunderPro, Blue Guardian, FundingPips. **Alpha Capital no** (bots que entran y salen solos prohibidos). The5ers con pegas (coordinación entre operadores, aprobación del EA) | `analisis/2026-10-26-firmas-compatibles-ea.md` |
| 26-10 | Ofertas | Tarea programada los lunes a las 8:47 que lee Gmail y resume ofertas de challenges. Suscrito a Alpha Capital y Goat Funded | `memoria/ofertas-prop-firms.md` |
| 01-11 | IQ Capital | Solo vale con riesgo ≤ 1 % / 0,5 % por posición. Welcome 50K ~9 $ + 129 $ al aprobar. Prueba barata, no sustituye a FTMO | `analisis/2026-11-01-iq-capital.md` |
| 02-11 | Funding Pips | EA propio permitido con prueba de autoría. Problema: fondeada con apalancamiento dinámico 1:5 en índices desde ≥ 0,5 lotes. Si se compra, 2-Step Flex con pago quincenal al 80 % | `analisis/2026-11-02-funding-pips.md` |
| 08-11 | 10K a v018 | Monte Carlo: P(pasar) 57 % con v017 frente a 61 % con v018 al 1 %. Cargada el 08-11 | `analisis/2026-11-08-cambiar-10k-a-v018.md` |
| 09-11 | Oferta −20 % 100K | No compensa: 439 € es solo Standard; la Swing sigue a 540 € | `analisis/2026-11-09-oferta-ftmo-100k-20.md` |
| 14-11 | v019 | v018 + tope: tras 21 días sin operar toma la señal al 25 % del riesgo (FTMO cancela con 30 días sin operar). En la 10K con magic 261018 | `ea/v019/` |
| 14-11 | Vigilancia SPRT | Parar si la suma de R < −42,1 + 0,06 × nº de operaciones. Sustituye a "parar si R < 0 tras 100 ops" | ya estaba en el repo: `metodo/vigilancia.py`, `PENDIENTES.md` |
| 15-11 | Varias cuentas en un PC | La versión para cuentas nuevas escribe `ORB_AGR_v018_live_<cuenta>.csv`. MT5 portables `MT5_FTMO_10K_A` y `B`. El informe diario debe separar cada cuenta | `ea/v018_cuentas_nuevas/` (repo) y `memoria/00-INDICE-MEMORIA.md` |
| 16-11 | Filtro de volatilidad | Mantenerlo: días bloqueados −0,13 R/op en 2018-26 (percentil 99-100: −0,45). Operarlos al 25-50 % empeora | `analisis/2026-11-16-filtro-volatilidad.md` |
| 25-11 | Black Friday FTMO | 2-Step 100K a 432 € (solo Standard según Jorge). Swing a 540 € sale ~+700 €/año mejor, diferencia dentro del ruido. En Standard: `InpMaxNotionalX` 20 e `InpNewsExit` = true en la fondeada | `analisis/2026-11-25-black-friday-ftmo.md` |

Regla de parada acordada el 13-10 (memoria importada): si hay que pagar la 8.ª cuota con el neto acumulado
(retiros − cuotas) aún negativo, parar y revisar el sistema.

## 2. Incoherencias encontradas

Ordenadas por lo que pueden costar.

1. **Los valores por defecto de la v019 deshacen la decisión del 25-10 sobre la fondeada.** En
   `ea/v019/ORB_US100_AGR_v019.mq5`: `InpTrailFunded = true` e `InpFundedBreakevenR = 0`. La v018 corregida
   (`ea/historico/v018_original/` y `ea/v018_cuentas_nuevas/`) tiene `false` y `2`. Parece que la v019 se hizo sobre
   una v018 anterior a la corrección. **Afecta cuando la 10K pase a fondeada:** si el .set de la cuenta real no fija
   esos dos inputs, la fondeada irá con trailing (≈ −7.700 €/año en la simulación de la 100K). Hay que mirar el .set
   `ORB_US100_AGR_v019_FTMO_1Step_10K_cuenta_real.set` del PC o corregir los valores por defecto.
2. **Hay dos "v019" y una "v020" que no está en ningún sitio.** `metodo/pruebas/orb_v019/INFORME.md` ya avisa: la v019
   buena es la del tope de 21 días; la otra (`probar_mt5\`) era v018 + nº de cuenta en el CSV. La memoria habla de una
   **v020** para las cuentas nuevas, pero ni el repo ni la carpeta del proyecto la tienen. Lo que hay para las cuentas
   nuevas es `ea/v018_cuentas_nuevas/ORB_US100_AGR_v018.mq5`, **que no tiene el tope de 21 días**. En una cuenta
   nueva con el filtro bloqueando (como del 09-11 al 27-11) se podría llegar a los 30 días sin operar. Falta una sola
   versión = v019 (tope) + CSV por cuenta + valores de fondeada corregidos. Si la v020 existe en el PC, hay que subirla.
3. **Qué cuentas se compran ha cambiado sin quedar escrito en la carpeta del proyecto.** El plan del 25-10 (y el
   análisis del Black Friday del 25-11) es **una 2-Step Swing 100K**. El repo (14-11, `ea/v018_cuentas_nuevas/LEEME.md`
   e `informes/lucid_mnq/`) prepara **FTMO 2-Step Swing 10K** para el Black Friday y **The5ers High Stakes 10K en
   enero**, además de Lucid 50K y Darwinex Zero. No hay ningún documento que diga qué se compró al final ni por qué
   se pasó de 100K a 10K.
4. **The5ers frente a FundingPips como segunda firma.** La carpeta del proyecto (25-10 y 26-10) ve The5ers
   "arriesgada" (prohíbe la coordinación entre operadores y pide aprobar el EA) y deja FundingPips como protección. El
   repo (14-11) elige The5ers (78 $, reglas casi iguales a FTMO, +2.840 €/año frente a +2.280 € de FundingPips). No
   consta que se haya resuelto la pega de la coordinación entre cuentas con la misma señal.
5. **El filtro de volatilidad tiene dos justificaciones distintas.** La carpeta (16-11) dice que los días bloqueados
   pierden −0,13 R/op. El repo (20-11, `metodo/filtro_vol/RESULTADOS.md`, con 2012-17 nunca usado) dice que en 14 años
   esos días dan ≈ 0 R (−0,010) y que lo que aporta el filtro es **menos drawdown** (−22 %), no más R. El veredicto
   es el mismo (mantenerlo), pero la cifra buena es la del repo.
6. **La ventaja del ORB es más pequeña fuera de 2018-26.** La carpeta trabaja con +0,116 R/op bruto 2018-26. El repo
   ya tiene 2012-17: +0,084 R/op neto en días permitidos (t 1,11) frente a +0,221 en 2018-26. Las cifras de euros al
   año de la carpeta (todas con 2018-26) son optimistas si el futuro se parece a 2012-17.
7. **Presupuesto.** El bankroll anotado es 1.500 €. Las simulaciones de varias cuentas piden mucha más caja, y el repo
   añade Darwinex (45 €/mes + 535 €) y Lucid. Ninguno de los dos sitios suma todo lo que se va a pagar.
8. **Menores.** Los mensajes de arranque del v018 dicen "v0.17 / BUILD I" y `#property version` es "0.17". La lista de
   festivos del EA empieza en 2024 y hay que ampliarla antes de 2028. El informe del EA calcula la Consistency con la
   regla antigua (días positivos).

## 3. Qué cambia con todo en el repo

- **Una sola fuente.** Los análisis de la carpeta citan rutas del PC (`walkforward\`, `cartera\`) y del repo, y el repo
  no sabía de las decisiones de la carpeta. Por eso han salido las incoherencias 2 a 4. Desde ahora los hilos nuevos
  pueden leer el repo y ver la historia de cada cambio.
- **Los EAs, con historial.** Antes había `.mq5` sueltos en tres sitios con nombres que no decían la versión real.
  Ahora están en `ea/` por versión (ver `ea/LEEME.md`).
- **Lo que sigue fuera:** los datos grandes y los .set de la cuenta real están en el PC; los dashboards (ORB Challenge
  Tracker, ficha del EA) son artefactos de claude.ai; la tarea de ofertas vive en Gmail; el contexto personal (bankroll,
  trabajo, planes) no se ha subido porque **el repo es público**.
- **Riesgo de que vuelva a separarse.** La memoria del proyecto y la carpeta compartida seguirán existiendo. Regla
  propuesta: cada análisis nuevo va al repo en `proyecto_ftmo/analisis/` y la memoria solo apunta a él.

## 4. Siguientes pasos que salen de esto

1. Revisar el .set de la 10K (`InpTrailFunded`, `InpFundedBreakevenR`) antes de que pase a fondeada.
2. Hacer una única versión del EA para todas las cuentas (tope de 21 días + CSV por cuenta + fondeada corregida) y
   probarla en el tester como la v019.
3. Escribir en `proyecto_ftmo/decisiones/` qué cuentas se compraron en el Black Friday y la decisión sobre The5ers.
