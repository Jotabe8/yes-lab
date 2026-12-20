# Resultados (19-12-2026) — preregistro en `PREREGISTRO.md` (commit f57523a, antes de correr nada)
Salidas: `centinela_estres_salida.txt`, `reversion_ftmo_salida.txt`. Ninguna regla se ha tocado.

## Parte 1 · Centinela
| # | Resultado | Veredicto |
|---|---|---|
| C1 | Stops reales del ORB US100 (15 en FTMO): exceso medio −0,001 R (peor −0,06). Centinela con ticks reales (16 ops): 0,23 pb en stops, 0 en entradas | Deslizamiento real ≈ 0,1-0,25 pb por lado |
| C2 | Con 0,5 pb por lado extra (2-5 veces lo medido): 2012-26 +0,134 R t 4,24 (+22,8 R/año); 2020-26 t 3,03 | **Pasa** |
| C3 | 2012-19 (no visto por el autor) +0,184 R t 4,14; 15/15 años positivos (14/15 con 0,5 pb) | **Pasa** |
| C4 | Días que el ORB v024 pierde: Centinela −0,14 R de media (v018 2012-26: −0,14). Peores 10 % de meses del ORB: v024 −53,9 R, Centinela +1,9 R (EA −4,5); v018 −245 R, Centinela −33,5 R | **No protege** el día malo; amortigua el mes malo |
| C5 | Fase 1, A con ORB 2 %: A suspende 36 %. C con ORB: las dos a la vez 36 %. C con Centinela 0,5 %: C suspende 7 %, las dos a la vez 3 %; al 1 %: 21 % y 9 % (independencia daría 7,6 %) | Casi independientes a nivel de cuenta |
Aviso: 2023-26 es su tramo flojo: con 0,5 pb +0,106 R t 1,75 (+18 R/año), frente a +40 R/año del ORB v024 en esos años.

## Parte 2 · Reversión IBS en FTMO (US100/US500/US30 cash, M1 2018-26)
D1: el ORB pierde sobre todo los días de **hueco pequeño** (|hueco| < 0,15 ATR: −0,11 R) y tras un cierre de ayer a media vela; gana tras cierre en máximos (IBS > 0,8: +0,51 R). Solo descriptivo, no se toca el EA.
| # | Resultado | Veredicto |
|---|---|---|
| H1 | R1 reto: 738 ops, neto +0,181 R, t semanal 2,71, por fecha 2,78 (+15 R/año, peor −6,0 R) | Pasa justo |
| H2 | 2023-26 neto +0,207 | Pasa |
| H3 | R2 fondeada (fuera el viernes): neto +0,137, t semanal 2,23 pero **por fecha 1,68** | **No pasa** |
| H4 | Coste ×2: R1 +0,076, R2 +0,085 | Pasa |
| H5 | Corr. diaria con ORB −0,03 (v024) / −0,06 (v018); en días que el ORB pierde gana +0,04/+0,06 R | Pasa: es el único que gana cuando el ORB pierde |
| H6 | Cuenta: ORB 2 % solo ganancia/racha 1,55, P(2 fases) 44 %; + reversión 0,3 % × 3: 1,50 y 46 %; peor día −3,3 % → −4,0 % | **No pasa**: aporta +4 %/año y suma colas |
**Veredicto: descartada para FTMO** (falla H3 y H6). Sigue solo en Darwinex (revisión 16-01).
