# Proyecto: sistemas de trading rentables para prop firms (FTMO)
Resumen maestro para migrar a otro proyecto. Estado a **25/10/2026**. Autor del trabajo: Jorge con Claude.
Todo lo de abajo está respaldado por los informes `RESULTADOS_*.md` de este paquete.

---

## 1. Objetivo y forma de trabajar
- **Objetivo:** tener varios sistemas de trading rentables y descorrelacionados (EAs de MT5) y multiplicar beneficios en prop firms. Preferencia por un enfoque **rápido y agresivo**, aceptando pagar más challenges, buscando el equilibrio entre cuotas y retiros.
- **Diversificar = sistemas distintos**, no el mismo EA en los mismos instrumentos en varias firmas.
- **No se escribe un EA en MT5 hasta que la simulación en Python sea prometedora.**
- **Protocolo anti-sobreajuste** (aplicado a todo):
  1. Hipótesis y rejilla de parámetros fijadas **antes** de mirar resultados.
  2. Periodo de selección y periodo de validación separados (holdout que se abre una sola vez).
  3. Costes reales: spread de la apertura + 0,05 R/op de deslizamiento.
  4. Se exige que la mayoría de la rejilla sea positiva (meseta, no pico) y que el resultado aguante fuera de muestra.
  5. Paridad Python ↔ backtest MT5 (real ticks) antes de usar un EA.

## 2. Estado del challenge en curso
- **FTMO 1-Step 10K**, login 531498006, servidor FTMO-Server3, pedido 24706980 del 13/10/2026 (le aplica la regla *Consistency*).
- EA: `ORB_US100_AGR_v017_BUILD_I_1` en US100.cash M5, **riesgo bajado al 1 %** (`InpRiskP1Pct`).
- Último estado leído (cierre 23/10/2026): **balance 10.137,43 $**, suelo de pérdida máx. 9.137,43 $, faltan 862,57 $ para +10 %. 6 operaciones reales (14–23/10; la suma de las 6 da exactamente +137,43 $).
- Probabilidad de pasar desde ese punto al 1 % con el histórico 2018-2026: ~52 % (~21 operaciones).
- Límite operativo: el EA solo opera si el PC está encendido antes de las 15:40 hora de España (16:40 servidor). El 16/10 se perdió una sesión por un apagado de Windows.

## 3. Sistemas: qué funciona y qué no

### Validados
| Sistema | Resultado | Uso |
|---|---|---|
| **ORB US100** (rango 10 min de la apertura de NY, dirección de la vela, stop 15 % ATR diario, trailing 3R/1R) | 2018-2026: 2.038 ops, PF 1,17, **+0,116 R/op** bruto, 8 de 9 años positivos. Funciona también en mercado bajista (2018, 2022). Punto débil: volatilidad extrema (2020: −0,06 R/op). Peor drawdown 37 R. | Sistema principal |
| **ORB US100 + filtro de volatilidad** (no operar si ATR% diario > percentil 90 de 252 días) | R/año 6,1→8,8 (2018-22) y 27,7→32,2 (2023-26); drawdown 51→45 R; 2020 −26→−15 R. Paridad MT5 verificada (corr R 0,992). | **EA v018, para la próxima cuenta** |
| **ORB GER40** (apertura Xetra 09:00) | 2021-12→2026-05: 1.012 ops, PF 1,11, +0,074 R/op, correlación 0,017 con US100. Paridad MT5 verificada. | Débil: solo demo/forward. No mejora la cartera |

### Descartados (con datos)
| Idea | Motivo |
|---|---|
| PullbackTrend D1 (12 pares) | Reconstruido: PF 0,86-1,21; el PF 2,03 del informe original no se reproduce |
| VWAP Mean Reversion US100 | PF 0,88 en MT5 |
| Mean reversion índices (Connors), NNFX, PropFirmSniper, Asian breakout, Donchian | Sin edge o EV negativo |
| Reversión a la media / fade del gap / momentum media sesión (GER40, oro, FX) | 0-12 de 12 combinaciones positivas fuera de muestra, sin consistencia |
| Swing RSI(2) D1 en índices y oro | Sin edge en selección; ~5 ops/año |
| Momentum de cierre (Gao 2018, Baltussen 2021) | US100 ≈0 neto e invertido en 2024-26 |
| Cambio de mes, deriva nocturna, pre-FOMC | Desaparecidos según datos propios y la propia literatura |
| Trend following multiactivo (32 mercados, 2010-2025) | Sharpe bruto ≈0; costes CFD 6-11 %/año; FTMO no tiene bonos |
| Trend following FX con 2 posiciones (TP + runner), + filtro de volumen y salida por indicador | 1.536 + 432 combinaciones; PF fuera de muestra 0,8-0,95 |
| Búsqueda masiva de reglas intradía (25.422 reglas, 6 mercados) | Ninguna significativa en el holdout 2024-26 |
| Breakout de noticias IPC/NFP en US100 (14:30 España) | Breakout −0,31 R/op en validación; fade sin significación |
| ORB en 12 índices más | Edge bruto pequeño (+0,01 a +0,11 R) que el spread se come: S&P 500 +0,009, Dow −0,008, Russell −0,027, FTSE −0,082, Euro Stoxx −0,228, CAC −0,047, IBEX −0,301, AEX −0,128, Hang Seng −0,090, ASX −0,125 |
| ORB en Nikkei | **En el límite:** +0,108 R bruto, +0,008 neto. Solo reconsiderar si el spread real de FTMO del JP225.cash en la apertura de Tokio (02:00 España) es claramente < 7 puntos |
| ORB en forex (EURUSD, GBPUSD, USDJPY, apertura Londres) | ≈0 tras costes; el forex no tiene apertura real |

