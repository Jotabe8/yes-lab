# ORB en varias cuentas y varias firmas a la vez (25/10/2026)

Base: 2-Step Swing 100K, v018 (2 % reto / 1,5 % fondeada, BE +2 R), cuota 540 €. Cifras por cuenta de `cartera__RESULTADOS_FONDEADA_VARIANTES.md` ajustadas de 439 € a 540 € (7,8 cuotas/año × 101 €). Sin impuestos.

## 1. Reglas (leídas en las webs oficiales el 25/10/2026)

| Firma | EA propio | Copiar entre tus cuentas | Mismo sistema en otras firmas | Límite |
|---|---|---|---|---|
| **FTMO** | Sí (aviso: EAs de terceros compartidos ponen en riesgo por el límite de capital) | Sí, dentro del límite | No lo prohíbe expresamente; prohíbe operaciones coordinadas "en cuentas de varios operadores" con fin de manipulación y las posiciones opuestas | **400.000 $ por trader o estrategia**, sumando todas las cuentas y challenges |
| **FundingPips** | Sí, con prueba de autoría (el .ex5 solo no vale; código fuente) | Sí, entre tus cuentas, y **permite expresamente copiar a una cuenta externa** | Implícitamente sí (permite copiar hacia fuera); hedging entre cuentas prohibido | No encontrado |
| **The5ers** | Sí, con código fuente propio, SL visible y **aprobación previa por escrito** (T&C) | Prohíbe "copy trading con otras cuentas" | **Prohíbe "cross-operator coordinated trading, alone or in concert", en cuentas de otras firmas.** El ejemplo es con posiciones opuestas, pero el texto es amplio | Tope por programa |
| FundedNext | Solo cuentas < 50K, con cargo extra | Sí, entre tus cuentas, máx. 300.000 $; pero cada EA no puede repetir operaciones idénticas entre cuentas | No lo trata | 300.000 $ por EA |

Lectura práctica: el mismo ORB en **FTMO + FundingPips** es defendible con los textos actuales. En The5ers es arriesgado (texto amplio y aprobación previa). FundedNext no sirve para 100K con EA. Ninguna firma ve las cuentas de otra, pero algunas comparten datos de riesgo y el motivo típico de denegar un retiro es "operaciones coordinadas": guardar el código fuente y no operar nunca en sentido contrario entre cuentas.

Pendientes antes de usar una segunda firma: hora del servidor (el EA asume NY+7, la apertura a las 16:30 servidor), nombre del símbolo (US100.cash frente a NAS100/USTEC), apalancamiento en índices y regla de noticias (FundingPips fondeada descuenta beneficios de operaciones abiertas o cerradas ±5 min de noticias; las abiertas ≥ 5 h antes quedan fuera, el ORB no).

## 2. Economía con correlación total

Es la misma señal: N cuentas = una cuenta multiplicada por N. Se multiplican la media, las pérdidas y las cuotas; la probabilidad de un año negativo no baja.

| Cuentas 100K | Neto medio/año | P10 (año malo) | Años negativos | Cuotas pagadas/año | Caja en el peor momento (10 % peor) |
|---|---|---|---|---|---|
| 1 | ~+24.400 € | ~−1.800 € | ~11 % | ~4.200 € | ~−5.400 € |
| 2 | ~+48.800 € | ~−3.600 € | ~11 % | ~8.400 € | ~−10.800 € |
| 4 (tope FTMO 400K) | ~+97.600 € | ~−7.200 € | ~11 % | ~16.800 € | ~−21.600 € |

Entre firmas distintas la correlación no es exactamente 1 (feeds, spreads y fase de cada cuenta), pero queda muy cerca: las rachas malas llegan a la vez y las recompras también. Lo único que diversifica una segunda firma es el riesgo de impago o cierre de la firma.

## 3. Prácticos (un solo PC, sin VPS)
- Un terminal MT5 por firma (instalaciones separadas); por CPU no hay problema.
- Un corte de luz o de internet afecta a todas las cuentas a la vez: el stop está en el servidor, pero el cierre de las 22:30 y la salida FOMC no se ejecutan. Con N cuentas el coste de un fallo se multiplica por N.
- Slippage: cada orden va a su servidor y no se estorban; la diferencia está en el feed de cada firma (rangos y entradas algo distintos).
- FTMO T&C 7.5: con varias cuentas, la exposición acumulada por idea suma. Con copia entre cuentas propias dentro de 400K está permitido, pero no mezclar riesgos muy distintos entre cuentas.

## 4. Recomendación
Viable, pero no ahora en paralelo. Con 1.500 € de bankroll, una segunda cuenta duplica la caja negativa del peor momento (~−10.800 €) sin bajar la probabilidad de año malo. Orden:
1. Una FTMO 2-Step Swing 100K.
2. Tras el primer retiro (cuota devuelta), la segunda FTMO 100K. Mejor ampliar dentro de FTMO hasta 400K que repartir entre firmas, porque FTMO permite la copia entre cuentas propias.
3. FundingPips solo como protección frente a impago de FTMO, cuando haya dos fondeadas, tras confirmar por escrito con su soporte el uso del mismo EA en otra firma y adaptar hora de servidor y símbolo.

## Fuentes
- FTMO: [Forbidden Trading Practices](https://ftmo.com/en/forbidden-trading-practices/), [How many accounts can I have?](https://ftmo.com/en/faq/how-many-accounts-can-i-have/), [Instruments and strategies](https://ftmo.com/en/faq/which-instruments-can-i-trade-and-what-strategies-am-i-allowed-to-use/)
- FundingPips: [Trading Conduct and Security Standards](https://help.fundingpips.com/hc/en-us/articles/34505029138449-Trading-Conduct-and-Security-Standards), [News Trading & Weekend Holding](https://help.fundingpips.com/hc/en-us/articles/34504137479441-News-Trading-Weekend-Holding)
- The5ers: [Prohibited Trading Practices](https://www.the5ers.com/faqs/prohibited-trading-practices/), [Can I use an EA?](https://the5ers.com/faqs/can-i-use-an-ea-expert-advisor-can-i-set-a-stealth-mode-stop-loss/), [Terms and Conditions](https://the5ers.com/terms-and-conditions/)
- FundedNext: [Copy trading rule](https://help.fundednext.com/en/articles/8019805-what-is-the-copy-trading-rule-at-fundednext), [Is EA allowed?](https://help.fundednext.com/en/articles/8020763-is-ea-allowed-in-fundednext)
- Alpha Capital: su página no cargó; según la investigación del 23/10 (fuentes de terceros) solo permite EAs de gestión.
