# Preregistro: ¿mezclar Centinela con el ORB en la fondeada Palpatine 364?

Escrito el 22-12-2026, antes de tener operaciones reales que lo decidan. Jorge (22-12): «Mezclamos ORB con Centinela
solo cuando las operaciones indiquen que es una mejora notable». Mientras tanto, la 364 lleva solo el ORB al 0,5 %.

## Qué se compara
- **ORB solo 0,5 %** (lo aprobado) frente a **ORB 0,35 % + Centinela 0,35 %**. Una sola comparación: no se prueban
  otros repartos ni riesgos el día de la prueba (cada variante extra es una prueba más, METODO §4).
- Script: `prueba_mezcla.py` (misma simulación que `fondeada-364/combos_364.py`; con los datos de hoy reproduce
  sus cifras exactas: 779 € frente a 867 € desde oct-2021, 901 € frente a 818 € desde 2023).

## Fecha
**Sábado 17-04-2027**, con datos hasta el viernes 16-04. En el tester, entre el 21-12 y el 16-04 de cada año
Centinela hizo de 52 a 58 operaciones (13,8 al mes de media), así que se esperan unas 50 reales desde el 21-12-2026.
El lunes 12-04-2027 se pide a Jorge que pase el Strategy Tester (hace falta para A y C).

## Datos
- Reales: `operaciones-live/ops_live.csv`. Centinela = filas con ea `Centinela*` desde el 21-12-2026 (Dooku 345 o
  la cuenta que lo lleve después). ORB = filas `ORB_US100*`, una por día (mediana de R de las cuentas gemelas).
- Tester: Centinela v003 en el MT5 de laboratorio, US100.cash M5, ticks reales, del 01-11-2026 al 16-04-2027,
  depósito 100.000 al 0,1 % (sin cortes), CSV con el formato de siempre (cierre;...;precio_entrada;sl_inicial;r_bruto).

## Condiciones (todas deben cumplirse para recomendar la mezcla)
- **A. Fidelidad.** Real frente a tester en el mismo periodo, emparejando por día y hora de cierre (±10 min):
  ≥ 90 % de las operaciones de cada lado emparejadas y diferencia media de R entre −0,10 y +0,10.
  Si la cuenta de Centinela se paró (−9 % o reto suspendido), se compara solo hasta su última operación.
- **B. Periodo real.** R media real de Centinela > 0, y en los días reales desde el 21-12 la mezcla termina con un
  resultado igual o mejor que el ORB solo y con una caída máxima igual o menor.
- **C. Simulación actualizada** (series alargadas con lo real hasta el 16-04 y el tester para nov-dic 2026):
  el retiro típico de la mezcla es ≥ 1,10 × el del ORB solo **desde oct-2021 y también desde 2023**, y la
  probabilidad de perder la cuenta en 12 meses no sube más de 2 puntos. Hoy pasa desde 2021 (+11 %) y no desde 2023 (−9 %).

## Resultado (lo decide el script, en este orden)
1. Menos de 40 operaciones reales de Centinela → **muestra insuficiente**: ORB solo, repetir a las 100.
2. A falla → **no mezclar**: lo real no se parece al tester; revisar Centinela antes de nada.
3. A, B y C pasan → **mejora notable**: se propone mezclar. Lo decide Jorge.
4. Falta el tester → **incompleta**: no se recomienda mezclar hasta completarla.
5. B y C fallan → **no mezclar**.
6. Cualquier otro caso (pasa una de B/C, o C solo en un periodo) → **en duda**: ORB solo y repetir a las
   100 operaciones reales de Centinela (hacia agosto de 2027) con estos mismos umbrales, sin cambiarlos.

## Qué se puede concluir con unas 50 operaciones y qué no
- **Sí:** si Centinela en real hace las mismas operaciones que el tester (A se mide operación a operación, y ahí
  50 bastan para ver un fallo de montaje, horario o deslizamiento).
- **No:** si Centinela tiene ventaja. Con 50 operaciones el error típico de la R media es ±0,22 R, más grande que
  la ventaja esperada (+0,07 R desde 2023, +0,14 desde 2021). Un resultado real bueno o malo es compatible con
  ventaja cero y con ventaja buena. Tampoco se puede probar con 4 meses reales que la mezcla sea mejor: B solo
  evita mezclar si lo real va claramente en contra.
- Por eso la condición que más pesa es C, y C ya hoy falla desde 2023. Lo más probable el 17-04 es «en duda» o
  «no mezclar». Que salga «mejora notable» exigiría que Centinela vaya bien en real y que eso levante también los
  años recientes.
