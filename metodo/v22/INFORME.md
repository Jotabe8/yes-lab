# v22 — ¿Se puede sacar ventaja del rollover en los CFD de las prop? (29-11-2026)

**Veredicto: no. Las tres vías se caen en P0.** El rollover es el momento en que el bróker cobra
(horquilla ancha y swap con margen), no una fuente de flujo forzado que podamos capturar. Las dos
formas de "ganarle" al rollover que sí existirían (que la réplica del roll de futuros esté mal o
cobrar swap positivo por los dos lados) son justo lo que FTMO prohíbe.

Pedido de Jorge: "potenciar el punto débil, la poca ventaja en los mercados que permiten las props,
usando el rollover". Se cubren las tres lecturas: (a) rollover diario, (b) roll mensual o
trimestral de los CFD que siguen futuros, (c) el swap como ventaja.

## Reglas de FTMO que afectan (leídas el 29-11-2026)

Página de prácticas prohibidas (ftmo.com/en/forbidden-trading-practices, versión del 2-11-2026):

1. **Explotar errores de los servicios**, "knowingly or unknowingly", con ejemplos de precios mal
   mostrados, retrasos o feed lento. Cualquier ventaja que salga de que el CFD replique mal el roll
   del futuro (salto de precio sin su ajuste de swap, o al revés) cae aquí.
2. **Gap trading**: prohibido abrir operaciones con noticias o resultados programados, o "two hours
   or less before a relevant financial market is closed for at least two hours". Aplica a fines de
   semana y a las pausas diarias de ≥ 2 h (p. ej. índices europeos y asiáticos por la noche).
3. Posiciones opuestas coordinadas entre cuentas: prohibido (dentro de una misma cuenta sí se puede).
   Esto cierra el "arbitraje de swaps" entre firmas o cuentas.
4. Operaciones **no replicables en mercado real**.
5. Swing frente a Standard (FAQ de FTMO): Swing quita la restricción de noticias y la de "holding
   positions past market close for more than 2 hours". Las 3 cuentas compradas son **Standard**,
   así que cualquier idea que necesite cruzar fines de semana no se puede usar en ellas.

No aparece nada sobre swap ni rollover como tales: no está prohibido cobrar o pagar swap, pero tampoco
hay ningún hueco en la norma que lo convierta en ventaja.

## (a) Rollover diario (17:00 NY = 00:00 servidor FTMO)

**Mecanismo propuesto:** a las 17:00 NY los proveedores de liquidez retiran precios (cambio de fecha
valor en FX, pausa de CME en futuros), la horquilla se abre y se cobra el swap. Quien no quiere pagar
swap (o el triple del miércoles) cerraría antes y reabriría después.

**Por qué no hay flujo explotable:** el cierre "para no pagar swap" es de minoristas, pequeño y de los
dos lados (largos y cortos pagan los dos por el margen del bróker). No hay nadie *obligado* a operar
en una dirección. La horquilla ancha es un coste que paga quien cruza, no un precio que se pueda
desvanecer: el precio medio no se mueve, solo se separan bid y ask.

**Comprobación rápida en datos** (`oro_rollover.py`, XAUUSD H1 bid/ask Dukascopy 2012-26):

| Hora NY | Horquilla mediana (pb) | Precio medio en esa hora | Bruto / horquilla |
|---|---|---|---|
| 16:00 (antes de la pausa) | 2,00 | +0,58 pb (t 3,1) | 0,29 |
| 18:00 (reabre) | 5,89 (p90 10,7) | +1,22 pb (t 3,8) | 0,21 |
| 19:00 | 2,54 | +0,54 pb (t 2,3) | 0,21 |
| Reversión 18:00 contra la sesión | 5,89 | +0,64 pb (t 2,9); 2023-26 +0,33 | 0,11 |

