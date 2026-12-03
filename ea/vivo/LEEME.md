# Lo que opera en real (inventario)

Copia exacta de lo que corre en las cuentas a 03-12-2026, para que el repo sea la referencia y el informe diario
pueda comprobar que cada terminal lleva lo que debe. Los EAs se cambian siempre en una versión nueva (CLAUDE.md §3).

| Archivo | Qué es |
|---|---|
| `cuentas.csv` | Una fila por cuenta, EA y símbolo: login, fecha de arranque, .set, fase que debe decir el log y CSV real |
| `huellas.csv` | SHA-256 de cada `.mq5` y `.set` (lo genera `python -m metodo.inventario --escribir`) |
| `mq5/` | ORB US100 v019 (1-Step real), v024 (2-Step A/B/C) y ORB en juego v005 (A/B/C) |
| `sets/` | .set de la 1-Step real y de las tres fases de la 2-Step Standard 10K (v024 usa los .set de v023: mismas entradas) |
| `pc/estado_mt5.ps1` | Informe del PC (8:15 y 22:50) con la comprobación del inventario |
| `pc/replica_lab.ps1` | Réplica nocturna en el MT5 de laboratorio para el cruce real contra réplica |
| `pc/instalar_ABC.ps1` | Script con el que se instalaron v023 y v005 en A, B y C (referencia) |

## Qué comprueba

1. **Inventario** (`estado_mt5.ps1`, en cada terminal abierto con cuenta): que los EAs cargados (según los logs del
   terminal) son exactamente los de `cuentas.csv` para ese login, ninguno de más ni en dos gráficos; que el `.mq5` del
   terminal tiene la misma huella que el de aquí; y que la fase del log del ORB US100 es la de `fase_log`.
   Lo que no cuadra sale en "AVISOS INVENTARIO".
2. **Réplica** (`replica_lab.ps1` cada noche + `python -m metodo.replica_diaria`): cada día, la cuenta real frente
   al mismo EA con el mismo .set en el Strategy Tester del laboratorio. Marca DUPLICADA, FALTA EN REAL, SOBRA EN REAL,
   LADO DISTINTO y R DISTINTA (> 0,15 R) y aplica la regla de fidelidad de `ruta/REGLA_PARADA_V2.md` (2 de 10
   desparejados o ΔR medio > 0,15 R → revisar).

## Cuándo hay que tocar `cuentas.csv`

- Al arrancar B (14-12) y C (≤ 21-12): poner su login en lugar de `pendiente`.
- Al pasar de fase: cambiar el .set y `fase_log` (`2-Step Fase 2`) de esa cuenta.
- Al cambiar de versión de un EA: añadir el `.mq5` nuevo, cambiar `ea` y `csv_real` si cambia, y
  `python -m metodo.inventario --escribir`. Las pruebas de GitHub fallan si las huellas no cuadran.

Después, copiar `cuentas.csv`, `huellas.csv`, `mq5/` y `sets/` a `Prop Firm Challenges\estado_mt5\inventario\`.

## Límites

- Los EAs cargados salen de los logs del terminal: un cambio de marco temporal sin línea "removed" puede verse como
  "cargado en 2 gráficos". Si pasa, mirar el terminal antes de alarmarse.
- La réplica usa los precios del servidor de prueba de FTMO, no los de la cuenta: por eso la tolerancia en R. El tope
  de 21 días y las fases del EA empiezan de cero en cada réplica (45 días): una operación forzada puede no coincidir.
