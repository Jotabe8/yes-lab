# Preregistro: réplica del carry de curva en gasóleo y gasolina, y momentum de la base (14-12-2026)

Escrito y subido ANTES de descargar los datos nuevos y de ejecutar. Contexto: el 7-12 el carry de curva en el WTI
(PR #87, `darwinex/carry_curva/`) pasó su preregistro (Sharpe 0,49, t 3,04) pero quedó débil desde 2005 (t 0,96)
y con un peor mes de −62 %. El gas no lo replicó. Esta semana se mira si el mismo mecanismo aparece en otras dos
curvas de energía que no se han visto nunca. `datos_roll/` (WTI y gas, EIA hasta 2024-04) se copia sin cambios de
la rama `estrategias-2026-12-07`, porque ese PR no está en `main`.

## Datos nuevos (workflow `.github/workflows/datos-energia.yml`)
Futuros de la EIA (NY Harbor), vencimientos 1-3, diarios, hasta donde la EIA los publicó:
- **Gasóleo**: No. 2 Heating Oil (`EER_EPD2F_PE{1,2,3}_Y35NY_DPG`). Si la serie termina antes de 2024 (el contrato
  pasó a ULSD en 2013), se continúa con NY Harbor ULSD (`EER_EPD2DXL0_PE{1,2,3}_Y35NY_DPG`) desde el primer día
  sin dato de heating oil, y el día del empalme no cuenta (retorno 0).
- **Gasolina RBOB** (`EER_EPMRR_PE{1,2,3}_Y35NY_DPG`), desde 2005-10.
No se mirará ningún resultado antes de que este archivo esté en un commit.

## Fecha de cambio de contrato (regla de la bolsa)
Gasóleo/ULSD y RBOB de NYMEX vencen el **último día hábil del mes anterior al de entrega**. Por tanto el
vencimiento 1 cambia de contrato el **primer día hábil de cada mes** (días hábiles de la propia serie). El script
imprime la coherencia de esa regla (el día de cambio, |C1_t − C2_{t−1}| < |C1_t − C1_{t−1}|) como comprobación;
si es < 60 %, se para y se revisa antes de dar ningún resultado.

## Prueba 1 (principal): carry de curva, la misma regla del WTI sin tocar
- Se mantiene el vencimiento 2. Retorno diario C2_t / C2_{t−1} − 1, salvo el día de cambio: C1_t / C2_{t−1} − 1.
- Señal al cierre del último día hábil del mes: s = ln(C1 / C3). Mes siguiente largo si s > 0, corto si s < 0.
- Coste 6 pb del nominal por mes en posición; ×2 = 12 pb. Retorno de exceso.
- **Gasóleo (principal)**, 1986-07 (o el primer mes con 3 vencimientos) → 2024-03.
  **Pasa si**: t neto ≥ 2,4; 2005-2024 neto > 0; segunda mitad > 0; costes ×2 > 0; y bate en Sharpe neto a los dos
  placebos (siempre largo del vencimiento 2; la misma regla con la señal de hace 6 meses).
- **RBOB (secundaria, réplica)**, 2006-01 → 2024-03: pasa si neto > 0 con t ≥ 1,5 y bate a los dos placebos
  (muestra corta: ~18 años; un t ≥ 2,4 exigiría Sharpe ≥ 0,57).
- **Cesta (informativa)**: media igual WTI + gasóleo (+ RBOB desde 2006).
- Estacionalidad: el gasóleo tiene curva estacional (invierno caro), así que la pendiente 1/3 mezcla carry y
  estación. No se corrige (sería un filtro nuevo); se informa por meses del año para verlo.

## Prueba 2: momentum de la base (Boons y Porras Prado 2019; asimetría de Jung y Uhl, SSRN 2026)
- Retorno del "primer vencimiento con roll" r1: C1_t / C1_{t−1} − 1, salvo el día de cambio, C1_t / C2_{t−1} − 1.
  Retorno del "segundo vencimiento con roll" r2: el de la prueba 1.
- Señal al cierre de cada mes: BM = Σ12 meses ln(1 + r1) − Σ12 meses ln(1 + r2).
- Regla publicada (dos lados): mes siguiente largo del vencimiento 2 si BM > 0, corto si BM < 0. Variante
  asimétrica (la que Jung y Uhl destacan): largo si BM > 0, fuera si no. Coste 6 pb por mes en posición.
- Mercados: WTI y gasóleo, cartera de media igual (el paper es transversal en 43 mercados; esto es la versión
  serie temporal en dos, una desviación que se declara).
- **Pasa si**: la cartera de dos lados tiene t neto ≥ 2,4, 2010-2024 neto > 0 (Alpha Architect dice que el efecto
  se debilita desde 2010) y bate en Sharpe a siempre largo y a la señal de hace 6 meses. La asimétrica es
  informativa (su corte en cero se eligió tras ver los datos).
- Sin tramo realmente nuevo: el paper llega a 2024 y la EIA termina en 2024-04. Si pasa, clase F como mucho
  hasta probarla con datos posteriores.

## Dónde se operaría
Darwinex Zero (HO/ULSD y RB en CME, o micro si los hay) o un CFD de gasóleo si el bróker lo ofrece. 12 operaciones
al año por mercado: pata de Darwinex Zero, no de FTMO.

## T0
Gasóleo ~453 meses; si su Sharpe real fuese 0,4, t ≈ 2,5. RBOB ~219 meses. Prueba 2: si el efecto de 2010-24 es
cero (lo que dice el paper), lo esperable es que no pase: clase C si el signo es correcto.
Número de pruebas de esta rama: 2 (más la del 7-12 en la misma familia, n_pruebas = 3 en la familia carry).
