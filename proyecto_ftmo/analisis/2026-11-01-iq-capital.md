# IQ Capital: ¿vale para el EA ORB US100? (01/11/2026)

**Veredicto:** compatible solo con el EA muy rebajado y tras confirmación escrita del soporte. No sustituye a FTMO. La oferta barata es la "Welcome Offer" (Core 50K, ~9 $; los 8 $ serán con algún cupón) y **al aprobar hay que pagar una activación de 129 $**. Como prueba barata se puede justificar; como cuenta principal, no.

⚠️ Casi todo viene de agregadores (thegodfunded, propfirmmap, propfirm.compare, oct 2026) y de la portada de iqcapital.io; hay contradicciones entre fuentes. No se ha leído el centro de ayuda oficial.

## Ficha

| Tema | Lo que hay | Efecto en el ORB |
|---|---|---|
| Plataforma | MT5 (escritorio/móvil, sin web), también Volumetrica y TradingView | OK. Hora de servidor y nombre del símbolo por confirmar (`InpSessionStart` etc.) |
| EA | Permitido si es propio/transparente, con código fuente; prohibidos bots comerciales, HFT, arbitraje. **Pero los términos generales prohíben bots de forma amplia** | Pedir confirmación por escrito antes de comprar |
| Noticias | Permitidas, también mantener posiciones | OK, mejor que FTMO Standard |
| Regla 15 s | ≥ 50 % de operaciones y beneficio con duración > 15 s | OK (el ORB dura minutos/horas) |
| **Pérdida máxima por posición** | **1 % del saldo inicial en evaluación, 0,5 % en fondeada.** Infracción = "soft breach" (cierra la operación); la 3.ª pierde la cuenta | **El gran choque:** v018 arriesga 2 % / 1,5 %. Habría que bajar a ~0,8 % reto y ~0,4 % fondeada (margen para deslizamiento) |
| Drawdown | Trailing al cierre del día (EOD), se bloquea en el saldo inicial. Core 50K: 3.000 $ (6 %). Algunas fuentes dan 2.000 $ y diario de 1.000 $ en la tabla nueva de la web | Más duro que el estático de FTMO |
| Objetivo | Core 8 %, 1 fase, sin días mínimos, 90 días | Al 0,8 % son ~10 R con ~7,5 R de colchón trailing |
| Consistencia | Core: ninguna en evaluación; **30 % en fondeada** (mejor día ≤ 30 % del beneficio). Rapid 40 % | Penaliza al ORB (pocos días grandes): tras un día de +3 R hacen falta +10 R para cobrar |
| Retiros | Cada 10 días activos, 90 % (algunas fuentes 80 %), **máx. 50 % del beneficio por solicitud**, topes por solicitud (50K: 1.500 $ las dos primeras). Tras el primer retiro, el nuevo beneficio debe cubrir el 50 % del siguiente | Cobros lentos y limitados |
| Apalancamiento | Índices 1:25, sin comisión en índices | Con 0,4-0,8 % de riesgo no limita |
| Otros | Cierre por 8 días sin operar; copy trading prohibido; fondeada simulada; hasta 10 cuentas | OK con el EA diario |

## Reputación
- Trustpilot 4,7 con ~555 opiniones (la firma no responde a las negativas); propfirmmap 6,5/10, grado B.
- No regulada; jurisdicción contradictoria (Santa Lucía, Emiratos, Dubái, agente de pago en Chipre). CEO Christoph Radecker.
- No se han visto quejas de retiros denegados en la muestra leída, pero sí de cierres por las reglas de riesgo.

## La oferta
- Welcome Offer - Core 50K: 9 $ (una por usuario; excluida de otros cupones). **+129 $ de activación al aprobar.** Coste real si sale bien ≈ 137 $.
- Ahora mismo (Halloween): 80 % dto. + 3x1 en todo; Core 50K 39-49 $, 100K ~95-100 $ (activación 129-149 $ aparte).

## Si se prueba
1. Escribir al soporte: EA propio con código fuente, ORB 1 operación/día en US100, ¿permitido en evaluación y fondeada? Guardar la respuesta.
2. Copia del EA con `InpRiskP1Pct` ≈ 0,8, `InpRiskFundedPct` ≈ 0,4, frenos `InpDailyLossPct`/`InpMaxLossPct` adaptados al trailing EOD (el EA mide pérdida desde el inicio de fase, no trailing: el colchón real es menor), horario a la hora del servidor de IQ.
3. Cifra orientativa sin simular: fondeada 50K al 0,4 % → 200 $/R × 0,116 R/op × ~250 ops ≈ 5.800 $/año brutos antes de topes y consistencia.

Fuentes: [thegodfunded ficha](https://thegodfunded.com/en/firms/iqcapital/) · [thegodfunded retos](https://thegodfunded.com/en/firms/iqcapital/challenges/) · [propfirmmap review](https://propfirmmap.com/blog/iqcapital-review) · [propfirm.compare](https://propfirm.compare/propfirm/iq-capital) · [Trustpilot](https://www.trustpilot.com/review/iqcapital.io?page=4) · [iqcapital.io](https://iqcapital.io)