**Candidatas débiles** (positivas en los 3 periodos de la búsqueda masiva, sin significación; solo para demo): oro a las 07:30 España siguiendo el movimiento de 2 h; USDJPY a la 01:00 servidor contra el movimiento de 1 h.

**Conclusión general:** en los mercados de FTMO, el edge explotable de estos datos es el ORB del US100 y, en segundo plano, el del GER40.

## 4. EAs (carpeta `MQL5\Experts` del MT5 de FTMO)
| EA | Estado | Notas |
|---|---|---|
| `ORB_US100_AGR_v017_BUILD_I_1.mq5` | En uso en el challenge actual | Magic 261017. No tocar |
| **`ORB_US100_AGR_v018.mq5`** | **Para la próxima cuenta**, paridad verificada | Filtro de volatilidad (`InpVolFilter`, p90, 252 días); 2-Step; cuenta 100.000; riesgo 2 % reto / 1,5 % fondeada; trailing también en fondeada (`InpTrailFunded`); sin stop a entrada en fondeada; magic 261018; CSV `ORB_AGR_v018_*.csv`; festivos y FOMC hasta 2027 |
| `ORB_GER40_v100.mq5` | Demo/forward | Horas en hora de Fráncfort convertidas con cambios de hora (0 errores en 1.826 días); magic 261040. Ojo: en fondeada quitaba trailing (revisar antes de usarlo en real) |
| Descartados | `MQL5\Experts\_Archivo` | Ver `LEEME_ARCHIVO.md` |

Backtest MT5 de la v018 (2021-10→2026-09, 100K, 1:100): PF 1,25, +0,166 R/op, peor día 3,14 %, máx. 19 pérdidas seguidas. Simulador del tester: 35 cuotas (17.115 $), 45 retiros (179.778 $), neto +162.663 $ en 5 años (una sola trayectoria, orientativo).

## 5. Reglas de FTMO verificadas (ftmo.com, oct 2026)
- **1-Step:** objetivo 10 %, pérdida diaria 3 %, pérdida máx. trailing EOD (mayor saldo de cierre − 10 %, sin tope en el inicial). Tras un retiro la pérdida máx. **se reinicia** al 90 %. Reparto 90 %. Cuota no reembolsable.
- **Consistency** (sustituye a Best Day Rule en pedidos desde 12/10/2026): mejor día ≤ 50 % del beneficio total neto, para pasar y para cobrar. **Penaliza al ORB**, cuyo beneficio se concentra en pocos días grandes. Instant: 30 %. 2-Step: no tiene.
- **2-Step:** fase 1 +10 %, fase 2 +5 %, 4 días mínimos por fase, diaria 5 %, máx. 10 % estática, reparto 80 %, cuota devuelta con el primer retiro.
- **Noticias:** en la cuenta fondeada **Standard** no se puede abrir ni cerrar (ni saltar stop) 2 min antes/después de noticias señaladas → posible incumplimiento. **Swing (solo 2-Step) está exenta.** El 5,7 % de las salidas del ORB caen en la ventana de las 16:00 España.
- Fines de semana: libres en evaluación; la fondeada Standard debe cerrar antes del fin de semana.
- **Capital máximo: 400.000 $ fondeados por trader o por estrategia** (suma de cuentas).
- Copia entre cuentas propias de FTMO permitida dentro del límite. Otras firmas: FundedNext prohíbe operaciones idénticas entre cuentas y limita a 300.000 $ por estrategia EA. Copiar el mismo sistema entre firmas puede motivar denegación de retiros.
- Índices de Asia disponibles: JP225.cash, HK50.cash, AUS200.cash.
- Precios 1-Step: 10K 79 €, 25K 199 €, 50K 319 €, 100K 499 €, 200K 999 €. 2-Step: 89 / 250 / 345 / 540 / 1.080 €. La simulación del 100K usó 439 €, que era un precio con promoción (verificado 25/10): ver corrección en la sección 6.

