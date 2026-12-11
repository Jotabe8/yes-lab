# Método para crear EAs (versión 1, 2026-10-26)

> **13-11-2026: P0-P3 sustituidos por la búsqueda v3** (`BUSQUEDA_V3.md`): triaje aritmético T0, lugar más
> barato primero, simulación en precio medio, prueba única preregistrada sobre toda la historia y registro de
> motivos (`v3/registro_ideas.csv`). P4-P6 siguen igual.

Objetivo: decidir en horas, no en días, si una idea merece un EA, y que las que lleguen a MT5
tengan muchas más probabilidades de sobrevivir. Criterio final: **EV por cuota en FTMO 2-Step
por encima del control sin edge** y correlación baja con el ORB US100.

## 1. Qué nos ha enseñado este proyecto

- Más de 20 familias probadas desde el 2026-10-24; solo sobreviven el ORB US100 y el ORB GER40.
- Los efectos publicados ganan 0,02-0,05 % por operación, lo mismo que cuesta un CFD de prop.
  **El coste en R decide antes que la idea.**
- Dos pérdidas de tiempo repetidas: (a) escribir el EA antes de probar la regla en otros
  mercados (GER40 EMA20 murió después, en 14 mercados); (b) no comparar con un placebo con las
  mismas salidas (la dirección aleatoria daba +0,10 R: el edge era el corredor, no la entrada).
- Una cartera de retos tiene EV positivo incluso sin edge por la estructura de FTMO
  (control de la cesta de índices, `ea-indices/` en los archivos del proyecto). Un EA solo vale si **supera ese control**.

## 2. Qué hacen los que lo consiguen (resumen de la investigación)

| Fuente | Idea que adoptamos |
| --- | --- |
| Kevin Davey (*Building Winning Algorithmic Trading Systems*; biblioteca de 200 estrategias, unas 20 activas) | Prueba de viabilidad corta antes de nada; entrada y salida se prueban por separado; walk-forward, Monte Carlo e incubación de 3-12 meses; cartera de sistemas en sectores distintos y rotación mensual. |
| StrategyQuant (flujo oficial) | Generar, filtrar y luego "cross-checks": otros mercados, otros marcos temporales, spread/slippage peores, datos de mayor precisión (ticks reales), Monte Carlo y matriz walk-forward. |
| Build Alpha (prueba de ruido) | Volver a simular sobre 1.000 series con ruido añadido; si la original es mucho mejor que las ruidosas, está sobreajustada. |
| Bailey, Borwein, López de Prado y Zhu (2014) | Con más de 45 variantes en 5 años de datos es casi seguro sacar un Sharpe 1 en muestra con Sharpe 0 real. **Hay que contar los intentos.** |
| Harvey y Liu (*Backtesting*, 2015) | Recortar el Sharpe según el número de pruebas; las estrategias marginales caen; t ≥ 3 cuando se han mirado muchas. |
| Artículos de MQL5 sobre límites diarios en prop | Día por la hora del servidor, base = máx(balance, equity) al empezar, medir equity en cada tick, estado que sobreviva a reinicios, corte interno por debajo del de la firma. |

## 3. El embudo

Cada puerta tiene un tiempo máximo. Si no se pasa, **se descarta y se anota** en `DIARIO.md`
y en la memoria (regla de Jorge: no se deja nada "en reserva").

