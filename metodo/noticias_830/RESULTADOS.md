# Resultados: ORB US100 en días con dato macro a las 8:30 (03-12-2026)

Preregistro: `PREREGISTRO.md` (commit fcf7f91, subido antes de calcular). Salidas: `salida.txt`, `salida_fomc.txt`.

## Control de calidad
Réplica ORB US100 2012-26: 3.443 ops, neto +0,140 R, coste 0,037 R. Frente a `v14/base`: 3.384 días comunes,
mismo lado 100 %, corr R 0,965 (≥ 0,8, válida).

## Veredicto: NO PASA. Las noticias de las 8:30 no cambian el ORB.
| Prueba | Resultado | Listón | |
|---|---|---|---|
| N1 US100 2012-26 | 316 ops +0,149 R vs resto +0,139 → dif +0,011, t +0,07 | t ≥ 2 | No |
| N1 2012-18 / 2019-26 | +0,076 (t 0,34) / −0,046 (t −0,21) | ambos > 0 | No |
| N2 sorpresa grande vs pequeña | dif −0,005, t −0,02 | > 0 | No |
| Réplica US500 | dif −0,018, t −0,12 | mismo signo | No |
| Placebo +7 días | dif −0,240, t −1,86 | — | (ruido) |
| Informativo con filtro p90 | dif +0,044, t 0,26 | — | — |
Solo NFP +0,151 (t 0,64), solo IPC −0,130 (t −0,65): ruido. Por año el signo alterna (8 negativos de 15).

Consecuencias según la regla preregistrada:
- Mecanismo del ORB US100 por "información antes de la apertura": no confirmado (sigue como en PR #71).
- Vía noticias/sentimiento CERRADA (salvo dato nuevo de pago que Jorge decida comprar).
- El filtro de noticias de la Standard fondeada no cambia la esperanza de los días 8:30 (≈ 0 de diferencia).
- Potencia (corrección al preregistro): hay ~24 días NFP/IPC al año, no ~45; los 316 ops coinciden con ~300.

## Hallazgo secundario (N3, contraste FOMC): NO preregistrado como decisión
La predicción era "sin diferencia" y salió lo contrario: los días FOMC el ORB réplica pierde.
- US100: −0,465 R vs +0,157 (t −3,02); 2012-18 t −2,16, 2019-26 t −2,15. US500: −0,500 vs +0,111 (t −3,54).
- Con salida a las 13:59 (como el cierre FOMC del EA): US100 −0,351 (t −3,79), US500 −0,405 (t −3,63).
- Pero en la serie real del v018 2018-26 (trailing, cierre FOMC, etc.): 54 ops FOMC −0,045 R vs +0,129 resto
  (dif −0,17, t ≈ −0,6): el EA real ya se protege en gran parte. Ganancia de saltar los FOMC ≈ 1 R/año.
- Lectura: la mañana previa al FOMC el mercado espera y las rupturas fallan (coherente con la "calma pre-FOMC"
  publicada). Es un hallazgo mirado, no una prueba: no autoriza a tocar el EA. Si se quisiera usar, iría a un
  preregistro propio con las reglas exactas del EA en el Strategy Tester; con ≈ 1 R/año no lo recomiendo ahora.
