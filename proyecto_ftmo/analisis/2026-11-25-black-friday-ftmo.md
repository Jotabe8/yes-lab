# Black Friday FTMO 2026: ¿Standard con descuento o Swing a precio completo? (25/11/2026)

## La oferta (verificado en ftmo.com con el Chrome de Jorge, 25/11/2026)
- Correo de FTMO del 23/11: "Black Friday: up to 30% off". Sin código: el precio ya sale rebajado. Sin fecha de fin publicada.
- 2-Step: 10K 62 € (−30 %), 25K 199 €, 50K 276 €, **100K 432 € (en vez de 540 €)**, 200K 864 € (todas −20 %).
- Según Jorge, el descuento es solo para la cuenta Standard. La web no lo indica en la tabla (el tipo de cuenta se elige en el checkout); no verificado aquí.
- FAQ oficial: el cambio de Standard a Swing **no está disponible** (solo de Swing a Standard). Comprar Standard barata y pasarla luego a Swing no es posible.

## Encaje del ORB en Standard
- **Apalancamiento:** índices 1:50 en Standard (1:15 en Swing) → `InpMaxNotionalX` puede quedarse en **20** (valor por defecto). Mejor que en Swing, donde había que bajarlo a 13 y se recortaba la cola alta.
- **Noticias:** la restricción de ±2 min solo aplica en la cuenta FTMO fondeada, no en el challenge (FAQ oficial). En la fondeada: activar `InpNewsExit` = true (cierre antes de noticias USD de alto impacto; ya existe en v018) o cerrar a mano en días de noticia.
- **Fin de semana / overnight:** solo restringido en Standard fondeada; el ORB cierra cada día (FOMC aparte), no le afecta.

## Números
- Ahorro: 540 − 432 = 108 € por cuota; con ~7,5 cuotas/año simuladas ≈ 810 €/año.
- Coste de Standard frente a Swing (simulación 24/10, 2-Step 100K): Swing +18.272 € vs Standard con cierre en días de noticia +16.772 € → ~1.500 €/año a favor de Swing.
- Neto: Swing a 540 € sigue ~+700 €/año mejor que Standard a 432 €, sin contar la mejora de `InpMaxNotionalX` 20 en Standard (no cuantificada, juega a favor de Standard). Diferencia pequeña, dentro del ruido.
- Igual que el 09/11 (oferta 439 € Standard): el Black Friday solo rebaja 7 € más.

## Recomendación
No es una oferta que cambie el plan. Si Jorge iba a comprar la 100K ahora, las dos opciones son prácticamente equivalentes:
- Swing 540 €: algo mejor en esperanza, sin tocar la configuración de noticias, `InpMaxNotionalX` 13.
- Standard 432 €: paga 108 € menos, `InpMaxNotionalX` 20, y en la fondeada `InpNewsExit` = true.
Si no iba a comprar ahora (prioridad: la 10K actual), no adelantar la compra por esta oferta.
