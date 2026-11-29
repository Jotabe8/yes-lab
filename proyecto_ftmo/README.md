# Proyecto FTMO (ORB US100 AGR)

Todo lo que el proyecto tenía fuera de yes-lab hasta el 29-11-2026: análisis, decisiones, conocimiento y memoria.
**Empieza por [`RESUMEN_FUERA_DEL_REPO.md`](RESUMEN_FUERA_DEL_REPO.md)**, que resume las decisiones y las incoherencias.

| Carpeta | Qué hay |
|---|---|
| `analisis/` | Un informe por pregunta desde el 25-10 (GER40, segundo sistema, stop/trailing, firmas, ofertas, filtro de volatilidad, Black Friday), con sus scripts |
| `decisiones/` | Decisiones cerradas con su porqué (tipo de cuenta y gestión de la fondeada) |
| `conocimiento/claude/` | Base de conocimiento del proyecto: `estado-proyecto.md` (estado vivo hasta el 25-10), historial, ficha del EA, firmas y reglas, T&C de FTMO, fiscalidad |
| `conocimiento/investigacion-2026-10-25/` | Resumen maestro del 25-10, informes `RESULTADOS_*` y scripts Python de esa investigación |
| `memoria/` | Copia de la memoria del proyecto de Claude a 29-11 (notas cortas con fecha) |

Los EAs están en [`../ea/`](../ea/LEEME.md).

## Qué no se ha subido y por qué

- `06-contexto-personal-y-restricciones.md` y `migracion/RESUMEN-MEMORIA.md`: datos personales y económicos. **Este
  repositorio es público.** Siguen en la carpeta del proyecto de Claude.
- `migracion/paquete-prop-firm-challenges.zip` y los .zip de `uploads/`: copias antiguas de lo que ya está en
  `conocimiento/`.
- Datos de mercado y series grandes (`walkforward\`, `cartera\`, `data\`) y los .set de la cuenta real: siguen en el PC.
- Los dashboards (ORB Challenge Tracker, ficha del EA v017) son artefactos de claude.ai; los enlaces están en `memoria/`.

## Regla a partir de ahora

Cada análisis nuevo del proyecto FTMO va a `proyecto_ftmo/analisis/AAAA-MM-DD-tema.md` y cada decisión a
`proyecto_ftmo/decisiones/`. La memoria de Claude solo apunta al archivo del repo.
