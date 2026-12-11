# Lista de compra del Black Friday 2026 (revisada el 25/11/2026)

**Cambio del 25/11 (decisión de Jorge; manda sobre lo anterior):** las 3 cuentas son FTMO 2-Step 10K **Standard (no Swing)** a **62 €** por la
oferta (3 × 62 = **186 €**). Llevan **ORB US100 v023** y **V2 v005** con los .set `..._2Step_Standard_10K_<fase>` (los de **fondeada llevan `InpStandardNews=true`**;
fase1 y fase2, `false`). En la fondeada Standard, FTMO prohíbe ejecutar órdenes ±2 min alrededor de Fed, actas del FOMC, NFP, IPC y avance del PIB en US100 y oro;
los EAs lo respetan. Al pasar a fondeada hay que cargar el .set de fondeada en los 5 gráficos **antes de operar**.
Validación: `black_friday_ea/v023_v005/RESULTADOS.md` y `filtro_noticias_standard/INFORME.md`.
Standard tampoco deja posiciones de viernes a lunes en la fondeada: los dos EAs cierran cada día. Margen: comprobar en Especificación (los cálculos del 1:15 eran de Swing).
**Instalación en A/B/C: hecha el 29/11** (`instalar_ABC.ps1`: 0 errores en las 6 compilaciones; v022/v004 siguen ahí).

**Cambio del 19/11:** las 3 cuentas usan **ORB US100 v022** y **V2 v004** en lugar de v021 y v003 (solo robustez, la regla no cambia; validado en el tester, `black_friday_ea/v022_v004/RESULTADOS_TESTER.md`). Compiladas en A, B y C; los .set de siempre valen sin cambios.

**Cambio del 17/11 (decisión de Jorge):** las **3 cuentas se arrancan a la vez** y las 3 llevan lo mismo: ORB US100 v021
(2 %/2 %/1,5 %) + V2 v003 al 0,5 %. **Ya no hay cuenta de reserva**: cada cuenta perdida se recompra con cupón dentro de
los 200 €/mes. Tercera instalación preparada: `MT5_FTMO_10K_C` (copia exacta de B, con su acceso en el escritorio).
Simulación 3 cuentas, 12 meses, caso pesimista: mediana **+4.660 €** (2 cuentas: +3.150 €), peor 10 % −1.490 €,
19 % de años negativos, unas 21 cuotas perdidas al año.

**Cambio del 16/11:** cada cuenta lleva **dos sistemas**: ORB US100 **v021** (v020 + tope de lotes por margen: FTMO Swing
da 1:15 en índices y la v020 perdería ~11 % de las operaciones por "No money") y el **ORB "en juego" V2 v003** en GER40,
UK100, JP225 y oro (sin NFP) al 0,5 %, sin mes en demo. Todo copiado en `MT5_FTMO_10K_A/B`. Detalle en
`INTEGRACION_V2_16-11.md`. La compra no cambia.


**Cambio del 14/11:** las cuentas nuevas llevan la **v020** (v019 del tope de 21 días + nº de cuenta en el CSV), no la v018 de `black-friday-ea`. La v019 está validada y ya corre en la cuenta real; la v020 está sin compilar.

## Qué comprar

| # | Firma | Producto | Para | Precio lista | Con la oferta | Cuándo |
|---|---|---|---|---|---|---|
| 1 | FTMO | 2-Step **Standard** 10K, MT5, en EUR | ORB US100 v023 + V2 v005 | 89 € | **62 €** | Venta de Black Friday de FTMO |
| 2 | FTMO | 2-Step **Standard** 10K, MT5, en EUR | ORB US100 v023 + V2 v005 | 89 € | **62 €** | Igual |
| 3 | FTMO | 2-Step **Standard** 10K, MT5, en EUR | ORB US100 v023 + V2 v005 | 89 € | **62 €** | Igual |
| | | | | **267 €** | **186 €** | |

- Las **3 cuentas se arrancan a la vez** (17/11), una en cada MT5: `MT5_FTMO_10K_A`, `_B` y `_C`. Las tres operan la misma señal: un mal día les pega a las tres a la vez.
- Sin reserva: con 3 cuentas se pierden unas 21 cuotas al año (≈ 1,8 al mes, ≈ 125 €/mes a 71 €). Las recompras van dentro de los 200 €/mes; si un mes se pasa, esperan al siguiente.
- (25/11) Se elige **Standard** a 62 €: los EAs v023/v005 cumplen la norma de noticias de la fondeada y no dejan posiciones el fin de semana. Antes decía «elegir siempre Swing».
- La 1-Step actual sigue sola. Si se pierde, no se recompra.
- Total fondeado si pasan las tres: 30K + la 1-Step 10K, muy por debajo del tope de 400K.

## Cuándo