## 6. Punto de equilibrio y simulaciones económicas
- Con las reglas oficiales (Consistency), **el 2-Step es mejor producto para el ORB que el 1-Step.**
- **Punto de equilibrio:** 2-Step, **2 % de riesgo en reto y 1,5 % en fondeada**, en el **mayor tamaño posible** (hasta 400.000 $). 2,5 % es un precipicio (un deslizamiento > 1,2 R rompe el límite diario).
- **Corrección 25/10/2026 (precio):** la tarifa del 2-Step 100K es **540 €**. Los 439 € de esta simulación eran un precio con promoción (agregadores lo muestran tachado desde 540 €), no garantizado al comprar. La cuota no cambia las operaciones simuladas, solo resta 101 € por cada cuota pagada y no devuelta. Estimación con 540 €: **neto medio unos 600-880 € menos** (Swing ≈ +17.500 €; Swing + v018 ≈ +18.700 €), P10 de la v018 ≈ −1.700 €, cuotas gastadas 7,5 × 540 = 4.050 €, caja peor momento ≈ −1.600 € (mediana) y ≈ −5.400 € (10 % peor). Las conclusiones no cambian. Cifra exacta pendiente: ejecutar `scripts/cartera/anio_100k.py` (ya con 540 € por defecto) en el PC, donde están los datos.
- **1 año, 2-Step 100K (cifras con 439 €, ver corrección arriba), recompra ilimitada, ORB base:**
  | Variante fondeada | Neto medio | P10 | Mediana | P90 | Años positivos | Cuotas/año |
  |---|---|---|---|---|---|---|
  | Swing | +18.272 € | −1.823 € | +15.819 € | +41.250 € | 87 % | 8,7 |
  | Standard + cierre 15:57 España días de noticia | +16.772 € | −2.165 € | +14.334 € | +38.242 € | 86 % | 8,6 |
  | Standard sin protección | +14.699 € | −3.289 € | +12.233 € | +35.702 € | 83 % | 9,4 |
  | **Swing + filtro de volatilidad (v018)** | **+19.382 €** | **−813 €** | +16.841 € | | **89 %** | **7,5** |
- Caja necesaria: el peor momento del año va ~−1.300 € (mediana) y hasta ~−4.400 € en el 10 % peor con 439 €; con 540 €, ~−1.600 € y ~−5.400 €.
- 1 año, 1-Step 10K con presupuesto 632 € (regla de 8 cuotas), reglas oficiales: 1 % +789 €, 1,5 % +965 €, 2 % +388 €.
- Escalar a 4 × 100K multiplica ganancias y pérdidas a la vez (mismas operaciones).
- Supuestos clave: el edge del backtest se mantiene en vivo (solo 6 operaciones reales hasta ahora); las reglas de FTMO no cambian. No es asesoramiento financiero.

## 7. Pendientes y recordatorios
1. **Próxima cuenta: FTMO 2-Step tipo Swing, 100K (o mayor), con el EA `ORB_US100_AGR_v018`** (2 % reto / 1,5 % fondeada).
2. **Antes de comprar la Swing:** verificar su apalancamiento en índices. El ORB al 2 % mueve 9-13× la cuenta (máx. 20× por `InpMaxNotionalX`). Si no llega a ~15×, bajar riesgo o limitar `InpMaxNotionalX`.
3. **Al llegar a la fondeada (si fuera Standard):** revisar la regla de noticias; el filtro de noticias del EA está desactivado. Activar cierre preventivo solo en días de noticia (cerrar todos los días a las 15:57 mata el edge: R medio −0,007).
4. **VPS:** cuando se pase el primer challenge y se compre la segunda cuenta.
5. **Consulta a la gestoría** sobre paro y fiscalidad (IRPF/RETA) antes del primer retiro.
6. Opcional: forward en demo del ORB GER40 y de las dos candidatas débiles (oro 07:30, USDJPY 01:00).
7. Opcional: mirar el spread del JP225.cash a las 02:00 España; si < 7 puntos, revisar el ORB Nikkei.
8. Seguimiento semanal: cruzar las operaciones reales con el simulador (señal, dirección, R, deslizamiento).

## 8. Datos disponibles (PC de Jorge)
- `Prop Firm Challenges\data\`: US100 M1 FTMO (2021-01→2026-09), US100 M1 Dukascopy 2018-2022, M1 Dukascopy 2018→2026-10 de XAUUSD, EURUSD, GBPUSD, USDJPY, Nikkei, Hang Seng, ASX 200, S&P 500, Dow, Russell 2000, FTSE, Euro Stoxx 50, CAC, IBEX, AEX. `D1\`: 32 mercados diarios Dukascopy 2010-2025.
- GER40: ticks FTMO 2021-11→2026-05 en `Documents\GER40.cash_*.csv` (2,8 GB).
- Descargadores Dukascopy (Anaconda Prompt, reanudables, caché en `duka_cache_*`): `descarga_duka_us100.py`, `_multi.py`, `_asia.py`, `_indices.py`, `_d1.py`. Dukascopy corta conexiones si se lanza en paralelo: una descarga cada vez.
- Serie de R del ORB 2018-2026: `walkforward\orb_R_2018_2026.csv`, `orb_news_2018_2026.csv`, `orb_feat.pkl`.

## 9. Contenido del paquete
- `00_RESUMEN_PROYECTO.md` — este documento.
- `informes\` — todos los `RESULTADOS_*.md` y documentos de análisis.
- `EAs\` — v017 (en uso), v018 (próxima cuenta), GER40 v100.
- `scripts\` — simuladores y validaciones en Python, por carpeta de origen.
