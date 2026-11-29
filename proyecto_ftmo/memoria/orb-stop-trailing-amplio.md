---
name: orb-stop-trailing-amplio
description: 26/10/2026: stop y trailing más amplios en ORB US100 descartados (más aciertos pero el edge por punto no cambia; no mejora fuera de muestra)
metadata:
  type: project
---
- 26/10/2026, a petición de Jorge: rejilla de stop k × 15 % ATR (k 1-3), trailing 2-6 R / 0,5-2 R y BE 0-2 R sobre la serie v018 2018-26 (1.810 ops), costes en puntos y tope 13×; MC 2-Step Swing 100K a 540 €.
- Resultado: con stop ×2 se acierta 43 % (vs 28-31 %), racha perdedora máx. 10 (vs 20) y DD a la mitad, pero R/op × k es constante (~0,14): el edge está en puntos y un stop más ancho al mismo % de riesgo equivale a bajar el riesgo. Al 2 %/1,5 %: actual +24.438 €/año, k1,25 +21.342 €, k1,5 +15.493 €, k2 +12.263 €. Subiendo el riesgo para igualar posición (k2 al 4 %/3 %) ≈ igual de media pero −10.000 € en 2023-26 y 12 cuotas/año: no pasa el protocolo. Lo que mejora es solo subir riesgo, y el control con stop actual mejora más.
- Trailing más amplio con stop actual (Jorge preguntó aparte, 26/10; probado hasta 8R/3R y 6R/4R): sube el R/op (0,074 → 0,137, sin trailing 0,147) pero en el reto el dinero queda igual (22.900-24.500 € vs 24.438 €, premio topado) y en la fondeada ningún trailing alcanza al BE +2 R.
- **GER40 (mismo estudio, 26/10):** 1.956 ops 2018-26 (Duka + FTMO), todas las combinaciones entre −0,03 y +0,03 R/op; con k ≥ 1,25 ninguna mejora a la actual en los dos periodos (k2 bien en 2018-22, ≈0 en 2023-26). Año 2-Step: actual +11.066 € vs control sin edge +10.137 €; k2 al 4 %/3 % +17.189 € vs control +14.399 €, con P10 −8.000 € y 16 cuotas. Sigue sin edge; informe analisis/2026-10-26-stop-trailing-ger40.md.
- **How to apply:** no cambiar `InpStopDailyAtrPct` (15) ni el trailing; si Jorge vuelve a preguntar, remitir a analisis/2026-10-26-stop-trailing-amplio.md (scripts en analisis/2026-10-26-stop-trailing-scripts/ y en el PC cartera/stop_amplio/). Relacionado: [[plan-proxima-cuenta-ftmo]]