| Puerta | Tiempo máx. | Qué se hace | Se descarta si |
| --- | --- | --- | --- |
| **P0 Ficha** | 10 min | Hipótesis causal (quién pierde dinero y por qué), mercado, marco, ops/año esperadas, stop típico, **coste en R** = (spread + comisión) / stop con datos bid/ask. Mirar la lista de descartados de la memoria. **Origen** (`publicada` o `propia`) y **≥ 2 predicciones del mecanismo** además del dinero (§9). Si viene de un paper: replicar su cifra en su mercado y periodo (±25 %) antes de adaptar. | Ya está descartada; efecto publicado × 0,42 < 3 × coste; coste > 0,10 R; < 40 ops/año; o el efecto publicado es < 3 × coste. |
| **P1 Prueba rápida** | 1 h | Regla fija, sin optimizar, salida simple (N velas o stop/objetivo fijos). Ajuste **2011-2022 en índices y 2003-2022 en forex** (con 2018-22 la potencia para una ventaja tipo ORB es la mitad, ver calibración del 17-11). **A la vez en 3-5 mercados parecidos.** Placebo con las mismas salidas (dirección o hora aleatoria, 200 réplicas). **El mismo backtest sobre velas de paseo aleatorio** (`sinteticos.velas_paseo`, 20 réplicas): debe dar R bruta ≈ 0. Predicciones del mecanismo (`implicaciones=`), con quintiles y prueba de monotonía cuando la predicción es de dosis. | Ninguna predicción del mecanismo con t ≥ 2; bruto < 3 × coste; no supera el p95 del placebo; funciona en un solo mercado; el motor saca ventaja (o pérdida) en el paseo aleatorio con \|t\| ≥ 2. |
| **P2 Neto y estabilidad** | 2 h | Costes reales y al doble; años positivos; meseta de parámetros (vecinos ±20 % conservan la mitad del edge); si hay sospecha, prueba de ruido sobre los precios (no sobre las R). Explicaciones rivales de `hipotesis.RIVALES` (`rivales=`, aviso). | Neto ×2 ≤ 0; < 60 % de años positivos; pico aislado de parámetros. |
| **P3 Fuera de muestra** | 30 min | Se abre **una vez** 2023-2026. Si se miraron varias variantes, se pasa la matriz días × variantes (R netos de **todas**): **SPA** de Hansen (¿la mejor bate a no operar sabiendo que se miraron N?), **StepM** (cuáles) y **PBO** por CSCV. Sin matriz, t total contra el t corregido (tabla abajo) como aviso. Siempre: PSR y operaciones mínimas (MinTRL). Si viene de un paper, resultado antes y después de su publicación (`fecha_publicacion=`, aviso). | OOS ≤ 0 o t OOS < 1; PBO > 50 %. (SPA p > 0,05 solo es aviso.) |
| **P4 Prop** | 30 min | EV/cuota 2-Step (Monte Carlo por días) con la media **recortada** en (t requerido − 1,64) errores estándar, frente a la misma serie con media 0; correlación diaria con el ORB US100; **alfa de expansión** frente al índice comprado y los sistemas vivos (`factores=`); **probabilidad posterior por origen** (`origen=`). | EV recortada ≤ control; correlación > 0,3; alfa t < 1,64; posterior < 80 %. |
| **P5 MQL5** | 2 h | EA desde `PlantillaPropEA.mq5`, solo con lo probado; un revisor que solo ve el preregistro y el código comprueba que dicen lo mismo **antes** del Strategy Tester. Strategy Tester con ticks reales de FTMO en el mismo periodo. **Comparación operación a operación** con `comparar_ops.py` (CSV del EA contra las ops de Python). | Menos del 90 % de ops emparejadas, R media a más de ±20 %, corr de R < 0,9 o < 90 % de pares con \|ΔR\| ≤ 0,1 (primero se busca el fallo en la lista de diferencias; si es del modelo, se descarta). |
| **P6 Incubación** | 4-8 semanas | Demo o Free Trial de FTMO, sin tocar nada. Para **confirmar** edge en real hacen falta las ops mínimas (MinTRL) que da el embudo; 4-8 semanas solo detectan fallos de implementación. | Resultado fuera de la banda del Monte Carlo (p5-p95). |
| **Real** | continuo | `python -m metodo.vigilancia real.csv replica.csv` (14-11-2026, sustituye "parar si R < 0 tras 100 ops", fallo 1 de la auditoría v4): (a) cruce diario real vs réplica (día, lado, R ±0,25); (b) SPRT de Wald H1 +0,12 R / H0 0, α 5 %, β 20 %, que equivale a parar si la suma de R ≤ −42,1 + 0,06·n. | Cruce: > 10 % de días distintos en los últimos 20 → revisar ejecución. SPRT "parar" → se para la estrategia. |

`metodo/embudo.py` automatiza P0-P4 (salvo multi-mercado y meseta) con una tabla de operaciones (fecha, R bruta, coste en R):

```python
from metodo.embudo import embudo
print(embudo(ops, n_pruebas=24, corte_oos="2023-01-01", placebo=sim_aleatoria))

# con la matriz de todas las variantes miradas (añade SPA/StepM, PBO y Deflated Sharpe)
from metodo.robustez import matriz_diaria
m = matriz_diaria({"stop 0,15": ops_a, "stop 0,20": ops_b, ...})  # DataFrame(fecha, r) netos
print(embudo(ops, n_pruebas=24, corte_oos="2023-01-01", variantes=m))
```

