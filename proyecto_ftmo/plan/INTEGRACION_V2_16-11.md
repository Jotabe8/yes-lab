# ORB "en juego" V2 en el plan de cuentas y en Darwinex (16-11-2026, noche)

**Cambio del 25/11 (decisión de Jorge; manda sobre lo anterior):** las 3 cuentas son FTMO 2-Step 10K **Standard (no Swing)** a **62 €** por la
oferta (3 × 62 = **186 €**). Llevan **ORB US100 v023** y **V2 v005** con los .set `..._2Step_Standard_10K_<fase>` (los de **fondeada llevan `InpStandardNews=true`**;
fase1 y fase2, `false`). En la fondeada Standard, FTMO prohíbe ejecutar órdenes ±2 min alrededor de Fed, actas del FOMC, NFP, IPC y avance del PIB en US100 y oro;
los EAs lo respetan. Al pasar a fondeada hay que cargar el .set de fondeada en los 5 gráficos **antes de operar**.
Validación: `black_friday_ea/v023_v005/RESULTADOS.md` y `filtro_noticias_standard/INFORME.md`.
Standard tampoco deja posiciones de viernes a lunes en la fondeada: los dos EAs cierran cada día. Margen: comprobar en Especificación (los cálculos del 1:15 eran de Swing).
**Instalación en A/B/C: hecha el 29/11** (`instalar_ABC.ps1`: 0 errores en las 6 compilaciones; v022/v004 siguen ahí).

Decisión: **sin mes en demo**. La V2 (GER40, UK100, JP225 y oro sin NFP; crudo fuera) aprobó los 6 criterios del
preregistro (`segundo_sistema_v13/PREREGISTRO_V2_ORO_SIN_NFP.md`). Entra en las cuentas FTMO del Black Friday desde el
primer día. **En Darwinex no entra** (ver §3).

## 1. Cambio obligatorio detectado hoy: margen de la cuenta Swing

FTMO Swing da **1:15 en índices y oro** (tabla de símbolos de FTMO leída por proea.app el 22-10-2026; la FAQ de FTMO
dice "hasta 1:30", que es el forex). Con el US100 al 2 %, el nocional pasa de 15 veces la cuenta en **104 de 959
operaciones** (11 %). La v020 no mira el margen: MT5 rechazaría esas órdenes ("No money"). Esas 104 llevan **+42 R de
167 (25 %)**, son las de días tranquilos y stop corto.

- **v021 = v020 + tope de lotes por margen libre** (`InpMarginUsePct = 95`). Si no hay margen, recorta los lotes en vez
  de perder la operación. Coste: **≈ 4 % de la R del US100 en reto (2 %)** y ≈ 0,2 % en la fondeada (1,5 %).
  Con margen sobrado las operaciones son idénticas a la v020 (solo cambia ese bloque; diff revisado).
- La V2 abre antes que el US100 (oro 15:40, Europa por la mañana) y puede ocupar margen a las 16:30. Con el recorte,
  el US100 conserva ≈ 96 % de su R en reto tanto con V2 como sin ella: **la V2 apenas le quita margen**
  (le recorta los lotes ~20 % de los días, casi siempre poco).
- **V2 v1.03** = v1.02 + el mismo tope por margen + CSV en real con nº de cuenta
  (`ORB_EnJuego_v003_<símbolo>_<cuenta>_ops.csv`), para que las cuentas A, B y C no escriban en el mismo archivo.
- **Tester (16/11, 21:10):** v020 y v021 con 1:15, depósito 100.000, US100_FTMO 2021-09 → 2026-11: **1.036 operaciones
  idénticas** en ambas (mismos lotes, +178,9 R, mismo balance final). La v021 no cambia nada cuando hay margen. Pero
  la v020 tampoco dio ningún "No money": el símbolo personalizado US100_FTMO no aplica el apalancamiento de la cuenta, así
  que el recorte no se ha podido ver en el tester. CSV: `black_friday_ea/tester_v020_1a15_historial.csv` y `_v021_`.
- **Comprobación que queda (en la cuenta real):** al abrir cada cuenta, Especificación del US100.cash (margen 6,67 % =
  1:15). En los primeros días, buscar en el diario de Expertos líneas "v0.21 margen: lotes X -> Y" en días de stop corto
  y comprobar que no hay "No money". Opción sin riesgo antes: una cuenta Free Trial de FTMO tipo Swing en un MT5 aparte.

## 2. Configuración de cada cuenta FTMO 2-Step Standard 10K (A, B y C)

