# Lucid Trading: información oficial (revisada el 03-12-2026)

Fuente: centro de ayuda oficial support.lucidtrading.com (fecha de cada artículo entre paréntesis).
La web principal lucidtrading.com (precios, términos de uso, FAQ) no se pudo abrir desde aquí:
los precios vienen de dos webs de afiliados y se marcan como NO oficiales.
No se ha comprado ni registrado nada.

## Resumen para el ORB MNQ (LucidFlex 50K)

- Casi nada choca con el ORB: bots permitidos, noticias permitidas en Flex, cierre obligatorio 16:45 ET (22:45 Madrid) y el ORB sale antes de las 16:00 ET. España no está restringida.
- Compra recomendada sin cambios: LucidFlex 50K con límite diario (DLL) activado y consistencia 40 %. Precio de lista 127 $, 88,90 $ con código de afiliado del 30 % (PIP o PFT). Sin DLL cuesta unos 35 $ más.
- Lo nuevo que importa: (1) pasar a cuenta Live tras el 5.º retiro ya NO es automático, lo decide el equipo de riesgo; (2) cuenta borrada si pasa 30 días naturales sin operar, y el port de NinjaTrader no tiene el tope de 21 días (choque real, ver abajo); (3) DLL activado da retiros "a demanda" durante la sesión; (4) máximo 5 cuentas fondeadas por hogar.

## Reglas LucidFlex 50K

| Tema | Regla | Fuente (fecha) |
|---|---|---|
| Objetivo reto | 3.000 $ | Evaluation Account (19-10-2026) |
| Pérdida máxima (MLL) | 2.000 $, al cierre del día (EOD) y se arrastra con el máximo saldo de cierre; se bloquea en 50.100 $ cuando el saldo supera 52.100 $ | LucidFlex Drawdown (26-08-2026) |
| MLL tras un retiro | pasa directamente a 50.100 $ al pedir el primer retiro | LucidFlex Drawdown |
| Límite diario (DLL) | opcional, se elige al comprar; es "blando": solo bloquea hasta la sesión siguiente. Importe no publicado | Customization (20-10-2026) |
| Consistencia | solo en el reto: día mayor ≤ 40 % del beneficio (50 % pagando un extra); no aplica en fondeada ni Live | Consistency (19-10-2026) |
| Días mínimos | no hay regla formal; "desde 3 días" con 40 % | Evaluation Account |
| Contratos | reto: 4 minis / 40 micros. Fondeada por beneficio: 0-999 $ → 20 micros; 1.000-1.999 → 30; 2.000+ → 40; se actualiza al cierre; los retiros pueden bajar el escalón | Scaling Plan (06-05-2026) |
| Horario | cerrar todo antes de 16:45 ET L-V (Lucid cierra solo; pasarse no suspende la cuenta); reabre 18:00 ET D-J; en festivos con cierre anticipado, cerrar antes del cierre de mercado | Allowed Trading Times (26-08-2026) |
| Noticias | permitidas en Flex, Pro y Direct (prohibidas solo en LucidDaily) | Other Trading Activities (~mediados nov 2026) |
| Inactividad | cuenta sin al menos 1 $ de resultado en 30 días naturales se borra | Inactivity Policy (26-08-2026) |

## Retiros LucidFlex 50K (Payouts, 28-07-2026)

- Requisito: 5 días con al menos +150 $ cada uno y beneficio neto positivo en el ciclo; se reinicia tras cada retiro.
- Mínimo 500 $; máximo 50 % del beneficio, con tope 2.000 $ (no sube con más retiros).
- Reparto 90/10. Sin colchón (buffer) obligatorio. Se pide cualquier día; pago en ≤ 2 días hábiles.
- Con DLL activado: retiros "a demanda" dentro de la sesión (18:00-15:45 ET); tras uno se pausa la operativa hasta el final del día. Con DLL desactivado: retiros normales al cierre.
- Hasta 5 retiros por cuenta; después, revisión para Live.

## Cuenta Live (New Live Structure, 14-10-2026)

- El 5.º retiro es el máximo de la fondeada, no garantía de Live: "a discreción del equipo de riesgo". Si no te pasan a Live por no ser elegible y te queda ≥ 50 % del drawdown, devuelven el coste del reto.
- Live 50K empieza con saldo 0 $, drawdown 2.000 $ EOD, 40 micros, sin DLL, retiros diarios; el MLL se bloquea en 100 $ al ganar 2.000 $ o al pedir un retiro antes.
- Bono Live: 2.000 $ (reparto 90/10) al llegar a +4.000 $ con 20 días operados. Alternativa: cobrar al pasar el 50 % del saldo inicial Live (90/10).
- En Live no se puede mantener posición: Tradovate hasta 16:45 ET, Rithmic hasta 16:15 ET (el ORB sale antes, sin problema).
- Si se quema una Live: 2 semanas de espera. Si alguien del hogar está en Live, el resto del hogar no puede operar en simulado.

