# Simulación 1 año: ORB US100 en FTMO 2-Step 100K (cuota 439 €, precio con promoción; tarifa 540 €) — 24/10/2026 (anio_100k.py)
> **Corrección 25/10/2026 (precio):** la tarifa del 2-Step 100K es **540 €**. Los 439 € de esta simulación eran un precio con promoción (agregadores lo muestran tachado desde 540 €), no garantizado al comprar. La cuota no cambia las operaciones simuladas, solo resta 101 € por cada cuota pagada y no devuelta. Estimación con 540 €: **neto medio unos 600-880 € menos** (Swing ≈ +17.500 €; Swing + v018 ≈ +18.700 €), P10 de la v018 ≈ −1.700 €, cuotas gastadas 7,5 × 540 = 4.050 €, caja peor momento ≈ −1.600 € (mediana) y ≈ −5.400 € (10 % peor). Las conclusiones no cambian. Cifra exacta pendiente: ejecutar `scripts/cartera/anio_100k.py` (ya con 540 € por defecto) en el PC, donde están los datos.

Supuestos: reto 2 % / fondeada 1,5 % por operación; fase 1 +10 %, fase 2 +5 %, 4 días mínimos por fase; pérdida diaria 5 %, máx. estática 10 %;
retiro cada 10 días hábiles al 80 %, cuota devuelta con el primer retiro; recompra ilimitada tras fallo; ORB 2018-2026 (+0,116 R bruto) con coste extra 0,05 R/op;
10.000 años simulados, bootstrap por bloques de 20 días; 1 $ = 1/1,12 €.
Regla de noticias (fondeada Standard): no abrir/cerrar ni saltar stop 2 min antes/después de noticias señaladas; puede tratarse como incumplimiento.
El 5,7 % de las salidas del ORB caen en 16:58-17:02 servidor (16:00 hora España, noticias de las 10:00 NY). Días de noticia supuestos: 14 % (~36/año).

| Variante fondeada | Neto medio | P10 | Mediana | P90 | P(neto>0) | Cuotas/año | Incumpl. noticias/año |
|---|---|---|---|---|---|---|---|
| Swing (exenta de la regla) | +18.272 € | −1.823 € | +15.819 € | +41.250 € | 87 % | 8,7 (3.820 €) | 0 |
| Standard + cierre 16:57 servidor en días de noticia | +16.772 € | −2.165 € | +14.334 € | +38.242 € | 86 % | 8,6 | 0 |
| Standard sin protección | +14.699 € | −3.289 € | +12.233 € | +35.702 € | 83 % | 9,4 | 0,61 |
| Standard sin protección, doble de salidas en ventana | +11.714 € | −4.171 € | +9.258 € | +30.823 € | 78 % | 9,9 | 1,10 |
Llega a fondeada el 99 % de los años (mediana 43 días hábiles). Caja: el peor momento del año es −1.317 € de mediana y −4.390 € en el 10 % peor.
Cerrar a las 16:57 todos los días mataría el edge (R medio −0,007): solo en días de noticia.
Pendiente verificar: apalancamiento de la cuenta Swing en índices frente al nocional del ORB (2 % de riesgo con stop 15 % ATR ≈ 9-13x).
