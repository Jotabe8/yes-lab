# Funding Pips: ofertas y compatibilidad con el EA ORB US100 (02/11/2026)

**Veredicto:** el EA se puede usar (propio, con código fuente) y la evaluación encaja bien. El problema está en la fondeada: desde el 16/03/2026 aplican un apalancamiento "dinámico temporal" en índices que baja a 1:5 a partir de 0,5 lotes, y eso choca con el tamaño del ORB al 1,5 %. Si se compra, el mejor modelo es el **2-Step Flex 100K** (o el 2-Step Standard), cobrando **quincenal al 80 %** (sin consistencia). Nunca On Demand ni Zero.

Fuente: centro de ayuda oficial (artículos actualizados hoy 02/11/2026, salvo Conducta del 19/08/2026) y portada de fundingpips.com, leídos en el navegador.

## Oferta actual
- **Código HALLOWEEN:** 20 % dto. clientes nuevos, 15 % existentes (banner de la portada el 02/11; sin fecha de fin visible, probablemente acaba pronto). También aparece el código HELLO (20 % primera compra).
- Precios 100K sin descuento → con 20 %:

| Modelo | Objetivos | Diaria | Máx. (estática) | Días mín. | Precio | Con HALLOWEEN |
|---|---|---|---|---|---|---|
| 2-Step Standard (5 % diaria) | 8 % / 5 % | 5 % | 10 % | 3 | 652 $ | ~522 $ |
| 2-Step Standard (3 % diaria) | 8 % / 5 % | 3 % | 10 % | 0 | 544 $ | ~435 $ |
| **2-Step Flex** | 10 % / 8 % | 4 % | **12 %** | 1 | 555 $ | ~444 $ |
| 2-Step Pro | 6 % / 6 % | 3 % | 6 % | 0 | 466 $ | ~373 $ |
| 1-Step Flex | 12 % | 2 o 3 % | 12 % | 0 | 666 $ | ~533 $ |
| Zero (instantánea) | — | — | — | — | — | **descartada** (noticias = cierre) |

Diaria: sobre el mayor entre saldo y equity de apertura del día.

## Reglas frente al ORB

| Tema | Regla oficial | Efecto en el ORB |
|---|---|---|
| EA | Terceros: solo como gestor de riesgo. **EA propio: automatización total permitida con prueba de autoría** (.mq5 sin compilar, historial de versiones, entorno de desarrollo o explicación en llamada). El .ex5 solo no vale. Concurso mensual: ningún EA | OK. Guardar las versiones .mq5 y saber explicar la lógica |
| VPN / VPS | **Prohibido** conectarse por VPN o VPS | OK con el PC de casa. Choca con el plan de VPS para la segunda cuenta |
| Apalancamiento evaluación | Índices 1:20 (cuentas con add-on Swing o Swap-free: 1:5) | OK al 2 % (nocional mediana 7,4×, p90 10,8×). No coger el add-on Swing |
| **Apalancamiento fondeada** | "Temporal" desde 16/03/2026 en índices: 0-0,05 lotes 1:50, 0,05-0,10 1:30, 0,10-0,15 1:25, 0,15-0,25 1:20, 0,25-0,50 1:10, **≥0,50 lotes 1:5** | **El gran choque.** Al 1,5 % el ORB pide ~5,5× de nocional (mediana); casi todo el tamaño va a 1:5 → no hay margen. Habría que bajar a ~0,8-1 % o `InpMaxNotionalX` ≈ 4. Depende del tamaño de contrato del NAS100 en su servidor: comprobar en la Free Trial |
| Noticias evaluación | Sin restricción (aunque "operar noticias a propósito" está prohibido) | OK |
| Noticias fondeada | Soft breach: se **descuenta el beneficio** de operaciones abiertas o cerradas ±5 min de noticia/discurso de alto impacto (USD incluye ISM, JOLTS, confianza consumidor a las 10:00 NY). Excepción: abiertas ≥5 h antes | Igual que lo ya anotado. Algún día de 10:00 NY se pierde el beneficio |
| Fin de semana | Fondeada: restricción temporal, el sistema cierra posiciones | OK (intradía) |
| Consistencia | Standard: semanal 60 % / quincenal 80 % sin consistencia. Flex: quincenal 80 % (o 95 % con 3 días rentables/ciclo) sin consistencia. **On Demand 100 %: consistencia 35 %, 7 días ≥0,5 % y "Striking System" con aviso si una idea pierde ≥1 %** | Elegir quincenal 80 %. On Demand es incompatible con el ORB al >1 % |
| Pro | Diaria 3 %, máx. 6 % | Demasiado estrecho al 2 % (3 stops = fuera) |
| Copia | Entre cuentas propias de FP permitido; FP como maestra hacia cuenta externa permitido; entrada desde fuera prohibida | El mismo EA en FTMO y FP es defendible |
| Otros | Inactividad 30 días; retiro mínimo 1 % del tamaño; IP de la misma región | OK |

## Si se compra
1. Antes: abrir la **Free Trial** para ver tamaño de contrato y margen del NAS100, hora del servidor (`InpSessionStart`) y nombre del símbolo.
2. Modelo 2-Step Flex 100K (12 % estático da ~6 stops de colchón al 2 %) o Standard 5 % diaria. Pago quincenal 80 %.
3. Evaluación al 2 % con `InpMaxNotionalX` ≤ 18. Fondeada: riesgo y tope de nocional ajustados al apalancamiento dinámico (si sigue vigente).
4. Comprar con HALLOWEEN mientras dure (o HELLO).

Fuentes: [Trading Conduct and Security Standards](https://help.fundingpips.com/hc/en-us/articles/34505029138449-Trading-Conduct-and-Security-Standards) · [News Trading & Weekend Holding](https://help.fundingpips.com/hc/en-us/articles/34504137479441-News-Trading-Weekend-Holding) · [2 Step Standard](https://help.fundingpips.com/hc/en-us/articles/34501809112081-2-Step-Standard) · [2 Step Pro](https://help.fundingpips.com/hc/en-us/articles/34502027344017-2-Step-Pro-Model) · [FundingPips Zero](https://help.fundingpips.com/hc/en-us/articles/34502157694865-FundingPips-Zero) · [fundingpips.com](https://fundingpips.com/)
