---
name: orb-multicuenta-multifirma
description: 25/10/2026: viabilidad del ORB en varias cuentas/firmas (reglas oficiales FTMO, FundingPips, The5ers, FundedNext) y recomendación de escalar dentro de FTMO
metadata:
  type: project
  modified: 2026-10-25T17:08:01.205Z
---
- Reglas leídas en webs oficiales 25/10/2026: FTMO permite copia entre cuentas propias hasta 400K $ por estrategia; no prohíbe expresamente el mismo sistema en otras firmas (sí la coordinación "manipulativa" y posiciones opuestas). FundingPips: EA propio con prueba de autoría (código fuente), permite copiar a cuenta externa; fondeada descuenta beneficios ±5 min de noticias. The5ers: prohíbe "cross-operator coordinated trading" (texto amplio) y exige aprobación escrita del EA → arriesgada. FundedNext: EA solo < 50K.
- Correlación ≈ 1: N cuentas multiplican media, pérdidas, cuotas y caja negativa (1 cuenta 100K: ~+24.400 €/año, caja peor momento P10 ~−5.400 €); P(año negativo) ~11 % igual.
- **Recomendación dada:** 1 FTMO Swing 100K → segunda FTMO tras primer retiro → FundingPips solo como protección frente a impago, con confirmación escrita y EA adaptado (hora servidor, símbolo).
- Detalle: /mnt/project-files/analisis/2026-10-25-orb-varias-cuentas-y-firmas.md. Ver [[plan-proxima-cuenta-ftmo]]
- **Simulado en el PC 25/10 (`cartera/anio_4x100k.py`, cuota 540 €, misma serie en todas):** 1×100K +24.539 €/año (P10 −1.894, caja 10 % peor −4.860); 4×100K a la vez +98.158 € (P10 −7.575, 31 cuotas = 16.894 €, caja 10 % peor −19.440 €, 5 % peor −21.600 €); años negativos 12,7 % en todos los K (corr 1,00). Resumen: /mnt/project-files/analisis/2026-10-25-simulacion-4x100k-ftmo.md
- 25/10/2026: Jorge aparca otras firmas ("ya se investigará cuando llegue el momento"). Prioridad: encontrar un segundo sistema o adaptar el ORB a otro mercado para diversificar.
- **26/10/2026, reglas EA leídas:** Alpha Capital NO vale: blog oficial 16/10/2026 dice EA solo en MT5 y solo para gestión de riesgo; "a bot that enters and exits by itself is not allowed" (cierre inmediato), además requiere aprobación previa del EX5. Goat Funded Trader SÍ en principio: centro de ayuda (12/10/2026) permite EA propio (prueba con código fuente), prohíbe terceros, HFT y VPS/VPN desde 6/10/2026 (Jorge usa su PC, ok); copy trading solo con su copiador; noticias alto impacto ±5 min: beneficio limitado a 1 % del saldo inicial (dato de reseña thepropfirmguide, no oficial); índices 1:20 en evaluaciones, prohibido usar >80 % del margen en una operación (reseña).
- 26/10/2026 búsqueda ampliada (mayoría de fuentes de terceros): encajan para EA automático MT5 FTMO, Goat Funded, E8 Markets, BrightFunded, FunderPro, Blue Guardian (índices 1:10 fondeada), FundingPips. Con pegas: FXIFY (aprobación previa), Hola Prime (add-on EA +10 %), The5ers, FundedNext. Detalle: /mnt/project-files/analisis/2026-10-26-firmas-compatibles-ea.md
