# FTMO Challenge Terms and Conditions — puntos relevantes para el proyecto

Revisado el 09/10/2026 sobre la versión "Last updated on 4 August 2026" (PDF subido por Jorge, 22 págs.).

## Afectan directamente al plan
1. **Moneda de la cuenta = USD** (cláusula 5.3.4). Si la P/L de una posición está en otra moneda que la cuenta, FTMO aplica un ajuste del 0,7 % sobre cada resultado realizado (reduce ganancias y aumenta pérdidas). US100.cash liquida en USD → elegir cuenta en USD. Con cuenta en EUR el ajuste costaría ~0,01 R por operación (~5 % del edge).
2. **Tope de 400.000 USD de capital inicial sumando TODAS las cuentas** (5.8.5 c y 6.3), challenges incluidos, por cliente, por estrategia y por beneficiario. Al escalar (cuentas fondeadas + challenges en curso) la suma no puede pasar de 400K.
3. **Normas de gestión de riesgo** (7.4–7.6), discrecionales. Hay que evitar:
   - posiciones "sustancialmente mayores" que el resto de tus operaciones **en cualquiera de tus cuentas** (7.5.1);
   - un número de posiciones sustancialmente distinto al habitual (7.5.2);
   - acumular "Risk per Trade Idea" (7.5.3).
   Consecuencias posibles: borrar operaciones, dar el challenge por fallado, bajar el apalancamiento, imponer un riesgo máximo por idea, cerrar todas las cuentas sin reembolso (7.6, 7.8, 7.9).
   - Implicaciones: no tener a la vez una cuenta al 0,5 % (v0.16) y otra al 2 % (AGR) para no dar la imagen de tamaños muy dispares. Dentro de la AGR el riesgo es constante por fase.
   - El modo "lote mínimo hasta completar 4 días" tras alcanzar el objetivo podría verse como operaciones sustancialmente más pequeñas para cumplir un requisito. Caso raro (pasar +10 % en menos de 4 días); valorar sustituirlo por un riesgo reducido pero proporcionado.
4. **Inactividad** (13.2.3): pueden cancelar el challenge si (a) 30 días seguidos sin abrir operación, o (b) se mantiene una pérdida entre el 8 % y el 10 % del capital inicial más de 30 días; operar de forma distinta a la habitual para evitarlo cuenta como incumplimiento.
5. **Activación** (5.8.4): cada fase se activa con la primera operación; si no se activa en 30 días, se suspende.
6. **Sin reembolso** de la cuota una vez pagada (3.12). El derecho de desistimiento de 14 días se pierde al abrir la primera operación (12.1).
7. **Muchas compras** (3.14.2): si FTMO considera "inusualmente alto" el número de pedidos puede avisar, poner un periodo de enfriamiento o suspender pedidos. La estrategia de recomprar challenges (mediana 5, p90 9) debería hacerse de forma escalonada.
8. **Evaluación con todo cerrado** (5.8.6): no evalúan una fase con posiciones u órdenes abiertas. El EA cierra cada día a las 22:30 servidor.
9. **Uso personal** (7.2): nadie más puede operar o acceder a la cuenta. Usar el propio EA está permitido. Hay que avisar a FTMO si otro usuario de FTMO usa el mismo dispositivo o medio de pago (9.5).
10. **Problemas técnicos** (14.1): reportarlos enseguida; si se sigue operando tras detectar un fallo sin respuesta de soporte, el resultado es responsabilidad del trader.
11. Las prácticas prohibidas concretas están en una lista aparte de la web (no en el PDF). Según fuentes secundarias: EAs permitidos salvo alta frecuencia (> 2.000 peticiones al día), copiar señales de terceros o EAs comerciales compartidos, hedging entre cuentas, arbitraje de latencia, abuso de gaps (abrir dentro de las 2 h antes de un cierre de mercado de 2 h o más), repartir beneficio para esquivar la Best Day Rule (1-Step). El EA del proyecto (propio, 1 operación/día, cierra 22:30 servidor, salta cierres anticipados) no choca con ninguna.

## Tipos de cuenta (revisado el 09/10/2026)
Dos elecciones independientes del tamaño: **1-Step o 2-Step**, y en 2-Step **Standard o Swing**.