**Prueba del motor (14-11-2026, `sinteticos.py`).** Baraja las velas reales entre días dentro de cada minuto del día y centra los rendimientos: conserva la forma de las velas, los huecos y la estacionalidad de la volatilidad, pero no hay nada que ganar. En el test, un ORB simulado bien da +0,008 R (t 0,4) y el mismo ORB con el fallo de la prima nocturna (`max(R, −1)` sin recorrer el stop) da +0,088 R (t 4,1). Un sesgo **negativo** también es un fallo: suele ser una regla pesimista para velas ambiguas (stop y entrada en la misma vela), que esconde ventaja.

```python
from metodo.sinteticos import velas_paseo
print(embudo(ops, n_pruebas=24, corte_oos="2023-01-01", placebo=sim_aleatoria,
             paseo=lambda s: mi_backtest(velas_paseo(velas_m1, s)).r_bruto))
```

**Mejoras del 17-11-2026 (investigación de evaluación honesta: arXiv 2608.27734, 2605.16895, 2604.15531).**

- **t agrupado por semana.** `embudo(..., agrupar="W")` (por defecto) calcula todos los t con error estándar de clúster por semana (`t_agrupado`), y con él el recorte de la EV de P4 y el MinTRL. Operaciones de mercados correlacionados del mismo día o semana no cuentan como independientes. `agrupar=None` vuelve al t por operación. Reversión DZ (ES/NQ/RTY/YM): t 9,42 → 5,70, OOS 4,39 → 3,17; ORB en juego v13: 3,35 → 3,25. Los dos siguen pasando.
- **Libro de pruebas** (`libro_pruebas.py`). `embudo(..., familia="nombre", regla={...})` apunta cada evaluación en `metodo/libro/` y usa como `n_pruebas` el máximo entre el dado y las reglas distintas del libro. `libro_pruebas.matriz(familia)` da la matriz días × reglas para SPA/PBO/DSR. Toda familia nueva se prueba con `familia=`.
- **Nulos con volatilidad agrupada** (`sinteticos.velas_nulo`, tipo `"garch"` o `"regimen"`). Como el paseo aleatorio, pero con rachas de días tranquilos y agitados. Obligatorio en P1 para reglas que filtran por volatilidad o dimensionan con ATR.
- **Prueba de truncado contra el lookahead** (`sinteticos.sin_fuga(senal, velas)`). La señal de cada vela no puede cambiar al borrar el futuro. El DSR no detecta fugas (un oráculo con lookahead da DSR 1,00), así que esta prueba es estructural y va en P1.
- **Calibración con ventajas plantadas** (`pruebas/calibrar_plantadas.py`, salida en `pruebas/calibrar_plantadas_salida.txt`): potencia y falsos positivos del embudo según tamaño de la ventaja y frecuencia. Al descartar en P1 por "no significativo", citar la potencia de esa tabla para el tamaño y frecuencia de la idea.

  Resultado (150-300 réplicas por celda, forma de ORB: −1 R el 62 %, coste 0,03 R, n_pruebas 10):

  | R neta | ops/año | Embudo completo | P1 2018-22 | P1 2011-22 |
  | --- | --- | --- | --- | --- |
  | 0 (nulo) | 40 / 80 / 250 | 6 % / 5 % / 1 % | 4 % / 4 % / 4 % | 4 % / 3 % / 2 % |
  | +0,05 | 40 / 80 / 250 | 11 % / 17 % / 21 % | 7 % / 11 % / 27 % | 9 % / 16 % / 38 % |
  | +0,10 | 40 / 80 / 250 | 31 % / 40 % / 75 % | 14 % / 25 % / 59 % | 27 % / 45 % / 89 % |
  | +0,20 | 40 / 80 / 250 | 53 % / 77 % / 96 % | 39 % / 57 % / 98 % | 67 % / 93 % / 100 % |

  Lectura: los falsos positivos están controlados (≤ 6 %), pero la potencia para ventajas del tamaño del ORB (+0,05 a +0,10 R, ~80-100 ops/año) es baja: P1 con 2018-22 mata 3 de cada 4. Con 2011-22 la potencia casi se duplica sin más falsos positivos, por eso P1 pasa a usar toda la historia. Un descarte en P1 de una ventaja pequeña y poco frecuente no demuestra que no exista: hay que decir "sin potencia" si la tabla da < 50 %. Con 4 mercados correlacionados (rho 0,6), el P1 por operación da 11 % de falsos positivos frente al 5 % por semana.