**17/11:** las 3 cuentas del Black Friday arrancan a la vez con esta misma configuración; ya no hay reserva.
Ya copiado en `MT5_FTMO_10K_A`, `_B` y `_C` (`MQL5\Experts\ORB` y `MQL5\Presets`) y en `black_friday_ea\`.

**19/11:** los gráficos pasan a **ORB_US100_AGR_v022** y **ORB_EnJuego_v004** (solo robustez, la regla no cambia: filtro de volatilidad que falla cerrado, avisos de fallo de datos y de orden rechazada; en la V2 precarga M1, reintentos y hasta 3 intentos de orden). Validado en el tester del lab: `black_friday_ea/v022_v004/RESULTADOS_TESTER.md` (v022 = v021 con 253 velas D1 o más; v004 = v003 fila a fila en GER40 y oro). Compiladas en A, B y C (0 errores), junto a v021/v003, que siguen ahí. Los .set de v021 y V2 valen sin cambios (mismos inputs). El CSV en real de la V2 pasa a llamarse `ORB_EnJuego_v004_<símbolo>_<cuenta>_ops.csv`.

| Gráfico | EA | .set | Riesgo | Magic |
|---|---|---|---|---|
| US100.cash | ORB_US100_AGR_v023 | `ORB_v023_FTMO_2Step_Standard_10K_fase1/fase2/fondeada` | 2 % / 2 % / 1,5 % | 261018 |
| GER40.cash | ORB_EnJuego_v005 | `V2v005_GER40_FTMO_2Step_Standard_10K_<fase>` (zona 0, 9:00, salida 17:25) | 0,5 % | 261311 |
| UK100.cash | ORB_EnJuego_v005 | `V2v005_UK100_...` (zona 1, 8:00, salida 16:25) | 0,5 % | 261312 |
| JP225.cash | ORB_EnJuego_v005 | `V2v005_JP225_...` (zona 2, 9:00, salida 15:25) | 0,5 % | 261313 |
| XAUUSD | ORB_EnJuego_v005 | `V2v005_XAUUSD_...` (zona 3, 8:20, salida 13:25, sin NFP; en fondeada, tampoco IPC ni avance del PIB) | 0,5 % | 261314 |

- Horas en hora local de cada mercado; el EA las pasa a hora del servidor (Nueva York + 7).
- **Freno diario conjunto 3 %:** la V2 deja de entrar y cierra lo suyo si la cuenta (todas las posiciones) cae un
  3 % del balance inicial en el día. El US100 sigue con su corte del 4,5 % y el de FTMO es el 5 %. Peor día combinado
  simulado: −4,2 %.
- Objetivo: la V2 se para al llegar al objetivo de la fase (10 % fase 1, 5 % fase 2; en la fondeada no hay).
- Al pasar de fase o a fondeada (cuenta nueva = login nuevo) se cargan los .set de la fase siguiente en los 5 gráficos.
- La V2 también suma **días de trading** (FTMO pide 4 por fase).

**Qué se espera con 3 cuentas (17/11):** pesimista mediana +4.660 €, peor 10 % −1.490 €, 19 % de años negativos; base +6.660 €. Detalle en `PROYECCION_12_MESES.md`. La tabla de abajo es la del 16/11, con 2 cuentas.

**Qué se espera** (2 cuentas, 12 meses, caso pesimista del US100, simulación `sim_v2_combinado.py`):

| | Media | Mediana | Peor 10 % | Años negativos | Cuotas perdidas |
|---|---|---|---|---|---|
| Solo US100 | 3.100 € | 2.460 € | −1.130 € | 22 % | 13,1 |
| **US100 + V2 0,5 %** | **3.880 €** | **3.200 €** | −920 € | 18 % | 14,1 |
| Ídem, V2 a +0,10 R/op | 3.600 € | 2.960 € | −1.000 € | 20 % | 14,4 |
| Ídem, V2 sin ventaja | ≈ igual que solo US100 | | | | |

Se pierde ~1 cuota más al año (más operaciones = más ocasiones de tocar el límite), pero se gana más.

**Reglas de parada de la V2** (aparte de las del US100): R media de la V2 < 0 tras 100 operaciones → se quita de las
cuentas. Revisar por mercado: UK100 lleva −0,067 R/op en 2018-26; si tras 40 operaciones sigue < 0, se quita ese gráfico.

## 3. Darwinex Zero: la V2 NO entra (por ahora)

El plan decía: "si aparece un segundo sistema con ventaja y correlación ≈ 0, se añade al mismo DARWIN si sube el Sharpe".
Calculado con el mismo Monte Carlo SILVER/GOLD/permanente (`segundo_sistema_v13/dz_v2.py`, 2021-03 a 2026-10):

- Darwinex **no tiene Nikkei** (ni CFD ni futuro), que es el mejor mercado de la V2. Tiene GDAXI, UK100 y oro
  (oro: 0,46 puntos + 0,0025 % ≈ +0,04 R por operación más que en FTMO).
- Con GER40 + UK100 + oro el Sharpe mensual del DARWIN **baja de 1,33 a 1,12** y la media anual pasa de 3.780 € a
  3.560 € (con GOLD + permanente). Con costes ×2 baja más (−750 €/año).
- Solo con la mitad de peso y sin UK100 sale 1,33 → 1,34: ruido. No compensa montar 3 gráficos más.

En FTMO sí suma porque la cuenta premia llegar antes al objetivo y operar más días; Darwinex solo premia el Sharpe
mensual. **Darwinex sigue con el ORB US100 solo**, como en `PLAN_DARWINEX.md`.

Se reabre si: (a) Darwinex añade el Nikkei, o (b) la V2 en FTMO real da ≥ +0,15 R/op tras 100 operaciones.

## 4. Pasos antes del 23/11

1. ✅ Tester del laboratorio (16/11): v021 = v020 cuando hay margen; el recorte solo se verá en la cuenta (§1).
2. Al abrir cada cuenta: Especificación de US100.cash, GER40.cash, UK100.cash, JP225.cash y XAUUSD (margen y
   horario). Abrir 5 gráficos y cargar EA + .set. Algotrading activo.
3. `estado_mt5.ps1` y el informe diario: añadir los CSV `ORB_EnJuego_v003_*_<cuenta>_ops.csv` (desde el 19/11: `ORB_EnJuego_v004_*`; desde el 25/11: `ORB_EnJuego_v005_*`, ya leído por `estado_mt5.ps1`).
