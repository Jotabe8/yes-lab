# ORB_MNQ_Lucid v2.00 (03-12-2026): tope de pausa

**Por qué:** Lucid borra la cuenta si pasan 30 días naturales sin al menos 1 $ de resultado (Inactivity Policy,
26-08-2026). La v1.00 (port del v018) no tenía el tope del v019 de MT5. Sin tope, la réplica 2018-26 tiene
4 huecos de 30 días o más (máx. 49, en 2020): habría perdido la cuenta 4 veces.

**Qué cambia (solo esto):** si el filtro de volatilidad bloquea y hace `TopePausaDias` (21) días naturales o más de la
última entrada, opera igual al 25 % del riesgo (mínimo 1 contrato, si cabe en el riesgo normal). Mismo mecanismo
que el v019 de MT5 validado (PR #38). La última entrada se guarda en el fichero de estado; al arrancar se toma la mayor
entre el parámetro `UltimaEntrada` y el fichero, y si no hay ninguna cuenta desde el día de arranque.
Clase renombrada a `ORB_MNQ_Lucid_v2` para que conviva con la v1 en NinjaTrader.

Se usa 21 y no 25 porque es lo validado en MT5 y deja 9 días de margen hasta los 30 (con 25 el hueco máximo
sale de 26 días, solo 4 de margen). Es un parámetro: se puede cambiar.

**Comprobado:**
- `tope_pausa.py` sobre la réplica: con tope 21, 8 forzadas en 2018-26 y hueco máximo 21 días (0 de 30 o más).
  Las forzadas de 2022-26 caen en las mismas fechas que la réplica del v019 de MT5 (26-05-2022, 14-08-2024, 24-04-2025, 01-07-2026).
- Compila sin errores con mcs contra un esqueleto de la API de NinjaTrader con el que la v1 (ya compilada en NT) también compila.

**Sin comprobar:** la compilación real en NinjaTrader (F5) y un Strategy Analyzer de la v2. Los días sin forzada deben
salir idénticos a la v1.