- **Origen de ideas.** Claude no propone ideas de su memoria (contaminación temporal y sesgo hacia lo que ya funcionó). Entran trabajos posteriores a la fecha de corte del modelo, o con ≥ 2 años de datos tras su publicación, con un mecanismo de flujo y una variable de estado medible. La tarea programada "Vigía semanal de literatura" (lunes 19:17 Madrid) deja la lista en `/mnt/project-files/vigia/`.
- **Variable de estado de cada sistema en real**: ver `VARIABLES_DE_ESTADO.md`.

**P5 operación a operación (14-11-2026, `comparar_ops.py`).** `python -m metodo.comparar_ops ops_python.csv EA_US100_ops.csv --desfase 7h` empareja por lado y hora (±5 min) y lista las ops que solo están en un lado y las 10 de mayor ΔR. La plantilla escribe ya apertura, precio de entrada, stop inicial y R bruta en su CSV; también lee los `ORB_*.csv` del EA en real (allí la hora es la de salida).

**Compilar al editar (14-11-2026, `hooks/compilar_mq5.py` + `.claude/settings.json`).** En el PC, cada vez que Claude edita un `.mq5` lo compila con el MetaEditor del laboratorio (`C:\MT5_Lab`, variable `MT5_LAB_METAEDITOR`), lee el log UTF-16LE y le devuelve errores y warnings para que los corrija. En la nube no hace nada. Nunca compila dentro de `MetaQuotes\Terminal` (la cuenta real: reescribir el `.ex5` reinicia el EA en sus gráficos). A mano: `python metodo/hooks/compilar_mq5.py EA.mq5` o `--log archivo.log`.

**Calibración (11-11-2026, ORB en 11 mercados × 4 aperturas = 43 variantes, `pruebas/calibracion_robustez.py`):**
PBO real 1,2 % (2018-26) y 3,8 % (2018-22) frente a placebo sin costes 60 % y 25 %: el PBO
separa bien y bloquea. SPA real p 0,12 (2018-26) y 0,09 (2018-22) frente a placebo con costes
0,91 y 0,39: ordena bien, pero con muchas variantes malas no llega a 0,05 ni con el ORB, así
que es aviso. El placebo bruto no vale como nula del SPA (stop corto + salida al cierre +
deriva alcista dan media > 0 sin costes).

`metodo/rapido.py` (23-11-2026, Numba): núcleo del ORB sobre las matrices M1 de `metodo/v9/datos/*_m1.npz` y placebo de
dirección con las mismas salidas. Una pasada de US100 2019-26 baja de 0,28 s a 0,7 ms (~400×); 1.000 réplicas de placebo,
0,4 s en lugar de ~5 min. Dependencias en `requirements.txt`.

`metodo/robustez.py` (requiere `pip install arch`): `spa()`, `pbo()`, `psr()`, `dsr()`,
`min_trl()`. Lectura del PBO: < 20 % bien, 20-50 % sospechoso, > 50 % elegir la mejor
variante no sirve. Referencia: el ORB US100 v018 da PSR 99,5 % y necesita ~750 operaciones
(~43 meses) para afirmar con 95 % que su Sharpe es > 0; 100 operaciones en real no bastan
para confirmarlo, solo para detectar que algo va muy mal.

**t requerido según el número de variantes miradas** (una cola, 5 %, Bonferroni):
1 → 1,64 · 10 → 2,58 · 50 → 3,09 · 100 → 3,29 · 1.000 → 3,89 · 25.000 → 4,6.
Cuenta todo: parámetros, mercados, horarios y salidas probados, aunque no se presenten.

## 4. Reglas para ir rápido

1. **Preregistro de 5 líneas** antes de mirar datos: regla, mercados, periodo, métrica, umbral.
2. Una idea por hilo y presupuesto de tiempo; si una puerta se alarga el doble, se para.
3. Primero el bruto en varios mercados, después los detalles. Nunca al revés.
4. Siempre un control: placebo con las mismas salidas y, en P4, la misma serie sin edge.
5. Nada de rescates: si falla, no se añaden filtros para salvarla (eso suma pruebas).
6. El EA se escribe después de P4. El Strategy Tester confirma la simulación, no la descubre.
7. Datos: M1 bid/ask de Dukascopy (hora servidor = NY+7) y ticks de FTMO; D1 de
   `data/ohlc`, no de `data/dukascopy` (corruptos).

