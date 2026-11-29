# Más prop firms para el EA ORB (26/10/2026)

Filtro: EA propio **totalmente automático** en **MT5**, con índices (US100). Lo que más afecta al ORB: restricciones de noticias en la fondeada (algunas salidas caen cerca de las 16:00) y reglas de consistencia (penalizan días grandes).

⚠️ Salvo donde pone "oficial", los datos vienen de agregadores y reseñas (fechas indicadas). Confirmar en la web de la firma y, mejor, por escrito al soporte antes de comprar.

## Encajan (en principio)

| Firma | EA automático | Condiciones EA | Noticias en fondeada | Consistencia | Notas |
|---|---|---|---|---|---|
| **FTMO** (actual) | Sí | Propio o de terceros; máx. 2.000 peticiones/día | Standard ±2 min; **Swing exenta** | 2-Step: ninguna | Referencia |
| **Goat Funded Trader** | Sí (oficial, 12/10/2026) | Solo propio, con código fuente; sin VPS/VPN desde 6/10 | ±5 min: beneficio limitado al 1 % del saldo | Solo Instant/Blitz | Ganancias de operaciones < 2 min no cuentan en fondeada. Índices 1:20. Ya suscrito a su boletín |
| **E8 Markets** | Sí | Propio o de terceros; 1 estrategia por usuario; máx. 2.000 peticiones/día | Sin restricción en forex/CFD | No consta | Máx. 100 lotes por ticket en índices. Fuente: fundedtrading jun 2026 (en parte con datos de 2025) |
| **BrightFunded** | Sí | Prohíbe HFT, grid, arbitraje | ±5 min: se quita el beneficio (no cierra la cuenta) | Ninguna general | Índices 1:20, sin comisión. Split 80 %, 90 % con escalado. Copia entre cuentas propias permitida, incluso de otras firmas |
| **FunderPro** | Sí | Hay que tener el código fuente | ±2 min prohibido abrir; con el add-on **Swing**, permitido | No consta | Fuente: pickmytrade, reglas revisadas 4/9/2026 |
| **Blue Guardian** | Sí | Prohíbe HFT, tick scalping, arbitraje | ±5 min: beneficio retirable | 2-Step Standard/Classic: no aplica | Índices 1:20 evaluación, **1:10 fondeada** (con 1:10, el `InpMaxNotionalX` tendría que bajar a ~8). Split 85 % |
| **FundingPips** | Sí | Solo propio, con código fuente | ±5 min: no abrir ni cerrar | Según programa | Ya estaba en el proyecto como segunda opción. Sin boletín público |

## Con pegas serias

| Firma | Pega |
|---|---|
| **FXIFY** | EA solo con aprobación previa del soporte; ojo con "herd trading". 2-Step Classic: consistencia 25 % |
| **Hola Prime** | EA solo en MT5 pagando el add-on (+10 %); exige declarar la estrategia; consistencia 40 % en fondeada on-demand |
| **The5ers** | Fuentes contradictorias: una dice que no hace falta aprobación; nuestra lectura oficial del 25/10 pedía aprobación escrita y prohíbe la "coordinación entre operadores" |
| **FundedNext** | EA solo en cuentas < 50K; operaciones a ±5 min de noticias cobran al 40 % |

## Descartadas

- **Alpha Capital:** el bot no puede entrar ni salir solo (blog oficial, 16/10/2026).
- **Maven, Alpha Futures, Apex:** prohíben los EAs.

## Recordatorios del proyecto

- La misma operativa en varias firmas = correlación ≈ 1. Diversificar firmas solo protege frente a impago o quiebra, no frente a malas rachas.
- Plan vigente: escalar dentro de FTMO primero (ver `2026-10-25-orb-varias-cuentas-y-firmas.md`).

Fuentes: [Goat FAQ EA](https://help.goatfundedtrader.com/en/articles/10749630-can-i-use-expert-advisors-eas) · [Alpha Capital blog](https://alphacapitalgroup.uk/posts/can-you-use-an-ea-on-a-prop-firm-2026) · [fundedtrading.com EA firms (jun 2026)](https://fundedtrading.com/prop-firms-for-expert-advisors-ea-trading/) · [NYC Servers (jul 2026)](https://newyorkcityservers.com/blog/best-prop-firms-ea-trading) · [FunderPro (pickmytrade, sep 2026)](https://blog.pickmytrade.trade/funderpro-automation-limits/) · [BrightFunded](https://thegodfunded.com/en/firms/brightfunded) · [Blue Guardian](https://thegodfunded.com/en/firms/blueguardian/) · [Hola Prime](https://thegodfunded.com/en/firms/holaprime/) · [FXIFY](https://www.quantvps.com/prop-firms/fxify) · [PropFirmMap](https://propfirmmap.com/blog/prop-firm-trading-rules-explained-eas-news-copy-trading-2026)
