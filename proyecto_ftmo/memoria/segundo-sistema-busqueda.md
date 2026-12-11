---
name: segundo-sistema-busqueda
description: 25/10/2026: búsqueda de segundo sistema TERMINADA sin candidato válido (oro, WTI, plata, BTC, US500/US30/Nikkei con spread FTMO); GER40 sin edge estable 2018-26
metadata:
  type: project
  modified: 2026-10-25T17:30:50.867Z
---
- Prioridad de Jorge desde 25/10/2026: segundo sistema o ORB en otro mercado para diversificar (las cuentas con la misma señal correlan 1,00, ver [[orb-multicuenta-multifirma]]). Otras firmas, aparcadas.
- Descartado con datos: ORB en otros 14 índices (solo US100 fuerte y GER40 débil; Nikkei con edge bruto que el spread se come); ORB en apertura de Londres en oro y forex; reversión a la media, fade del gap, RSI(2), momentum de cierre, trend following D1 y forex; búsqueda masiva de 25.422 reglas.
- **ORB en apertura NY (09:30) en oro/forex — DESCARTADO 25/10** (`nuevo_sistema/orb_ny.py`, Dukascopy 2018-26, parámetros US100): R/op neto XAUUSD −0,108, EURUSD −0,072, GBPUSD −0,118, USDJPY −0,009; rejilla con R>0: 0/72, 31/72, 0/72, 51/72. En RESULTADOS_NUEVO_SISTEMA.md.
- Descargas Dukascopy (DAX 2018-22, WTI, plata, BTC: `descarga_duka_args.py`) y `spread_ftmo.py` lanzadas desde el hilo "Encontrar un segundo sistema"; no descargar en paralelo (Dukascopy corta).
- **Spread real FTMO medido 25/10** (MT5 solo lectura, ene-oct 2026, minuto de entrada del ORB): US500 0,56 pts (1,10× Dukascopy), US30 2,38 (1,17×), JP225 20,9 pts (3,2×). ORB recalculado neto: US500 −0,053 R/op (24/72), US30 −0,067 (2/72), **Nikkei −0,256 (0/72): muerto**. Scripts en carpeta `segundo_sistema` del PC.
- **Oro ORB apertura COMEX 08:20 NY — descartado 25/10:** +0,113 bruto, −0,037 neto (IS −0,026, OOS −0,061, 4/72).
- **CERRADO 25/10 (veredicto): ningún candidato vale; seguir solo con ORB US100 v018.** Oro COMEX 08:20 con M1 FTMO 2018-26: neto −0,002 (PF 1,00, 15/72, validación −0,029). WTI −0,154 (0/72), plata −0,393, BTC momentum negativo 16/16 (FTMO solo desde 10/2024). Spread FTMO oro 0,44 (0,66× Duka).
- **GER40 2018-21 (Dukascopy):** bruto +0,044, neto −0,044, 4 años negativos; 2018-26 −0,004 (PF 0,99) → sin edge estable, lo bueno está en 2025-26. Ver [[orb-ger40]].
- Año 2-Step Swing 100K (540 €): un sistema SIN edge ya da ~+8.000-10.000 €/año en cuenta aparte (convexidad de la cuota) → comparar siempre con control. Oro +244 € sobre control; GER40 2018-26 −415 €. Compartir cuenta a 1:15 obliga a US100 7,5× (−3.300 €/año).
- Archivos: PC `segundo_sistema\RESULTADOS_SEGUNDO_SISTEMA.md` + scripts; M1 FTMO exportados en `data\*_M1_FTMO.csv`; resumen en /mnt/project-files/analisis/2026-10-25-segundo-sistema.md. Pendiente opcional: anotar en 00_RESUMEN_PROYECTO.md (GER40 sin edge estable, Nikkei cerrado).