## 5. Dónde buscar (más probabilidad por hora invertida)

Lo que tiene más opciones frente al coste de un CFD: **operaciones con recorrido grande en R
(stop amplio respecto al spread), pocas por día, en horas de liquidez**, y efectos causados
por **flujos obligados** (alguien tiene que comprar o vender pase lo que pase), no por
patrones de precio.

Candidatas no probadas en este proyecto, en orden:

1. **Deriva previa al FOMC condicionada a volatilidad alta** (Lucca y Moench; Quantpedia:
   ~109 pb con la volatilidad implícita por encima de la mediana frente a ~10 pb por debajo).
   8 ops/año: no pasa P0 como EA solo; únicamente como complemento en la cuenta del ORB.
2. **Ideas generadas en masa con corrección honesta**: si se hace una búsqueda amplia (tipo
   StrategyQuant), fijar antes el número de variantes; el recorte de la EV en P4 cobra la
   búsqueda. La de 25.000 reglas intradía ya se hizo sin supervivientes: solo tiene sentido
   en un espacio nuevo (otros marcos o eventos).

Probada con el método el 2026-10-26 y descartada: **rebalanceo 60/40 de fin de mes**
(Harvey, Mazzoleni y Melone, 2025) en 7 índices; ver la sección 7.

Ya descartadas (no repetir): ver la memoria del proyecto; incluye reversión a la media, RSI(2),
momentum de cierre y de última media hora, cambio de mes, trend following y TSMOM, noticias,
VWAP, ORB fuera de US100/GER40, pares, BTC intradía, prima nocturna, Halloween, carry/COT,
Bollinger en oro, Supertrend, pullback de Pons, NNFX D1, entrada aleatoria, scalping M1-M15 y
EMA20 GER40.

## 7. Calibración (2026-10-26)

El embudo se probó con dos casos de resultado conocido y una idea nueva
(`metodo/pruebas/`). La primera versión tenía dos fallos que se corrigieron:

| Caso | Versión 1 | Versión 2 (actual) | Esperado |
| --- | --- | --- | --- |
| ORB US100 v018 (en real en FTMO), 50 pruebas supuestas | Descartado solo por t 2,46 < 3,09 | **Pasa**: EV recortada +3.683 € vs control +1.923 € | Pasa |
| GER40 EMA20 (murió luego en 14 mercados) | Descartado | **Descartado en P1**: bruto 1,7× coste, neto ×2 −0,025 R, EV recortada < control | Cae |
| Rebalanceo 60/40, US500 (idea nueva) | Descartado, pero la EV pasaba (+2.848 € vs 1.569 € de otro simulador) | **Descartado en P0/P1**: 12 ops/año, bruto 1,3× coste, bajo el p95 del placebo | — |

Correcciones: (1) la "prueba de ruido" sobre las R era inútil (daba 100 % a todo) y se quitó;
(2) el control de EV ahora se simula igual que la estrategia (misma serie con media 0) y la
EV se calcula con la media recortada por el número de pruebas, en vez de bloquear por t.

Rebalanceo 60/40: 110 meses (2016-11 a 2025-12) con IEF como bono. Bruto en US500 +0,063 R/op
(t 0,63) y fuera de muestra +0,02; con |señal| > 2 % sube a +0,18 R pero t 1,36 y el p95
del placebo es +0,13. La señal manda corto el 70 % de los meses y comprar esos mismos días
da +0,086 R: lo que se ve es la deriva alcista, no el flujo. Europa sale algo mejor en
ajuste y se da la vuelta en prueba. Tiempo total con el método: unos 20 minutos.

## 8. Qué predice el fuera de muestra (v17, 20-11-2026)
Medido en 4.284 reglas diarias reales (`metodo/v17/INFORME.md`): las reglas con t ≥ 3 en el ajuste retienen ≈ 26 % del
t fuera (sin deriva). El recorte del embudo solo cuadra si `n_pruebas` es TODO lo mirado: usar siempre `familia=`
(libro). Juzgar la familia por la media de sus variantes (aviso "media de la familia"), no por la mejor. Probadas y
sin valor: prueba de ruido OHLC, Walk Forward Correlation, estabilidad por mitades, vol/DD como selector, BHY global
(mata el control positivo). Meseta: mejora marginal, no puerta. PBO: redundante con el t.

