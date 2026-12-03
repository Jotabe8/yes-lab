# Preregistro: ORB US100 en días con dato macro a las 8:30 (03-12-2026)

Escrito y subido antes de calcular ningún resultado. Lo aprueba Jorge (03-12, tarjeta de decisión) tras la
valoración de análisis fundamental/sentimiento (doc https://claude.ai/artifact/VNpWBsPjwugnQ7pnLcMpjG):
la única prueba con mecanismo y datos gratis es esta.

## Mecanismo e hipótesis
El ORB vive de que la apertura de contado de NY concentra información nueva y prisa por operar
(Zarattini-Aziz). La revisión de vivos (PR #71) no pudo confirmar ese mecanismo en el ORB US100.
Si es cierto, los días con un dato fuerte una hora antes de la apertura (NFP o IPC, 8:30 NY) deberían
dar más R por operación que el resto.

## Datos
- M1 Dukascopy precio medio 07:00-16:55 NY (`metodo/v9/datos/*_m1.npz`, x[día, minuto, (o,h,l,c,spr)],
  minuto 0 = 07:00), US100 y US500, 2012-01 → 2026-11. ATR(14) diario de `*_diario.csv` (solo días previos).
- Fechas oficiales NFP, IPC y FOMC: `metodo/v9/eventos.csv` (BLS, Fed).
- Réplica ORB (igual que v14/base): rango 9:30-9:39, dirección = vela del rango (se salta si |C−O| < 0,1·(H−L)),
  entrada a la apertura de las 9:40, stop 0,15·ATR comprobado minuto a minuto (huecos a la apertura del
  minuto), salida al cierre de las 15:59. Sin filtro de volatilidad en la prueba principal.
  Control de calidad: correlación de R con `metodo/v14/base/US100_*.csv` ≥ 0,8; si no, se para y se revisa.
- Coste por operación en R = 0,007 % del precio / (0,15·ATR), como en filtro_vol.

## Pruebas (3 variantes como máximo; fijadas ahora)
- **N1 (decide).** Diferencia de R neta media: días NFP o IPC frente al resto, US100 2012-26, t agrupado
  por semana (error de Welch con clúster). **Pasa** si t ≥ 2,0 en 2012-26 **y** la diferencia es > 0 en
  2012-18 **y** en 2019-26.
- **N2 (implicación del mecanismo).** Dentro de los días NFP/IPC, partir por la mediana de |precio 9:29 −
  precio 8:29| / ATR. Predicción: la mitad de "sorpresa grande" da más R que la de "sorpresa pequeña".
  Se informa el signo y el t; confirma si diferencia > 0.
- **N3 (contraste).** Días FOMC (dato a las 14:00, después de la entrada) frente al resto. Predicción:
  sin diferencia (|t| < 2). Si los FOMC salen igual de "buenos" que los 8:30, el efecto no es de la noticia
  previa a la apertura.
- **Placebo.** Mismas fechas NFP/IPC + 7 días naturales (mismo día de la semana), quitando las que caigan en
  otro evento. N1 debe superar al placebo.
- **Réplica.** N1 en US500 (mismas reglas). Debe tener el mismo signo.
- Informativo (no decide): N1 con el filtro p90 del EA aplicado.

## Regla de decisión
- **Mecanismo confirmado** si N1 pasa, el placebo no pasa, US500 da el mismo signo y N2 > 0. Se apunta como
  confirmación del ORB US100. NO se toca el EA: cualquier uso (p. ej. más riesgo esos días) iría a un
  preregistro aparte con el embudo completo.
- **Resultado negativo** (días 8:30 peores con t ≤ −2): se anota que el filtro de noticias de la Standard
  fondeada no cuesta R.
- **Sin diferencia** (lo demás): la vía de noticias/sentimiento queda cerrada para siempre (salvo dato
  nuevo de pago que Jorge decida comprar).
- Potencia: ~45 días NFP/IPC con señal al año menos solapes → ~300 ops en 14 años; σ ≈ 1,6-2,2 R → solo se
  detecta ≈ 0,3 R. Previa estimada ~1/5.
