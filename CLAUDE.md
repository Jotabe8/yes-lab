# CLAUDE.md — yes-lab

Pautas de trabajo para Claude en este repo. Adaptadas de las reglas "Karpathy-inspired"
(github.com/forrestchang/andrej-karpathy-skills) al trabajo con EAs. Siempre en español.
El método completo está en `metodo/METODO.md`; esto solo dice cómo trabajar.
Lo que opera en real (EA, símbolo, .set y terminal de cada cuenta): `ea/vivo/cuentas.csv`.

## 1. Pensar antes de programar
- Di los supuestos en voz alta. Si hay dos lecturas posibles, nómbralas; no elijas en silencio.
- Si algo no está claro o no estás seguro, dilo. No aparentes seguridad.
- Antes de cambiar algo que no sea solo leer (EAs, .set, cuentas, tareas), explícalo en
  lenguaje llano y espera el visto bueno de Jorge.

## 2. Simplicidad
- El mínimo código que resuelve lo pedido. Nada de parámetros, filtros u opciones "por si acaso".
- En una estrategia, cada filtro añadido es una prueba más: nada de rescates (METODO §4).
- Si salen 200 líneas y valían 50, reescribe.

## 3. Cambios quirúrgicos (lo más importante en los EAs en real)
- Toca solo las líneas que pide el cambio. No "mejores" código, comentarios ni formato de al lado.
- Cada línea cambiada debe poder justificarse con lo pedido. Revisa el diff antes de terminar.
- Un EA en real cambia en una versión nueva (vNNN), nunca en el archivo en uso, y debe
  conservar la paridad con el backtest (P5: `metodo/comparar_ops.py`).
- Si ves código muerto o un fallo ajeno al encargo, avísalo; no lo arregles sin permiso.

## 4. Objetivo verificable
- Antes de empezar, escribe cómo se sabrá que está bien: preregistro (METODO §4.1),
  compilación con 0 errores, paridad con el tester, una prueba que reproduzca el fallo.
- En tareas de varios pasos, plan breve: `paso → cómo lo compruebo`.
- No des algo por hecho sin haberlo comprobado; si un paso no se pudo verificar, dilo.