## 9. La hipótesis, como en los papers (29-11-2026)

Informe: `/mnt/project-files/metodo-papers/INFORME.md`. En la parte estadística el embudo ya iguala a un buen paper.
Lo que faltaba es el lado de la hipótesis. Herramientas en `metodo/hipotesis.py`, conectadas a `embudo()`:

1. **Predicciones del mecanismo** (`implicaciones={nombre: t}`). El preregistro dice quién está obligado a operar y
   saca de ahí ≥ 2 predicciones que no sean "gana dinero": dónde debe ser mayor (dosis-respuesta), en qué ventana
   aparece y no en otra, qué mercado lo debe tener más fuerte y cuándo debe morir (cambio de norma o de horario).
   P1 exige al menos una con t ≥ 2. Sin ellas, aviso.
2. **Monotonía en lugar de umbrales** (`hipotesis.monotonia(x, r, grupos=semanas)`, prueba MR de Patton y
   Timmermann 2010). Si la predicción es de dosis, se ordena por quintiles de la variable y el efecto debe crecer en
   todos los saltos (p ≤ 0,05). No se busca "el mejor umbral", porque eso suma pruebas.
   Preregistrar el rango donde debe crecer: muchos mecanismos predicen "crece y luego se aplana" (revisión de los
   vivos, `revision_vivos/RESULTADOS.md`: la reversión DZ cae de +0,35 a 0 en 3 quintiles de IBS y la MR estricta la tumba en la zona plana).
3. **Previa según el origen** (`origen=`, Harvey 2017). Posterior = previa × factor de Bayes mínimo exp(−t²/2), con
   el t agrupado de toda la muestra. Previas del registro: publicada con mecanismo 5 % (3 de ~60), propia 2 % (0 de
   ~45, Laplace). P4 exige ≥ 80 %: t 2,94 si es publicada, 3,25 si es propia. Casos: ORB en juego 91 %, reversión DZ
   ≈ 100 %, tendencia cripto v19 53 % (cayó en P5). Revisar `hipotesis.PREVIA` al cerrar cada ronda.
4. **Replicar antes de adaptar y recortar por publicación** (McLean y Pontiff 2016: −26 % fuera de muestra y −58 %
   tras publicarse). P0 usa como efecto esperado el publicado × 0,42 (`efecto_publicado=`). `fecha_publicacion=`
   enseña en P3 la media antes y después; un ratio muy por debajo de 0,42 indica que ya está arbitrado.
5. **Alfa de expansión** (`factores=` DataFrame diario con el índice comprado y los sistemas vivos; Newey-West).
   La correlación < 0,3 no basta: un sistema puede estar poco correlado y no aportar nada que no den los demás.
6. **Explicaciones rivales** (`rivales={...}`, lista en `hipotesis.RIVALES`): beta o deriva, timing de volatilidad,
   rebote bid-ask o precio rancio, horario o DST, régimen único, lookahead y stop mal recorrido. Los 3 artefactos
   del registro (clase E) eran de esta lista.

Qué sobrevive a la publicación (para elegir qué adaptar): primas por asumir un riesgo que otros no quieren, flujos
forzados que se repiten por norma o contrato, y efectos caros de arbitrar. Caen más los de t muy alto en el paper y
los baratos de explotar (Hou, Xue y Zhang 2020; Chen y Velikov 2023: con costes y tras publicarse, casi cero).

## 6. Plantilla MQL5

`metodo/PlantillaPropEA.mq5`: solo se rellena `Senal()` (y `Gestionar()` si hay
break-even o trailing). Ya incluye:

- Lotes por % de riesgo con `OrderCalcProfit` (redondeo hacia abajo; no abre si el stop no cabe).
- Corte diario interno (4 % del balance inicial desde la base del día) y total (8 %) con
  estado guardado en variables globales: sobrevive a reinicios del terminal.
- Parada al alcanzar el objetivo del reto, horario de entradas, cierre a una hora o el viernes,
  máximo de operaciones por día, filtro de spread, un mágico por EA y símbolo.
- CSV de operaciones cerradas en `Common/Files` para comparar con Python en P5.

No está compilada en este entorno: compilar en MetaEditor y corregir avisos antes de usarla.

