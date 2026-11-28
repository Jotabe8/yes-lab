# v21 · Búsqueda propia en futuros CME (28-11-2026) — DESCARTADA 0/2 (+ H3 informativa cerrada)

Preregistro: `PREREGISTRO.md` (commit 649dd59, subido antes de correr nada). Script `prueba.py`, salida `salida.txt`.
Datos Yahoo continuos (`datos_diversificadora/`), sesión apertura → liquidación (lo único operable en Lucid y FTMO
Futuros, que obligan a cerrar cada día), stop 1 ATR20, coste CME estándar (5 $ + 1-2 ticks). Ajuste 2001-2022,
fuera 2023-2026. Libro de pruebas: `metodo/libro/v21-futuros.csv` (3 reglas).

| Hipótesis | Mercados | Bruto ajuste | Neto ajuste (t semana) | Fuera 2023-26 | Veredicto |
|---|---|---|---|---|---|
| H1 roll de índices (corto días hábiles 5-9) | CL BZ HO RB NG | −0,016 R | −0,015 (t −1,16) | −0,067 (t −2,14) | **Descartada**: el signo es el contrario; 1/5 mercados con neto > 0; las 8 réplicas también < 0 |
| H2 clima en granos (corto jul-ago) | ZC ZS ZM ZL | +0,066 R (0,9× coste) | −0,007 (t −0,22) | −0,028 (t −0,56) | **Descartada**: el bruto es el sesgo del stop (el motor en velas barajadas da +0,060); ZC y ZS netos < 0, KE −0,117 |
| H3 RB lunes en sesión (informativa) | RB HO CL BZ | +0,051 R | +0,050 (t 2,74) | +0,017 (t 0,35) | **Cerrada**: RB y HO t 4,2 y 4,0 en 2001-22, pero fuera ≈ 0 (RB +0,011, HO +0,004) |

Lectura:
- H1: la presión del roll de los índices (Mou 2010) no se ve en el precio del cercano en sesión; en 2023-26 incluso
  sube en esos días. Si existe, vive en el diferencial entre contratos (no operable aquí) y ya estaba arbitrada.
- H2: las sesiones de julio-agosto rinden algo más en corto que el resto del año en ajuste (+0,076 vs −0,008), pero no
  cubren el coste ni en el mercado más barato (ZS), y fuera de muestra desaparece.
- H3: confirma lo que avisaba v17 (encogimiento al ~26 %): el "lunes de la gasolina" muere fuera. Queda cerrado
  también para Darwinex.
- T0 (sin probar, motivo en el preregistro): prima del anuncio en ZN (32 ops/año), momentum de la última media hora
  (bruto < 3× coste), WASDE (sin dirección), estacional de gas, diferenciales de calendario (sin datos por contrato).

Conclusión: con datos diarios gratuitos no queda en futuros CME una ventaja de sesión con mecanismo que pague el
coste. Lo único no mirado son reglas intradía con datos de futuros por minuto (Databento, rechazado el 15-11).
El ORB MNQ sigue siendo lo único para Lucid/FTMO Futuros.