| | 2-Step Standard | 2-Step Swing | 1-Step (solo Standard) |
|---|---|---|---|
| Fases | 10 % + 5 % | 10 % + 5 % | 10 % |
| Pérdida diaria | 5 % | 5 % | **3 %** |
| Pérdida máxima | 10 % estática | 10 % estática | 10 % **trailing**: desde el balance de cierre de día más alto, sube y nunca baja ni se bloquea; en la cuenta fondeada se reinicia tras cada retiro |
| Días mínimos | 4 por fase | 4 por fase | no aparecen |
| Best Day Rule (mejor día ≤ 50 % del beneficio de los días positivos) | no | no | sí, en challenge y en la fondeada para cobrar; no es infracción, se sigue operando hasta cumplirla |
| Reparto | 80 % (90 % con escalado) | igual | 90 % |
| Apalancamiento | hasta 1:100 (índices ~1:50) | hasta 1:30 (índices menor, sin confirmar) | como Standard |
| Noticias/fin de semana en la fondeada | restringido (±2 min, lista FTMO) | sin restricción | restringido |
| Precio 10K / 100K | €89 / €540 | igual | ~79 / ~499 (fuente secundaria, sin confirmar) |
| Reembolso de la cuota con el primer retiro | sí | sí | no confirmado |

Fuentes: ftmo.com/en/trading-objectives/, ftmo.com/en/1-step-challenge/, ftmo.com/en/faq/what-is-the-swing-account-type-and-how-does-it-work/, ftmo.com/en/faq/what-are-the-account-specifications/, propfirmkey.com (precios).

**⚠️ Revisado el 25/10/2026:** desde el 12/10/2026 la Best Day Rule se sustituye por la **Consistency** (mejor día ≤ 50 % del beneficio total neto; 2-Step sin ella) y el 1-Step trailing no se bloquea en el inicial. Con eso, las conclusiones de abajo quedan superadas: ahora se recomienda **2-Step Swing 100K con la v018** (ver `estado-proyecto.md`, sección ⭐). El apalancamiento de la Swing en índices sigue sin confirmar.

**Conclusiones para el ORB (09/10/2026, superadas):**
- **Swing descartada:** su ventaja (noticias y fin de semana) no le sirve a un EA intradía que cierra cada día y ya sale antes del FOMC, y su menor apalancamiento puede quedarse corto para la AGR al 2 % (exposición mediana 8,5 veces la cuenta, p90 11,6).
- **Simulación 1-Step vs 2-Step** (bootstrap de las 628 operaciones, 10K, cuota $104 en ambos sin reembolso en 1-Step, recompra al fallar, 12 meses, 1 operación/día; trailing modelado sobre el balance de cierre, Best Day Rule exigida para pasar y para cobrar):

| Modelo y riesgo (challenge / fondeada) | Neto 12 m (media / mediana) | P(pérdida) | 1.er retiro ≤ 3 m / ≤ 6 m | Cuotas (media) |
|---|---|---|---|---|
| 2-Step 2 % / 0,75 % | 2.548 $ / 2.365 $ | 8 % | 56 % / 87 % | 5,2 |
| **1-Step 2 % / 0,75 %** | **3.240 $ / 3.015 $** | **4 %** | **73 % / 95 %** | 5,8 |
| 2-Step 1 % / 0,5 % | 1.561 $ / 1.437 $ | 10 % | 35 % / 71 % | 2,3 |
| 1-Step 1 % / 0,5 % | 2.088 $ / 1.955 $ | 5 % | 58 % / 89 % | 2,3 |

- El 1-Step sale mejor (una sola fase, 90 % de reparto, más barato) pese al trailing y la Best Day Rule. **Pendiente:** confirmar precio y reembolso del 1-Step en la web oficial, y adaptar la AGR (pérdida diaria 3 %, suelo trailing desde el balance más alto de cierre de día en el colchón, sin Fase 2). La AGR actual está hecha para 2-Step: en un 1-Step calcularía el colchón contra un suelo estático y podría romper el trailing.
- Con 2 % de riesgo, la pérdida diaria del 3 % no limita (1 operación/día), salvo slippage muy grande.

## Contexto
- Las cuentas son de trading simulado; la cuota no es depósito y el capital no tiene valor monetario (5.3).
- Ley aplicable: República Checa; consumidores UE pueden usar la ADR de la Česká obchodní inspekce (17).
- FTMO puede cambiar los términos con 7 días de aviso (15).
