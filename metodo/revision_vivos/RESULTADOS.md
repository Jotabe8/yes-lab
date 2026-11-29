# Resultados: los 3 sistemas vivos con las puertas nuevas (29-11-2026)

Preregistro: `PREREGISTRO.md`. Script: `python -m metodo.revision_vivos.revisar` (salida completa en `salida.txt`).

## Resumen

| Puerta | ORB US100 | ORB en juego | Reversión DZ |
| --- | --- | --- | --- |
| t por semana (toda la muestra) | 3,86 | 3,05 | 6,15 |
| Posterior por origen (≥ 80 %) | 99 % | 85 % | ≈ 100 % |
| Antes → después de publicar (esperado × 0,42) | +0,127 → +0,295 R (× 2,3) | +0,209 → +0,255 R (× 1,2) | +0,255 → +0,278 R (× 1,1) |
| Alfa de expansión vs NDX y los otros dos (t ≥ 1,64) | t 3,71 | t 3,19 | t 6,05 |
| Fuera de muestra 2023-26 | +0,263 R, t 2,97 | +0,247 R, t 1,90 | +0,320 R, t 3,51 |
| **Implicaciones del mecanismo** | **NO: 0 de 2** | **Sí: 1 de 2** | **NO: 0 de 2 (estricto)** |
| Veredicto de `embudo()` | DESCARTAR (solo por implicaciones) | Pasa | DESCARTAR (solo por implicaciones) |

R neta media por quintil (de menor a mayor valor de la variable):

- ORB US100, `rrango`: −0,10 / +0,28 / +0,09 / +0,28 / +0,30. `rvol`: +0,21 / +0,20 / +0,27 / +0,18 / −0,00.
- ORB en juego, `rrango` (todos los días): +0,02 / +0,02 / +0,02 / +0,12 / +0,15 (falla la MR por un −0,005 entre
  Q1 y Q3). En juego frente a días tranquilos: +0,218 vs +0,018, t 2,77 → **cumple**.
- Reversión DZ, IBS de menor a mayor (IBS < 0,5): +0,35 / +0,27 / +0,12 / −0,01 / −0,01. VIX: +0,10 / +0,35 / +0,26
  / +0,30 / +0,35.

## Lectura

1. **Nada que pare un sistema.** Los tres pasan holgadamente todo lo que mide si la ventaja sigue ahí: ninguno se ha
   degradado tras publicarse (al revés de lo típico, McLean-Pontiff espera × 0,42), cada uno aporta alfa propio
   frente a los otros dos y al índice, y la probabilidad posterior es alta en los tres.
2. **El fallo es de las implicaciones, y no es igual en los tres:**
   - *Reversión DZ*: la dosis-respuesta está, pero de forma escalonada. La R cae de +0,35 a ≈ 0 en los tres primeros
     quintiles de IBS y luego se aplana, que es justo lo que predice el mecanismo (sin presión vendedora no hay nada
     que revertir). La MR estricta la tumba por −0,007 en la zona plana. **Es un error del preregistro, no del sistema.**
     Con el VIX, solo el quintil más tranquilo es flojo.
   - *ORB en juego*: confirma la predicción central (los días en juego ganan y los tranquilos no).
   - *ORB US100*: **ni el tamaño del rango ni el volumen ordenan el resultado.** La única pauta es que el quintil de
     rango más pequeño pierde (−0,10 R) y el de más volumen da ≈ 0. Es una ventaja estadística sólida (t 3,86, fuera
     de muestra y después de publicarse) sin un mecanismo que hayamos podido confirmar.
3. **Qué se hace:** no se toca ningún EA (la regla de no rescatar vale igual para los vivos; el filtro de rango pequeño
   sería una prueba nueva con su propio preregistro, y los filtros del ORB ya se probaron en noviembre sin mejora).
   Para el ORB US100, al no tener mecanismo confirmado, la vigilancia en real (SPRT de `vigilancia.py`) es la defensa
   principal.

## Cambio al método que sale de aquí

La prueba MR recorre todo el rango de la variable, y muchos mecanismos predicen "crece y luego se aplana". Desde
ahora, el preregistro de una implicación de dosis fija **el rango donde debe crecer** (p. ej. IBS < 0,3) o usa la
diferencia entre extremos. `monotonia()` devuelve J en la dirección probada y solo da monótono con J > 0.
