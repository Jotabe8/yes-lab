# Ideas con fundamento previo para nuevos EAs — investigación (24/10/2026)
Criterio: efecto documentado en literatura revisada por pares, operable con CFDs de FTMO, distinto del ORB, validado UNA sola vez con la regla del artículo (sin optimizar).

## Probado hoy con datos propios
| Efecto | Fuente | Prueba | Resultado | Veredicto |
|---|---|---|---|---|
| Momentum de cierre (última media hora sigue al resto del día) | Gao, Han, Li, Zhou (JFE 2018); Baltussen, Da, Lammers, Martens (JFE 2021, 60+ futuros 1974-2020, causa: cobertura gamma) | closing_mom.py | US100 2018-26 neto +0,19 pb/día (t=0,2), 2024-26 −2,6 pb (t=−2,5); GER40 neto +0,90 pb (t=1,6), apagándose; oro −1,78 pb | DESCARTADO en CFD |
| Cambio de mes (penúltimo día → 3er día) | Xu & McConnell (2008); Carchano & Pardo (2011) | tom.py, D1 FTMO | US500 +0,085 %/op (t=0,4), US30 +0,10 %, US100 +0,20 %, UK100 0,00 %: todos PEORES que 4 días cualesquiera | DESCARTADO |

## Descartado por la propia literatura (no hace falta probarlo)
- Overnight drift (2-3 a.m. ET, Boyarchenko-Larsen-Whelan): la Fed de NY informa que desde 2021 promedia ~0.
- Pre-FOMC drift (Lucca & Moench 2015): desaparece tras 2015 (Kurov, Wolfe, Gilbert 2021). Además solo 8 eventos/año.

## Lo que sigue en pie
1. **Trend following / time-series momentum multiactivo** (Moskowitz-Ooi-Pedersen JFE 2012; Hurst-Ooi-Pedersen, un siglo de datos; Babu et al., 82 activos nuevos fuera de muestra). El efecto con más evidencia fuera de muestra de toda la literatura. Pegas: lento (señales semanales/mensuales), Sharpe moderado, y FTMO obliga a cerrar antes del fin de semana en la cuenta fondeada Standard (solo Swing, vía 2-Step, lo permite). Variante compatible: cerrar el viernes y reabrir el lunes.
2. **Momentum intradía en Bitcoin** (Shen, Urquhart, Wang, Financial Review 2022). Evidencia de un solo artículo; spreads de cripto en FTMO altos. Secundario.
