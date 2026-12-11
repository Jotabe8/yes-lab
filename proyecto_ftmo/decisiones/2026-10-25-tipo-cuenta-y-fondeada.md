# Tipo de cuenta y configuración de la fondeada: 09/10 frente a 25/10

Fecha: 25/10/2026. Resuelve las incongruencias 1 y 2 de la migración (1-Step/Swing y trailing/BE/riesgo en la fondeada).

## 1. Tipo de cuenta: 1-Step (09/10) frente a 2-Step Swing (25/10)

**Por qué difieren:** no es que un análisis esté mal, es que cambiaron las reglas y los datos entre medias.

| | 09/10 | 25/10 |
|---|---|---|
| Regla de FTMO modelada | Best Day Rule (mejor día ≤ 50 % de los días **positivos**) | **Consistency** (pedidos desde el 12/10/2026): mejor día ≤ 50 % del beneficio **total neto**, para pasar y para cobrar. El 2-Step no la tiene |
| Suelo del 1-Step | Trailing que se bloqueaba en el inicial | Trailing EOD sin tope (verificado en ftmo.com el 24/10) |
| Datos | 628 operaciones (2024-2026) | 2.038 operaciones (2018-2026, incluye 2018, 2020 y 2022) |
| Noticias en fondeada | "Al ORB no le afecta" | El 5,7 % de las salidas del ORB caen en la ventana ±2 min de las 16:00 España → en Standard es posible incumplimiento |
| Resultado | 1-Step 2 %/0,75 %: 3.240 $/año (10K) | 1-Step 10K con Consistency: +388 a +965 €; 2-Step 2 %/1,5 %: mejor en todos los tamaños |

El ORB gana en pocos días grandes (la cola de operaciones > 3 R), justo lo que castiga Consistency. Por eso el 1-Step ha dejado de ser el mejor producto. El descarte de la Swing del 09/10 se apoyaba en que las noticias no afectaban; con el dato del 5,7 % sí afectan: en el año simulado 2-Step 100K, Swing +18.272 € frente a Standard con cierre en días de noticia +16.772 € y Standard sin protección +14.699 €.

**Propuesta:** vale el 25/10 → **2-Step Swing 100K**.

**Lo que sigue abierto del 09/10 (y es real):** el apalancamiento de la Swing en índices (hasta 1:30 en divisas; índices menor, sin confirmar). El ORB al 2 % mueve 9-13× la cuenta (tope 20× con `InpMaxNotionalX`, "Exposicion maxima = X veces la cuenta"). Si FTMO da menos de ~15× en US100 en Swing, la alternativa es **2-Step Standard con cierre preventivo solo en días de noticia** (−1.500 €/año aprox.), no volver al 1-Step. También falta cuadrar el precio: la simulación usó 439 € y la web marca 540 € (≈ −100 €/cuota, ~−750 €/año con 7,5 cuotas).

## 2. Fondeada: riesgo, trailing y BE

### Riesgo 0,75 % → 1,5 % (`InpRiskFundedPct`, "% de riesgo por trade en la cuenta fondeada")
**Por qué difieren:** el 0,75 % se eligió para el 1-Step (pérdida diaria 3 %, suelo móvil). El 2-Step tiene diaria 5 % y máx. 10 % estática, con más margen. La rejilla del 24/10 en 2-Step probó 1,5/1,5 y 2/1,5 % y ganó 2 % reto / 1,5 % fondeada. 2,5 % es precipicio.
**Propuesta:** vale el 1,5 % del 25/10. Esto sí está probado.

### Trailing y BE (`InpTrailFunded`, "Trailing stop tambien en la fondeada (v0.18)"; `InpFundedBreakevenR`, "Fondeada: stop a entrada al ganar X R (0 = off)")
**Por qué difieren:** aquí el 25/10 **no hizo una comparación**. Las simulaciones del 24-25/10 usan la serie de R del ORB con trailing 3 R/1 R en todas las fases, así que "trailing también en fondeada" es una herencia de esa serie, no un resultado. El backtest de la v018 en el tester es una sola trayectoria con esa configuración, sin alternativa al lado.

Las únicas comparaciones directas son del 09/10 y del 16/10, y las dos dieron **stop a entrada a +2 R mejor que el trailing en la fondeada** (16/10: BE +2 R por encima de sin trailing 3.043 $ y de 5 R/3 R 2.765 $). Motivo: en la fondeada los retiros son lineales y la cola vale dinero; el trailing la recorta.

Pero eran 1-Step 10K al 0,75 %. En 2-Step al 1,5 % pesan dos cosas en sentido contrario:
- A favor de BE/sin trailing: el pago sigue siendo lineal, cuanto más R/op mejor.
- A favor del trailing: al 1,5 % el peor DD histórico (37 R) es más de medio 10 %; el trailing baja el DD (32 R → 21-27 R en el estudio del 09/10), y perder la fondeada cuesta una cuota y un reto.

Nadie sabe cuál gana sin simularlo.

**Propuesta:** repetir la comparación del 09/10 en el modelo 2-Step 100K (`anio_100k.py`) con tres variantes en la fondeada: trailing 3 R/1 R (v018), BE a +2 R (v017) y sin nada. Necesita la serie por operación con el máximo favorable (`orb_feat.pkl`, en el PC). No corre prisa: la fondeada llega de mediana a los 43 días hábiles y estos parámetros no actúan hasta `InpStage` = 2; el reto se opera igual con cualquiera de las tres. Si hubiera que decidir hoy sin datos, el BE a +2 R es lo único con evidencia directa.

## Resultado (25/10/2026, tarde)
Jorge eligió simular antes de decidir. Resultado en `knowledge/investigacion-2026-10-25/informes/cartera__RESULTADOS_FONDEADA_VARIANTES.md`: en 2-Step 100K al 1,5 %, BE a +2 R da +25.157 €/año de media frente a +17.488 € con trailing (y sin gestión +25.009 €), mejor en los dos periodos y con menos DD (35 R frente a 59 R). **v018 corregida:** `InpTrailFunded` = false, `InpFundedBreakevenR` = 2. El reto se queda con trailing 3 R / 1 R.