- Black Friday 2026: **viernes 27 de noviembre**; Cyber Monday: lunes 30.
- FTMO aún **no ha anunciado** oferta para 2026 (QuantVPS, 7/11). En 2025 fue un 20 % en todos los retos del 26/11 10:00 al 29/11 12:00 (CET), sin combinar con otros códigos.
- Mirar ftmo.com y el correo **desde el lunes 23/11**. Comprar el primer día de la venta.
- Si FTMO no hace descuento (o es < 15 %) hasta el 30/11: comprar solo **1** a 89 € para no parar el plan y esperar a la oferta de Año Nuevo para las otras dos.

## Otras firmas (no se compra ahora; referencia para enero)

Códigos vistos el 12-13/11 en agregadores (no son ofertas de Black Friday y pueden cambiar):

| Firma | Código actual | Nota |
|---|---|---|
| FundingPips | 20 % (HELLO en 1.ª compra; también en agregadores) | 3.ª firma prevista en enero; 10K Standard 72 $ → ≈ 58 $. Prohíbe VPS. Mirar antes la cuenta de prueba gratis. |
| FXIFY | FUNDED25 (25 %, hasta 24/11); ONESTEP35 (35 %, solo 1-Phase) | En octubre llegó al 40 %. EA con aprobación escrita. |
| E8 Markets | hasta 50 % (15 % en el producto clásico) | Una estrategia por usuario. |
| The5ers | 5-10 % | Descuentos pequeños. |
| Goat Funded | — | No recomendada (pagos denegados, Trustpilot suspendido). |

Solo si alguna de estas hace un 30 % o más en Black Friday **y** ya has visto su cuenta de prueba, se puede adelantar a noviembre una 10K de FundingPips (≈ 45-50 €) en lugar de esperar a enero. Si no, enero como estaba previsto.

## Pasos previos (antes del 23/11)

0. **(16/11) Hecho:** v021 y V2 v003 compiladas y copiadas a A y B con sus .set (`ORB_v021_FTMO_2Step_10K_<fase>` y
   `V2_<mercado>_FTMO_2Step_10K_<fase>`). Tester con 1:15 hecho (v021 = v020 cuando hay margen; el recorte solo se verá en la cuenta real). Hecho el 17/11: tercera instalación `MT5_FTMO_10K_C`. Falta: en cada cuenta nueva abrir
   5 gráficos (US100, GER40, UK100, JP225, XAUUSD) y mirar el margen en Especificación.

1. **Compilar la v020** (`validacion-v019/ORB_US100_AGR_v020.mq5`, PR 38): v019 del tope + CSV `ORB_AGR_v018_live_<nº de cuenta>.csv`. Probarla en el laboratorio (`C:\MT5_Lab`), copiarla a `MQL5\Experts` de cada MT5 nuevo y compilarla allí. La v018 de `black-friday-ea` queda sustituida.
2. **Dos instalaciones nuevas de MT5** en el PC, una por cuenta (instalar en carpetas distintas, p. ej. `MT5_FTMO_10K_A` y `MT5_FTMO_10K_B`). Nunca el Strategy Tester en el terminal de una cuenta real.
3. ✅ **.set 2-Step 10K** (hechos el 14/11): `black-friday-ea/ORB_v018_FTMO_2Step_10K_fase1/fase2/fondeada.set` (2 %, 2 %, 1,5 %, filtro p90). Sirven para la v020: el tope (21 días, 25 %) no está en el .set y toma el valor por defecto; comprobarlo en F7 → Entradas.
4. Actualizar la tarea de Windows (`estado_mt5.ps1`, línea 41, que solo lee nombres fijos) y el informe diario para que lean los CSV con nº de cuenta de cada MT5.
5. Apuntarte al boletín de FTMO con el correo de compra (los flash llegan por ahí) y tener el método de pago listo.
6. En el pago: 2-Step → **Standard** → 10.000 → MT5 → EUR; comprobar que el precio final lleva el descuento.

## Dinero

- Bolsillo en noviembre: 186 € (excepción puntual ya acordada sobre los 200 €/mes).
- Diciembre en adelante: recompras con cupón de cada cuenta perdida (≈ 1,8 al mes de media), dentro de los 200 €/mes.
- 3 cuentas US100 + V2 dentro (17/11, 12 meses): pesimista mediana +4.660 € (solo US100: +3.710 €); base +6.660 € (solo US100: +5.460 €). Detalle en `PROYECCION_12_MESES.md`.
- Con 2 cuentas US100 10K al 2 %/1,5 %: media ≈ +5.500 €/año, mediana ≈ +4.800 €, 11 % de años negativos (simulación del 30/10, `dos-orb/dos_cuentas_10k.csv`). Con el 20 % de descuento algo mejor.

Fuentes: propfirmmap.com/firms/ftmo (precios FTMO verificados 29/10), quantvps.com (estado FTMO 7/11), compareyourpropfirm.com/black-friday (13/11), propfirmdeals.org (12/11), propfirmtrader.com/black-friday.
