# Archivo de sistemas descartados (23/10/2026)

Nada se ha borrado: solo se ha movido a carpetas `_Archivo` para que no estorbe. Para recuperar algo, muévelo de vuelta.

| Qué | Dónde está ahora | Por qué se descarta |
|---|---|---|
| PropFirmSniper / _H4 (EA) | MT5 `MQL5\Experts\_Archivo` y `Projects\_Archivo\PropFirm Challenge EA` | EV negativo por diseño (lo dice su README) |
| NNFX: Clasico_v2, EMA_ADX_Runner_H4, FTMO_H3_Portfolio, FTMO_NNFX_Fisher, FTMO_Turtle_S2, PlanB_EA, AUDNZD_* , PropFirmNNFX, NNFX_Pure, NNFX_Darwinex | MT5 `MQL5\Experts\_Archivo` y `PropFirmEA\_Archivo` | PF fuera de muestra 1,05–1,09 |
| Asian breakout / fade, Donchian, Mean Reversion índices/acciones, cartera combinada | `nnfx_backtest\_Archivo` | Asian PF 1,02; Donchian PF 0,86–0,92; MR índices +0,03 R/op |
| VWAP Mean Reversion US100 (MT5 y NinjaTrader) | MT5 `MQL5\Experts\_Archivo` y `Prop Firm Challenges\_Archivo` | Backtest MT5 2024–26: PF 0,88 en 376 ops |
| PullbackTrend EA | Sigue en Google Drive (`pullback trend ea`) | Reconstruido en Python (cartera\pb.py): PF 0,86–1,21 en 10 variantes; el PF 2,03 del informe no es reproducible |

Se mantiene activo: ORB US100 (todas sus versiones), herramientas de nnfx_backtest (monte_carlo, walk_forward, ftmo_calc), datos.
La copia de VWAPMeanReversionNQ.cs dentro de NinjaTrader 8 no se ha tocado (moverla fuerza recompilar NinjaTrader).
