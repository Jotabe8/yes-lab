# FundingPips Labs001 (100.000 $ por 99 $): simulación con nuestros EAs — 22-12-2026

## CIFRA HONESTA (actualizado 22-12, reglas confirmadas desde el PC)
El límite del 3 % se fija para siempre en 100.000 $ (caso A) y no hay plazo de 6 meses. ORB con −0,05 R + Centinela con 1 pb en la misma cuenta,
al 0,15 % cada uno, por una compra de 99 $ en 12 meses (`sim_honesto.py`, `salida_honesto.txt`):
| Noticias en Master | Aprueba | Llega a cobrar | Cobros si cobra | Neto medio |
|---|---|---|---|---|
| Sin recorte | 61 % | 39 % | 4,4 | +1.350 $ |
| Central (≈22 % de días con noticia fuerte a las 10:00 ET) | 61 % | 35 % | 4,1 | +1.145 $ |
| Techo (noticia todos los días) | 62 % | 23 % | 3,1 | +500 $ |
Noticias: el 15 % de las ops del ORB y el 22 % de las de Centinela cierran a ±5 min de las 14:30/16:00/20:00 Madrid; si todas tuvieran noticia
se perderían 0,087 R/op (ORB) y 0,138 R/op (Centinela). El 0,2 % da casi lo mismo (+1.230 $ central); 0,1 % y 0,25 % peor.

## Reglas usadas
La web oficial (fundingpips.com, help.fundingpips.com) está bloqueada desde la nube; reglas de la lectura del coordinador
desde el PC + reseñas (propfirmcircle, propfirmxl, cryptoslate):
- Evaluación de 1 fase: +5 %. Pérdida diaria 1 % (contada intradía; tocar −1 % = suspendida). Pérdida máxima 3 % que sube con el saldo al cierre de cada día.
- Master: mismas pérdidas. Cobro cuando el saldo está ≥ +3 % y el día gana ≥ 200 $; se retira lo que pase de +2 %, máx. 1.000 $ por petición; reparto 85 %. Cierre obligado cada día (nuestros EAs ya son intradía).
- **Duda que cambia el resultado:** si el límite del 3 % deja de subir al llegar a 100.000 $.
  - Caso A (cryptoslate): se fija en 100.000 $ para siempre.
  - Caso B (peor): nunca se fija; sube con cada máximo y no baja al cobrar.

## Método
Series diarias en R: ORB US100 v018 (2018-26), ORB con −0,05 R de estrés (≈ referencia real +0,07 R), Centinela (tester 2021-26, y con 1 pb de deslizamiento),
V2 en juego (2012-26), ORB+Centinela en la misma cuenta. Bootstrap por bloques de 20 días hábiles, 4.000 caminos de 12 meses desde la compra.
Script: `sim_labs001.py`; tablas: `resultados.csv`, `salida.txt`, `salida_riesgo_bajo.txt`.

## Resultado por UNA compra de 99 $ (12 meses), caso A / caso B
| Sistema | Riesgo/op | Aprueba | Llega a cobrar | Cobro medio | Neto medio |
|---|---|---|---|---|---|
| ORB US100 v018 | 0,25 % | 50 / 43 % | 28 / 25 % | 1.050 / 790 $ | +950 / +690 $ |
| ORB con estrés −0,05 R | 0,25 % | 37 / 34 % | 18 / 16 % | 540 / 460 $ | +440 / +365 $ |
| Centinela | 0,25 % | 73 / 71 % | 52 / 50 % | 2.230 / 1.950 $ | +2.130 / +1.855 $ |
| Centinela con 1 pb | 0,25 % | 56 / 51 % | 33 / 30 % | 1.125 / 900 $ | +1.025 / +800 $ |
| V2 en juego | 0,25 % | 45 / 44 % | 23 / 22 % | 1.000 / 590 $ | +900 / +490 $ |
| ORB + Centinela | 0,15 % cada uno | 78 / 72 % | 60 / 55 % | 2.850 / 2.300 $ | +2.750 / +2.200 $ |

