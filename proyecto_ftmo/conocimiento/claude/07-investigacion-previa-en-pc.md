# Investigación previa guardada en el PC (abril–junio 2026)

Cuatro carpetas con trabajo anterior al reinicio de septiembre. Todo está **cerrado o aparcado**; sirve como archivo de resultados y de herramientas reutilizables.

## 1. `Documents\Claude\Projects\NNFX algo FTMO challenge` (abr–may 2026)
Objetivo: pasar FTMO 2-Step 100K con EAs D1 estilo NNFX. Tiene su propio CLAUDE.md.
- **NNFX_Clasico_v2** (ALMA 50 + ASH(9,2) + SSL(10) + Hawkeye Volume; SL 1×ATR, TP fijo 1,5×ATR, posición única). Pares finales válidos: **EURAUD** (PF 1,29, DD −4,4 %, WF OOS+ 69 %) y **USDJPY** (PF 1,29, DD −3,9 %, WF OOS+ 77 %) 2015–2026, riesgo 0,25 %. GBPJPY y USDCHF descartados. En otra fase: portfolio 5 pares a 0,40 % → P(pass) 69,7 % por MC, **mediana ~210 días (~10 meses)** por challenge.
- EAs complementarios: FTMO_Turtle_S2_D1 (XAU/US500/US100/UKOIL), FTMO_Donchian_H4 (EUR/GBP/AUD/CAD). H3/Fisher deprecado (bug).
- Estado: pendiente Strategy Tester por par, test multi-instancia en demo, test kill switch, demo 2–4 semanas. Nunca se llegó a comprar challenge.
- **Hallazgos técnicos reutilizables**: `iATR` de MT5 usa **SMA del TR, no Wilder** (usar `atr_mt5()` en Python); paridad MT5↔Python verificada por indicador (`NNFX_Parity_Dump.mq5`, `parity_check.py`); pipeline de datos MT5 ↔ Dukascopy (`pipeline/`); el "wick anormal" del validador de datos es un bug del validador.

## 2. `C:\Users\Jorge JB\nnfx_backtest` (11/05/2026) — 5 sistemas vs FTMO, todo OOS
| Sistema | OOS PF | Mean R | Riesgo óptimo | EV/challenge ∞ | EV 6 meses |
|---|---|---|---|---|---|
| NNFX-FX (WF) | 1,09 | +0,037 | 1,5 % | +2.203 $ | −135 $ |
| Donchian 25 activos | 1,05 | +0,034 | 1,0 % | +1.797 $* (inflado por BTC) | +162 $ |
| MR índices (Connors) | 1,11 | +0,030 | 1,5 % | +141 $ | negativo |
| MR acciones S&P100 | 0,95 | −0,009 | — | — | — |
| NNFX + MR índices | — | +0,036 | 1,5 % | +2.608 $ | +162 $ |
| Asian breakout FX H1 | 1,02 | +0,007 | 0,5 % | +2.902 $ | +2.784 $ (t-stat 0,47, IS PF 0,97 → no fiable) |

**Conclusiones clave (siguen vigentes):**
- `ftmo_calc.py`: Monte Carlo trade a trade con DD total, diario, días mínimos. Validado (<3 pp de error). **Regla: si EV < +1.000 $ por challenge, no comprar.**
- Sin límite de tiempo, FTMO multiplica ×6,8 el pass rate de sistemas lentos; pero con "paciencia humana" (6 meses) los sistemas con +0,04 R son EV-negativos.
- Umbral de viabilidad OOS: **mean R ≥ +0,10 (cómodo +0,15), PF ≥ 1,20 (cómodo 1,35), ≥ 10–20 trades/mes**. El ORB actual (+0,21 R, PF 1,30, ~19/mes) es el primer sistema que lo cumple.
- El DD total del 10 % mata más challenges que el diario del 5 % (<11 % de los fallos son por diario).

## 3. `C:\Users\Jorge JB\PropFirmEA` (15–21/05/2026) — EAs sin validar
- PropFirmNNFX (EMA50 + ADX + MACD, 28 pares, RR 2:1) y PropFirmSqueeze (squeeze BB/Keltner H4): diseños teóricos con protocolo de validación, sin resultados.
- NNFX_Pure: backtest 2024–2025 **PF 0,69, DD 79,9 %** → bugs corregidos en v1.01, no apto para prop firms.
- NNFX_Darwinex: EA para cuenta Darwinex/Darwinex Zero de 500 $ (DD 5 %/10 %, cierre de fin de semana, objetivo D-Score ≥ 75 para DarwinIA). Idea alternativa de financiación no explorada.

## 4. `Documents\Claude\Projects\PropFirm Challenge EA` (mayo–junio 2026) — PropFirmSniper
- Reversión a la media con BB, WR ~90 %, RR negativo 1:10 → **EV por trade negativo** (OOS GBPUSD: −0,18 R en 1.292 trades). Tesis "escopeta": muchas cuentas, alguna pasa.
- Evolución: v1.20 → v1.30 (sets FTMO 2-Step, EURUSD H1, riesgo 2,75 %) → **v1.51** (modo "funded harvest", kill-switch por WR, filtro de volatilidad) → versión H4 (13/06/2026).
- Resultados: GBPUSD H1 preset 5 %/10 % → 47 % pass OOS; FTMO 10 %/10 %/5 % → ~17 %. Con fees FTMO (540 $) el WR de break-even sube a ~91 %; con fees baratas (≤0,3 % de la cuenta) baja a ~80 %. Con relleno realista, OOS de AUDUSD/EURUSD da R negativo.
- Protocolo forward test (FORWARD_TEST.md): 8–10 demos escalonadas ≥ 2 semanas, ruta H4 (rápida, arriesgada) o D1 (lenta). Firmas evaluadas: The5ers, Maven (demo). Incluye agentes .claude (ea-performance-reviewer, journal-reconciler, monthly-closer, prop-firm-researcher, statement-auditor).
- Veredicto (sept. 2026): cosecha de asimetría de payouts, no edge de trading → descartado para vivir de retiros.

## Qué reaprovechar para ORB_US100
1. `ftmo_calc.py` / Monte Carlo del ciclo de vida para evaluar cada cambio del ORB antes de comprar.
2. Criterios de validación: WF 70/30, MC 5.000 sims, PF p5, DD p95, sensibilidad robusta, edge que no dependa del top 5 % de trades.
3. Convención de magic numbers por EA (110xxx Turtle, 130xxx Donchian, 140xxx NNFX, 261001 ORB) si se combinan EAs en la misma cuenta.
4. Posible diversificación futura: NNFX_Clasico_v2 (EURAUD/USDJPY, D1, poco correlacionado con un ORB intradía del Nasdaq) — solo tras revalidar.
