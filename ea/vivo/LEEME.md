# Lo que opera en real (inventario)

Copia exacta de lo que corre en las cuentas a 03-12-2026, para que el repo sea la referencia y el informe diario
pueda comprobar que cada terminal lleva lo que debe. Los EAs se cambian siempre en una versión nueva (CLAUDE.md §3).

| Archivo | Qué es |
|---|---|
| `cuentas.csv` | Una fila por cuenta, EA y símbolo: login, fecha de arranque, .set, fase que debe decir el log, CSV real y carpeta(s) del terminal en `estado_mt5\logs` |
| `huellas.csv` | SHA-256 de cada `.mq5` y `.set` (lo genera `python -m metodo.inventario --escribir`) |
| `mq5/` | ORB US100 v019 (1-Step real), v024 (2-Step A/B/C) y ORB en juego v005 (A/B/C) |
| `sets/` | .set de la 1-Step real y de las tres fases de la 2-Step Standard 10K (v024 usa los .set de v023: mismas entradas) |
| `pc/estado_mt5.ps1` | Informe del PC (8:15 y 22:50) con la comprobación del inventario y el resumen de V2 |
| `pc/alarma.ps1` | Alarma de silencio que llama `estado_mt5.ps1`: MT5 duplicado o cerrado y aviso a Healthchecks |
| `pc/instalar_ABC.ps1` | Script con el que se instalaron v023 y v005 en A, B y C (referencia) |

## Qué comprueba

1. **Inventario** (`estado_mt5.ps1`, en cada terminal abierto con cuenta): que el `.mq5` del terminal tiene la misma
   huella que el de aquí y que la fase del log del ORB US100 es la de `fase_log`. Lo que no cuadra sale en
   "AVISOS INVENTARIO".
2. **Reglas** (`python -m metodo.revisar_reglas <carpeta estado_mt5>`, cada mañana con lo que copia el PC): por
   cuenta, EA y día, una sola posición por símbolo, riesgo dentro del .set, entrada (ORB en juego) o salida (ORB US100)
   en su ventana, y que el EA escribió su línea del día una vez (falta = EA quitado o parado; dos a la vez = dos
   gráficos o dos MT5). Con los datos del 03-12 marca el UK100 duplicado de la cuenta A.
   Se eligió en lugar de una réplica en el Strategy Tester (05-12-2026): no necesita laboratorio ni tarea nueva, pero
   no ve una entrada en el lado o al precio equivocado.

## Cuándo hay que tocar `cuentas.csv`

- Al arrancar B (14-12) y C (≤ 21-12): poner su login en lugar de `pendiente`.
- Al pasar de fase: cambiar el .set y `fase_log` (`2-Step Fase 2`) de esa cuenta.
- Al cambiar de versión de un EA: añadir el `.mq5` nuevo, cambiar `ea` y `csv_real` si cambia, y
  `python -m metodo.inventario --escribir`. Las pruebas de GitHub fallan si las huellas no cuadran.

Después, copiar `cuentas.csv`, `huellas.csv`, `mq5/` y `sets/` a `Prop Firm Challenges\estado_mt5\inventario\`.

## Límites

- Solo revisa los días con copia del log de EAs (la tarea de las 22:50). Un festivo de un mercado puede dar
  "SIN DECISIÓN" si el EA no escribe nada ese día: mirarlo antes de alarmarse.
