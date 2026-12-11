> **Sustituido el 16/11/2026.** Esta ruta (26/10) contaba con el ORB GER40, descartado. El plan vigente es `PLAN_6_MESES.md`
> (cuentas y meses) con `INTEGRACION_V2_16-11.md` (segundo sistema: ORB "en juego" V2). Las reglas de retiros (50/30/20),
> colchón, paso a 100K y VPS siguen valiendo.

# Ruta: cuentas y forma de trabajar con los dos ORB (26/10/2026)

**Decisiones tomadas:** aportación de 100-200 €/mes; cuentas 2-Step de 10K; riesgo 2 % en el reto y 1,5 % en la fondeada en los dos EAs (es lo que mejor salió en las simulaciones, también en número de años negativos); PC propio al principio; firmas FTMO → The5ers → E8 Markets (FXIFY de reserva).

## Noviembre 2026 (mes 1)
1. La 1-Step actual del US100 sigue como está. Si se pierde, **no se recompra**.
2. Comprar en FTMO dos retos 2-Step de 10K (89 € cada uno, 178 €): **uno para el US100 y otro para el GER40**.
   - US100: el ORB_US100_AGR_v017 con su .set 2-Step (2 %/1,5 %) en US100.cash M1.
   - GER40: ORB_GER40_v100 con `ORB_GER40_2Step_reto.set`, **ya preparado para 10K al 2 %/1,5 %** (sale InpRiskP1Pct=2.0 e InpAccountSize=10000). Comprobar en Entradas (F7) que sale InpModel=2.
3. Cada EA en su propia instalación de MT5 (una por cuenta). Nunca el tester en el terminal de una cuenta real.

## Diciembre y enero (meses 2-3)
4. Diciembre: con la aportación del mes, un segundo reto US100 de 10K en FTMO (89 €).
5. Enero: primer reto US100 de 10K en **The5ers** o **E8** (antes reviso contigo precio, símbolos, spread y reglas de EA de esa firma).
6. Una cuenta perdida se recompra solo si cabe en los 200 € del mes; si no, al mes siguiente.
7. **GER40**: no se abre una segunda cuenta hasta que la primera lleve ~20 operaciones en línea con lo esperado (+0,05 a +0,10 R de media; me mandas el CSV y lo compruebo).

## Cuando llegan retiros
8. Cada retiro: **50 % a cuentas nuevas, 30 % al colchón, 20 % para ti**.
9. Cuando el colchón llegue a ~2.000 €, ese 30 % también va a cuentas nuevas.
10. Reparto de cuentas nuevas: 3 de US100 por cada 1 de GER40, alternando firmas.
11. Cuando haya 540 € de retiros para cuentas nuevas y el colchón esté completo: **comprar 100K 2-Step para el US100 en vez de más 10K** (a igual capital rinde más y requiere menos colchón por euro).
12. VPS (15-25 €/mes) al pasar de ~6 cuentas, pagado con retiros.

## Revisión cada mes (conmigo)
- Me mandas el historial (CSV o informe) de cada cuenta; comparo con lo esperado.
- **Señales de parar y revisar**: US100 con R media < 0 tras 100 operaciones reales; GER40 con R media < −0,10 tras 60; una firma que cambie sus reglas sobre EAs, noticias o copia entre cuentas.
- Cada trimestre revisamos el reparto 50/30/20 y si toca pasar a cuentas de 100K.

## Qué esperar (con las simulaciones)
- Unos 30 retos comprados al año con 4 cuentas de 10K; la mitad de los meses sale en negativo por recompras.
- Año típico con 4 cuentas de 10K: unos **8.500 €** netos (prudente **5.500 €**); 1 año de cada 6 acaba negativo.
- Repartir entre firmas multiplica ganancias **y** pérdidas: todas operan la misma señal.
- Recordatorio: FTMO tope de 400K por trader en retos; Scaling Plan solo suma un 3-5 % el primer año.

## Proyección a 12 meses (nov-2026 → oct-2027)
Ver `dos-orb/PROYECCION_12_MESES.md`.