## Fuentes

- StrategyQuant, flujo de trabajo: https://strategyquant.com/doc/strategyquant/workflow/
- Prueba de ruido de Build Alpha: https://seeitmarket.com/?p=48626
- Bailey et al., sobreajuste por iteración: https://www.cxoadvisory.com/big-ideas/insidiousness-of-overfitting-investment-strategies-via-iterative-backtests
- Harvey y Liu, *Backtesting* (resumen de Man Group): https://www.man.com/insights/backtesting
- Deflated Sharpe Ratio: https://papers.ssrn.com/abstract=2460551
- Kevin Davey: https://algoadvantage.substack.com/p/036-kevin-davey-part-i-its-all-about
- Límite diario en un EA de prop: https://www.mql5.com/en/blogs/post/777235
- Rebalanceo institucional: https://www.nber.org/papers/w33554 y https://quantreturns.substack.com/p/front-running-the-rebalancers
- Deriva pre-FOMC: https://quantpedia.com/?p=4197

## 10. Auditoría del embudo: tres caminos para ventajas pequeñas (04-12-2026)

Informe: doc "¿Es realista el embudo?" y `/mnt/project-files/auditoria-embudo/`. El embudo no deja pasar falsos
positivos y acierta al matar anomalías que murieron al publicarse (cambio de mes en el S&P 500: t 5,5 antes de 1987,
≈ 0 en 2011-26), pero exige a cada idea sola un Sharpe neto de 0,8-1,3. Tres caminos nuevos, todos opcionales:

1. **`origen="extension"`** (previa 15 %, t 2,50 para 80 %): la MISMA regla de un sistema que ya pasó P4, sin
   cambiar parámetros, en otro mercado o sitio. Sale del registro: 1 de 10 extensiones llegó a F (Laplace ≈ 17 %).
2. **Cesta preregistrada** (`metodo/cesta.py`): varios miembros fijados antes de mirar, entran todos, la cesta
   toma la previa más baja y pasa el embudo entero como una sola estrategia (`riesgo` repartido).
3. **`t_historia=`** (`hipotesis.t_tras_publicar`): t de la misma regla con historia diaria larga, solo después
   de publicarse. La posterior usa el mayor de los dos t si aquí el neto es > 0 con t ≥ 1 (si no, bloquea).

Calibración (`pruebas/calibrar_palancas.py`, 150 réplicas, n_pruebas 3, forma de ORB, coste 0,03 R):

| Caso | Antes | Con la palanca |
| --- | --- | --- |
| Nulo (falsos positivos), las tres | 0-1 % | 0-1 % |
| Extensión, +0,10 R, 80 / 250 ops/año | 11 % / 65 % | 17 % / 75 % |
| Cesta de 4 × +0,10 R (80 ops/año cada una) | 37 % alguna suelta | 69 % la cesta |
| Cesta de 4 × +0,05 R | 5 % | 15 % |
| Cesta mixta +0,10 / +0,05 / 0 / 0 | 13 % | 4-7 % (los miembros vacíos diluyen: así debe ser) |
| Sharpe 0,6, historia diaria 1960-2026 publicada en 2000 + 8 años intradía | 13-15 % | 25-35 % |

Lectura: los falsos positivos no suben. La potencia sube, pero menos de lo esperado, porque además de la posterior
siguen frenando el fuera de muestra 2023-26 (t ≥ 1 con solo 4 años) y el bruto ≥ 3 × coste; esas dos puertas no se
han tocado.

**Puertas de fuera de muestra y bruto ≥ 3× coste** (`pruebas/calibrar_puertas.py`, 150 réplicas; ahora configurables
con `MIN_T_OOS` y `MIN_BRUTO_VS_COSTE`, valores sin cambiar). Bajar el bruto a 2× no cambia NADA en ningún caso
(cuando el bruto está entre 2× y 3×, la posterior o el fuera de muestra ya lo paran). Pedir solo signo en el fuera de
muestra sube la potencia 2-12 puntos (cesta 4 × +0,10 R: 69 → 81 %) y los falsos positivos de 0 a 0 sin ventaja, pero
de 13 a 17 % si el coste real es 2,5× el medido. Ese escenario (coste mal medido) es el mayor riesgo de falso positivo
con cualquier variante: la defensa es medir bien el coste (tabla de horquillas FTMO reales), no las puertas. Se dejan
como están.