Hay patrón estadístico (es la deriva del oro en Asia, ya descartada en `darwinex/PREREGISTRO_ORO_ASIA.md`),
pero el bruto es 0,1-0,3 veces la horquilla. La puerta exige 3 veces. Además el +1,22 pb de la hora de
reapertura puede ser en parte artefacto de la horquilla asimétrica al reabrir (rival "rebote bid-ask o
precio rancio"). Con la horquilla de FTMO en oro (≈ 1 pb en sesión, más ancha al reabrir) tampoco llega.

Antecedentes que ya cubrían esta ventana: búsqueda de 25.422 reglas intradía a todas las horas en oro,
FX e índices (sin supervivientes; incluye 16:00-19:00 NY), fade de hueco intradía (descartado),
deriva nocturna de índices US (bruto 1-2 pb, spread nocturno 0,04-0,10 R), reversión nocturna de
cruces FX (v7, bruto ≈ comisión). En índices europeos y asiáticos, abrir antes de su pausa larga es
además gap trading prohibido.

**P0: no pasa** (bruto < 3 × coste; sin flujo forzado con dirección).

## (b) Roll mensual o trimestral de los CFD que siguen futuros

Los CFD ".cash" de FTMO en crudo, gas e índices se construyen sobre el futuro y el roll se compensa
(ajuste de precio o de swap). Dos casos:

- **La réplica es correcta**: el precio es continuo y el coste o ingreso del roll llega por el swap.
  Lo que queda es la prima de estructura temporal (corto en contango, largo en backwardation;
  Gorton, Hayashi y Rouwenhorst 2013; Koijen y otros 2018). Es una señal **mensual** con 2-5 mercados
  en FTMO (WTI, Brent, gas): < 40 ops/año (falla P0), se mantiene semanas (no cabe en Standard por los
  fines de semana), y paga el margen del swap. Lo más cercano que ya medimos, el roll GSCI en energía
  con futuros CME y sin margen de CFD, salió negativo neto (v21, t −1,16; fuera t −2,14).
- **La réplica es incorrecta** (salto de precio el día de roll sin su ajuste, o ajuste a otra hora
  que el salto): eso es "exploit errors in our Services", práctica prohibida aunque sea sin querer.
  Puede costar la cuenta y el retiro. No se estudia.

En índices, el roll trimestral no mueve el ".cash" (se ajusta por valor razonable) y en el futuro solo
presiona el diferencial de calendario, que no se puede operar en un CFD.

**P0: no pasa.**

## (c) El swap como ventaja (carry o swaps asimétricos)

- FTMO cobra el tipo de interés más un margen: en índices ≈ tipo + 6,5 % anual para el largo, y el
  corto recibe el tipo menos el margen (negativo salvo con tipos > 6,5 %); cripto ≈ −30 %/año medido
  en el tester con datos de FTMO (v19); metales tipo USD + margen. En esos mercados **los dos lados
  pagan**.
- En FX solo sale positivo un lado cuando el diferencial de tipos supera el margen (≈ 2 %): eso es el
  carry de divisas. Ya probado (`informes/info_nueva/`): ajuste 2006-16 t −2,2, fuera 2017-26 t +0,1,
  y eso con un swap supuesto de −1,5 %/año, más barato que el de FTMO. Tiene riesgo de desplome, se
  mantiene semanas (no cabe en Standard) y el swap positivo (≈ 1-3 %/año del nominal) es diminuto
  frente a la volatilidad del par (8-15 %/año).
- "Swaps asimétricos": para cobrar sin riesgo hacen falta dos patas con swap positivo en los dos
  lados. Dentro de una cuenta el margen lo impide (cada pata paga su margen); entre cuentas o firmas
  es coordinación de posiciones opuestas, prohibida, y además no replicable en mercado real.

**P0: no pasa.**

## Puertas del PR #68

| Vía | Origen / previa | Predicciones del mecanismo | Rivales que lo explican |
|---|---|---|---|
| (a) diario | propia, 2 % | ninguna con dirección: no hay quien esté obligado | rebote bid-ask al reabrir; deriva del oro en Asia |
| (b) roll | publicada (prima de estructura), 5 % | sí (dosis por pendiente de la curva), pero < 40 ops/año | carry ya pagado en el swap; error de réplica (prohibido) |
| (c) swap | publicada (carry), 5 % | ya falló fuera de muestra | margen del bróker; riesgo de desplome |

## Qué queda

Nada que abrir. El "punto débil" (poca ventaja en los mercados de las prop) no se arregla en el
rollover, porque el rollover es justo el sitio donde las prop y sus proveedores cobran. Si algún día se
quiere cerrar (c) con la tabla real de swaps, basta volcar `SYMBOL_SWAP_LONG/SHORT` de todos los
símbolos desde cualquier terminal FTMO; no cambiaría el veredicto salvo que apareciera un swap
positivo > 5 %/año en un instrumento de baja volatilidad, algo que el margen hace improbable.
