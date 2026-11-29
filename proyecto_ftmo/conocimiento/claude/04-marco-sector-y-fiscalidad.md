# Marco del sector, economía y fiscalidad (España)

Fuente: Informe mayo 2026 + estudio multicuenta 27/09/2026.

## Estadísticas reales del sector (FPFX Tech, 300.000 cuentas)
- Pasan fase 1: 8–14 % · completan challenge + verificación: 4–7 % · reciben ≥1 payout: ~7 % · rentables a largo plazo: 1–3 %.
- Payout medio cuando ocurre: ~4 % del tamaño de cuenta.
- Causas de fallo: violar drawdown máximo; sobreapalancarse tras día ganador; forzar trades cerca del payout.
- Es capital simulado: la firma paga con cuotas de challenges fallidos → riesgo de contraparte real.

## Del bruto al neto (manual, informe de mayo)
- 2.000 € netos/mes ≈ 3.600 € brutos generados en cuentas; 4.000 € netos ≈ 7.500 €.
- Con 3 %/mes sobre nominal: 2 × 100K ≈ 2.000 € netos.

## Economía con el EA ORB (Monte Carlo, FTMO 2-Step 100K, 24 meses, neto de cuota, retiro 80 %, recompra si se pierde)
Por cuenta: 0,25 % → 7.800 $ · 0,3 % → 11.000 $ · **0,5 % → 19.700 $** · 0,75 % → 19.100 $ · 1 % → 14.800 $. Sin edge ≈ 0–2.000 $ (mediana en pérdidas).

Cartera 4 × 100K:
| Escenario | Riesgo | Primer retiro (mediana) | Bruto medio meses 13–24 | P(pérdida) |
|---|---|---|---|---|
| Edge backtest | 0,5 % | mes 8 | ~5.500 $/mes | 5 % |
| Edge backtest | 0,3 % | mes 12 | ~2.750 $/mes | 15 % |
| Edge a la mitad | 0,5 % | mes 11 | ~1.700 $/mes | 26 % |
| Edge a la mitad | 0,3 % | mes 15 | ~0 | 51 % |

Lectura: el resultado depende casi por completo de que el edge real se parezca al del backtest. Pérdida máxima aceptable sugerida por el modelo: ~3.200 € (dos recompras fallidas) — **pendiente de que Jorge la fije**.

## Fiscalidad España
- Retiros = **rendimientos de actividad económica** (base general IRPF, 19–47 %), no ganancia patrimonial (tesis minoritaria y arriesgada).
- Alta: modelo 036 (IAE 831.9), RETA (tarifa plana ~87 €/mes el primer año si se cumplen requisitos), modelo 130 trimestral (20 %), modelo 100 anual, modelo 349 + ROI al facturar a FTMO (UE). 720/721 si saldos en extranjero > 50.000 €.
- Factura por cada payout, sin IVA ni retención (firma extranjera).
- Deducibles: cuotas de challenges, VPS, plataformas/datos, formación, parte de suministros, equipos, cuota de autónomo, asesoría.
- Reservar ~30 % de cada payout para impuestos.
- SL solo compensa con beneficio sostenido > 50–60 K€/año.
- Alta de autónomo desde el primer payout cobrado.

## Riesgos principales
- Contraparte (quiebra/impago, cambios unilaterales de reglas, restricciones por país).
- Operativos: slippage demo vs real, noticias, diferencias de ejecución.
- Psicológicos: necesidad de payout → malas decisiones; sesgo de supervivencia en redes.
