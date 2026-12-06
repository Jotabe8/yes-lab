# Grabadora de datos propios

Datos que nadie guarda con historial y que pueden dar ventajas nuevas. Se graban desde hoy; se podrán probar
cuando haya 6-12 meses (preregistro antes de mirar).

- `myfxbook.py` + `.github/workflows/grabadora-myfxbook.yml`: posicionamiento minorista de Myfxbook
  (% largos/cortos, volumen, posiciones y precio medio de entrada por símbolo), cada hora a las :07 UTC.
  Datos en la rama `datos-grabadora`, carpeta `myfxbook/`, un CSV por mes. API gratis: 100 peticiones/día; cada
  ejecución usa 3. Necesita los secretos `MYFXBOOK_EMAIL` y `MYFXBOOK_PASSWORD` (cuenta gratis de Jorge).
- No hace falta grabar Cboe (VIX9D, VIX, VVIX, SKEW: historial completo descargable) ni el calendario económico
  (historial en el MT5 de laboratorio).
- `ig.py`: sentimiento de clientes de IG (% largos/cortos) en US100, GER40, UK100, JP225, US30, US500, oro y
  3 pares, en la misma tarea horaria; carpeta `ig/` de la rama `datos-grabadora`. Solo corre si existen los
  secretos `IG_API_KEY`, `IG_USERNAME`, `IG_PASSWORD` e `IG_TIPO` (DEMO o LIVE). Si falla no tumba Myfxbook:
  revisar el log de la tarea si faltan archivos `ig_*.csv`.