- El riesgo bueno es muy bajo: 0,2-0,25 % por operación (0,15 % si van dos EAs juntos). Con 0,5 % o más, dos pérdidas el mismo día o un hueco tocan el −1 % diario y la probabilidad cae (V2 y ORB+Centinela se hunden a 0,5 %).
- Por debajo de 0,15 % la evaluación tarda más de 8 meses y no da tiempo a cobrar en el año.
- La cuenta Master casi nunca sobrevive 12 meses: con el saldo en +2 % tras cada cobro solo quedan 8 R de margen, y nuestras rachas malas llegan a −20 R. Es una máquina de cobrar 1-3 retiros y morir.
- El resultado típico (mediana) de una compra suelta es perder los 99 $; la ganancia viene de que, cuando sale bien, se cobran varios miles. EV positivo con todos los sistemas a 0,25 %.
- Recomprar al suspender sube el EV (p. ej. ORB 0,5 %: +4.400 $ en A con ~8 compras al año), pero exige 500-1.000 $ de cuotas al año.

## Lo que no está modelado
- Beneficio anulado ±5 min de noticias fuertes en Master (podría tocar algún cierre a las 16:00 Madrid).
- Posible plazo de 6 meses por fase (una reseña lo cita): castigaría los riesgos bajos.
- Diferencias de horquilla/contrato US100 de FundingPips frente a FTMO; prohibición de VPS (MT5 en el PC).
- Centinela es reciente (hallado el 16-12): su backtest es la cifra más optimista. La referencia honesta es "ORB con estrés" y "Centinela con 1 pb".

## Dos cuentas escalonadas (22-12, `sim_dos_cuentas.py`)
Misma configuración (ORB + Centinela 0,15 %, prudente, noticias central); 2.ª cuenta k días hábiles después; 198 $ de cuotas.
| Retraso | Alguna cobra | Las dos cobran | Neto medio total |
|---|---|---|---|
| mismo día | 35 % | 35 % | +2.300 $ |
| 1 mes | 42 % | 29 % | +2.240 $ |
| 3 meses | 46 % | 23 % | +2.160 $ |
| 6 meses | 54 % | 17 % | +2.230 $ |
Escalonar no cambia la media pero sube la probabilidad de cobrar algo; mismo día = dos copias de la misma suerte.

## Preparación de los EAs (22-12, `sets/`)
- FundingPips permite EAs propios; los de terceros solo si gestionan riesgo u órdenes. Copy trading con otros y cobertura entre cuentas, prohibidos.
- .set nuevos (sin tocar el código): ORB v024 en modo 1-Step (diaria 1 %, máx 3 % que sigue al máximo, objetivo 5 %, sin regla del mejor día, sin subir riesgo cerca del objetivo, colchón 0,3 %) y Centinela v003 (cortes internos 0,9 % / 2,9 %, sin tramos, para en +5,1 % en evaluación). Riesgo 0,15 % cada uno, números mágicos distintos.
- Pendiente de comprobar al abrir la cuenta: hora del servidor de FundingPips (ORB `InpSessionStart`, Centinela `InpDesfaseNY`).
- **Fallo encontrado (Master):** el ORB v024 compara la equidad con el saldo del inicio del día; un cobro de 1.000 $ a mitad de día lo leería como −1 % y daría la cuenta por perdida (deja de operar). No afecta a la evaluación. Arreglo: versión nueva que no cuente los retiros, o pedir los cobros con el EA parado y reiniciarlo.
- Noticias: en evaluación no hay regla. En Master, el filtro que tienen es el de FTMO (±2 min, lista de FTMO); no cubre la regla de FundingPips (±5 min, todas las noticias fuertes). Pérdida estimada ya incluida en la cifra honesta.

## Variantes de gestión (23-12, `sim_gestion.py`, `salida_gestion.txt`)
Base: ORB+Centinela 0,15 %, prudente, noticias central: aprueba 63 %, cobra 36 %, neto +1.135 $. Validado en 2021-10→2024-03 y 2024-04→2026-09 por separado.
- **Recomprar una vez si suspende: única mejora clara en las dos mitades** → cobra 45 %, neto +1.360 $ (cuota media 134 $).
- Evaluación al 0,2 %: +60 $ de media pero aprueba y cobra menos; empate.
- Menos riesgo en Master, freno cerca del límite, más colchón antes de cobrar: empeoran.
- Reparto desigual ORB/Centinela: gana en una mitad y pierde en la otra → azar.