## Automatización, copias, cobertura

- "Automated trading systems and trade copiers are permitted"; el trader responde de cualquier fallo del software (Other Trading Activities).
- Prohibido: alta frecuencia, microscalping (> 50 % del beneficio en operaciones ≤ 5 s), aprovechar errores o desfases de precio del simulado, y cobertura: posiciones opuestas en el mismo contrato o en activos correlacionados (p. ej. ES largo / NQ corto) entre cuentas propias o ajenas (Prohibited Hedging). Copiar en la misma dirección entre cuentas propias está permitido.
- Máximo por hogar: 10 cuentas (retos + fondeadas), de ellas 5 fondeadas; 5 Live (Maximum Number of Accounts, 26-08-2026).

## Plataformas y país

- NinjaTrader, Tradovate y TradingView por CQG; Quantower, Sierra, ATAS, MotiveWave, MultiCharts… por Rithmic. Sin MT5 (Supported Platforms, 12-10-2026).
- Países restringidos (08-10-2026): España no está; sí Bulgaria, Lituania, Eslovenia, Islandia, Turquía, Rusia, Ucrania, Bielorrusia, Serbia, Montenegro, entre otros.
- Cuota única, sin suscripción ni activación al pasar a fondeada; los reinicios (resets) se pagan (Simulated Account Fees, 26-08-2026).

## Precios (NO oficiales: webs de afiliados, 30-11 y 02-12-2026)

- LucidFlex 50K: 127 $ de lista → 88,90 $ con código del 30 % (PIP en pipback.com, PFT en propfirmtrader.com). 25K: 76 → 53,20 $.
- DLL desactivado: unos 35 $ más. El extra de consistencia 50 % no tiene precio publicado.
- Otros 50K de lista: Pro 180 $, Daily 94 $, Direct 515 $.
- Comprobar el precio final en el carrito antes de pagar.

## Qué ha cambiado frente a las notas del 14-11 y 26-11

- Igual: objetivo 3.000 $, MLL 2.000 $ EOD con bloqueo en 50.100 $, consistencia 40 % solo en reto, escalado 20/30/40 micros, retiros 5 días ≥150 $ / mín 500 / 50 % hasta 2.000 / 90 %, cierre 16:45 ET, bots permitidos, España permitida, NinjaTrader por CQG.
- Nuevo o corregido:
  1. Paso a Live tras 5 retiros: ahora a discreción, no automático; Live empieza en 0 $ con bono por objetivo (+4.000 $ y 20 días).
  2. Precio de lista 127 $ (el 26-11 se anotó 140 $); con código 88,90 $.
  3. Consistencia: 40 % por defecto y 50 % como extra de pago (resuelve la duda del 03-12).
  4. DLL activado = retiros a demanda en sesión; DLL desactivado = más caro y retiros al cierre.
  5. Inactividad 30 días → cuenta borrada. Máximo 5 fondeadas por hogar.
  6. Noticias explícitamente permitidas en Flex.

## Puntos a vigilar con el ORB

- **Inactividad (el único choque real):** el port ORB_MNQ_Lucid.cs está hecho sobre el v018 y tiene el filtro de volatilidad pero NO el tope de 21 días del v019 (comprobado en el código el 03-12). Una racha del filtro de más de 30 días naturales borraría la cuenta. Además, 21 días de mercado son unos 29-31 días naturales, así que ni el tope actual del MT5 da margen seguro. Opciones (pendiente de visto bueno de Jorge): versión nueva del port con tope en días naturales (p. ej. 25), o vigilarlo a mano y hacer una operación mínima si la racha se acerca a 30 días.
- Los retiros bajan el beneficio y pueden bajar el escalón de contratos (de 40 a 20 micros); con riesgo 350 $ y stop típico el ORB usa pocos micros, así que no limita.
- No abrir otra cuenta Lucid operando en sentido contrario o en ES/NQ opuestos: sería cobertura prohibida.
- Festivos con cierre anticipado: el port ya no opera esos días (lista hasta 24-12-2027, comprobado en el código).
