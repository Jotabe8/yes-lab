# Firmas y reglas relevantes

⚠️ Condiciones cambian a menudo: verificar en la web oficial antes de comprar.

## Actualización 25/10/2026 (verificado en ftmo.com, oct 2026)
- **Consistency** (pedidos desde el 12/10/2026, sustituye a la Best Day Rule): mejor día ≤ 50 % del beneficio TOTAL neto, para pasar y para cobrar. Instant: 30 %. **2-Step: no tiene.** Penaliza al ORB → el 2-Step pasa a ser el mejor producto.
- **1-Step:** objetivo 10 %, diaria 3 %, máx. trailing EOD (mayor saldo de cierre − 10 %, sin tope en el inicial); tras un retiro la pérdida máx. se reinicia al 90 %. Reparto 90 %. Cuota no reembolsable. Precios 10K 79 €, 25K 199 €, 50K 319 €, 100K 499 €, 200K 999 €.
- **2-Step:** fase 1 +10 %, fase 2 +5 %, 4 días mínimos por fase, diaria 5 %, máx. 10 % estática, reparto 80 %, cuota devuelta con el primer retiro. Precios 89 / 250 / 345 / 540 / 1.080 € (la simulación anual usó 439 €, que era un precio con promoción; con 540 € el neto medio baja ~600-880 €, ver `estado-proyecto.md`).
- **Precios oficiales (leídos en el HTML de ftmo.com el 25/10/2026, bloque "prices" de la tabla de precios, mismo en /en/, /en/2-step-challenge/ y /en/1-step-challenge/):** 2-Step 89 / 250 / 345 / 540 / 1.080 €; 1-Step 79 / 199 / 319 / 499 / 999 €; Instant 169 / 339 / 749 / 1.499 / 2.999 € (10K/25K/50K/100K/200K en USD). Pago único, cobrado en EUR. **Swing no tiene precio aparte** en la web pública (el configurador pide login, sin confirmar recargo en checkout). Ofertas solo 100K y solo si no tienes una activa: 2-Step 439 € "**solo FTMO Standard**" → **la 2-Step Swing 100K cuesta 540 €**; 1-Step 399 €. Swing solo existe en 2-Step; se puede pasar de Swing a Standard, no al revés ([FAQ](https://ftmo.com/en/faq/can-i-modify-my-platform-or-account-type/)).
- **Noticias:** en la fondeada Standard no se puede abrir/cerrar (ni saltar stop) 2 min antes/después de noticias señaladas. **Swing (solo 2-Step) exenta.** El 5,7 % de las salidas del ORB caen en la ventana de las 16:00 España.
- Copia entre cuentas propias de FTMO permitida dentro de 400.000 $. **FundedNext prohíbe operaciones idénticas entre cuentas** y limita a 300.000 $ por estrategia EA. Copiar el mismo sistema entre firmas puede motivar denegación de retiros.
- **Apalancamiento (verificado en ftmo.com el 25/10/2026):** Standard hasta 1:100 base, **índices 1:50**; **Swing hasta 1:30 base, índices 1:15** (HK50, US2000 y SPN35: 1:30 Standard / 1:9 Swing). US100.cash y GER40.cash entran en "índices": **1:15 en Swing**. Fuentes: FAQ [account specifications](https://ftmo.com/en/faq/what-are-the-account-specifications/), FAQ [Swing](https://ftmo.com/en/faq/ftmo-swing-account-type/) y blog [A few answers to your questions](https://ftmo.com/en/blog/a-few-answers-to-your-questions/) (desglose por clase de activo; artículo de 2022 revisado 13/10/2026). Los cambios de 2026 (oro feb, metales/petróleo/NZD may) mantienen la proporción Swing ≈ 0,3 × Standard. La tabla de Symbols no se pudo leer (carga dinámica): confirmar en MT5 (Market Watch → Especificación → margen 6,67 % = 1:15) al abrir la cuenta.
  - **Consecuencia para v018/v100 en Swing:** con 1:15 no se puede abrir más de ~15× la equity, y si el margen no llega MT5 rechaza la orden entera (no la recorta). Poner `InpMaxNotionalX` = **13** en la cuenta Swing (13×100K pide 86,7K de margen < 90K, el suelo de la pérdida máxima). Afecta solo a la cola alta (mediana 8,5×, rango típico 9-13×). Riesgo 2 %/1,5 % sin cambios. El valor por defecto 20 sigue valiendo para Standard (1:50).
- Índices de Asia en FTMO: JP225.cash, HK50.cash, AUS200.cash.

## Retiros (Rewards) en FTMO — verificado en ftmo.com el 25/10/2026
- **Cuándo:** se pide en Account MetriX desde el **día 14 tras la primera operación** de la cuenta fondeada (o cualquier día posterior); no hay calendario fijo, es a demanda. Hay que tener **todo cerrado** (posiciones y órdenes) al pedirlo: con el EA, pedirlo tras el cierre de las 22:30 servidor o en fin de semana.
- **Reparto:** 1-Step e Instant 90 %. 2-Step 80 %, 90 % con Scaling Plan o Premium. En 2-Step se puede hacer **rollover** (dejar el reward en la cuenta, mínimo 20 $/€); al retirarlo después se cobra al 100 % (no se aplica dos veces el reparto).
- **Mínimo:** 20 $ de beneficio cerrado (transferencia, Visa Direct, Mastercard Send); 50 $ en cripto.
- **Métodos:** transferencia bancaria, Visa Direct / Mastercard Send (hasta 20.000 $ por envío), Skrill (hasta 3.000 $), cripto. FTMO no cobra comisión por retirar. Opción de cobrar en FTMO Points (1 punto = 1 €, no canjeables por dinero).
- **Plazos:** FTMO revisa la solicitud y avisa en 1-2 días hábiles → el trader rellena los datos de cobro y la **factura** en FTMO Traders → el pago sale normalmente 1-2 días hábiles tras aprobar la factura. Total típico ~2-5 días hábiles más lo que tarde el banco.
- **Cuota:** 2-Step → se devuelve con el **primer** reward, al medio de pago original. **1-Step e Instant → no reembolsable** (confirmado; la cuenta actual de 10K no recupera los 79 €).
- **Consistency y retiros (1-Step e Instant; 2-Step no la tiene):** para poder cobrar, mejor día ≤ 50 % del beneficio total neto (Instant 30 %). No es infracción: se sigue operando hasta cumplirla. **Tras cada retiro el beneficio total vuelve a cero** y solo cuenta lo ganado después → para cada retiro hace falta neto ≥ 2 × el mejor día de ese periodo.
- **Cuenta tras el retiro:** en 1-Step la pérdida máxima se reinicia del todo (suelo de nuevo al 90 % del capital inicial). En Instant no se reinicia. Cambios de cuenta (p. ej. tipo/apalancamiento) se pueden tramitar tras cada retiro.
- **Scaling Plan (1-Step y 2-Step, no Instant):** cada 4 meses, con ≥ 10 % neto en esos 4 meses, ≥ 2 rewards procesados y saldo positivo → +25 % de tamaño (hasta 2 M$ en total). El 90 % por escalado es solo para 2-Step. La web no aclara si la Swing entra (se asume que sí, al ser 2-Step; confirmar).
- **Factura e impuestos:** el trader factura cada reward a FTMO, como persona física, autónomo o sociedad (lo elige). FTMO no retiene nada. Hablar con la gestoría antes del primer retiro (ver `04-marco-sector-y-fiscalidad.md`).
- **Identidad:** en 1-Step y 2-Step el KYC (FTMO Identity) y la firma del contrato se hacen al pasar el challenge, antes de recibir la cuenta fondeada (revisión 1-4 días hábiles).
- Fuentes: FAQ [How do I withdraw my reward?](https://ftmo.com/en/faq/how-do-i-withdraw-my-profits/), [Is the entry fee refunded?](https://ftmo.com/en/faq/is-the-entry-fee-refunded-after-passing-ftmo-challenge-1-step/), [Trading Objectives](https://ftmo.com/en/trading-objectives/), [Scaling Plan](https://ftmo.com/en/reward-growth-and-scaling-plan/), [relación legal](https://ftmo.com/en/faq/what-is-the-legal-relationship-between-an-ftmo-trader-and-ftmo-after-signing-the-ftmo-account-agreement/), [qué hacer al pasar](https://ftmo.com/en/faq/i-have-successfully-passed-what-to-do-now/).

## Para la ruta EA (vigente)
| Firma | Estado | Notas |
|---|---|---|
| **FTMO** | Principal | EAs permitidos. Tope 400.000 $ por trader o estrategia (4 × 100K). Precios 2-Step: 10K €89 · 25K €250 · 50K €345 · **100K €540** (más barata por dólar) · 200K €1.080. Fase 1 +10 %, fase 2 +5 %, pérdida diaria 5 %, máx. 10 %. Split 80 % (90 % con scaling). Primer reward desde el día 14 y luego a demanda, cuota reembolsada con el primero (ver sección Retiros). Noticias: prohibido abrir/cerrar ±2 min en cuenta Standard. Índices sin comisión en real (pendiente confirmar). |
| **FundingPips** | Segunda | EA propio permitido demostrando autoría con el código fuente; EAs de terceros prohibidos. Descuenta beneficios de operaciones ±5 min de noticias. |
| FundedNext | Casi descartada | EAs solo en cuentas < 50K. Stellar 2-Step €280–320 (50K), split 80→90 %, payout 14 días. |
| Alpha Capital Group, Goat Funded Trader | Sin evaluar a fondo | Aparecieron como compatibles en el análisis de PropFirmSniper (julio). |

## Descartadas
- **Apex Trader Funding**: prohíbe toda automatización ("No Automation or Algorithm Usage allowed"). También: trailing drawdown, regla de consistencia 50 %, activation fee, cierre tras 6 payouts.
- Futuros en general (TopStep, MyFundedFutures, Tradeify, Bulenox): la ruta NinjaTrader/NQ quedó abandonada.

## Reglas de gestión multicuenta
- Mismo EA en varias cuentas = resultados correlacionados. Escalonar fechas de inicio no mejora nada.
- Hedging entre cuentas/firmas: prohibido y detectable.
- Diversificar entre 2 firmas solo protege del riesgo de impago/quiebra (precedentes: The Funded Trader 2024, My Forex Funds 2023).
- Ventanas de noticias críticas para el ORB: datos de las 16:00 España y Fed a las 20:00 pueden pillar operaciones abiertas.
