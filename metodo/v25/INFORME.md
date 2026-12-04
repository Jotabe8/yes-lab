# v25 — Las dos candidatas a cesta de la vigía (04-12-2026): DESCARTADAS las dos

Preregistro `PREREGISTRO.md` (commit anterior a cualquier resultado). Código `b1_letf.py`, `b2_w_dolar.py`; salidas
`b1_salida.txt`, `b2_salida.txt`. Camino de cesta preregistrada (`metodo/cesta.py`), `embudo()` entero, origen
"publicada", n_pruebas 2. Ningún EA ni cuenta tocados.

## Antes de mirar datos: lo que dicen los papers

- arXiv 2608.03703 (Zhao, "Preying on Leveraged ETFs") es un estudio de los ETF apalancados de acción única de Corea
  (SK Hynix, Samsung) lanzados el 27-05-2026. No trae estrategia ni pb por operación. Dice que en EE. UU. el efecto de
  los índices es "modesto" (rebalanceo/volumen 1-2 órdenes de magnitud menor) y que NVDA/AMD no cargan. La ficha de
  la vigía, escrita sin poder abrir arXiv, le atribuía un efecto en QQQ/SPY que el paper no muestra.
- arXiv 2611.25762 y SSRN 7388124 no aparecen en buscadores ni se pudieron abrir: no se puede verificar que existan.
  El mecanismo de b2 sí está publicado (Krohn, Mueller y Whelan, J. Finance 2024).

## b1 — Rebalanceo de ETF apalancados (US100, US500, Dukascopy 2011-2026)

| Miembro | Ops | Bruto R | Coste R | Neto R (t) | Fuera 2023-26 |
| --- | --- | --- | --- | --- | --- |
| Momentum 15:31-15:59 US100, días de flujo | 1.181 | −0,011 | 0,087 | −0,099 (−3,4) | −0,158 |
| Momentum US500 | 1.140 | −0,009 | 0,096 | −0,105 (−3,1) | −0,122 |
| Reversión día siguiente US100 | 1.168 | +0,028 | 0,025 | +0,003 (0,1) | +0,058 |
| Reversión US500 | 1.129 | +0,021 | 0,028 | −0,007 (−0,2) | +0,060 |
| **Cesta** | 4.618 | +0,007 | 0,059 | −0,056 (t sem. −2,5) | −0,041 |

La implicación del mecanismo sale AL REVÉS: en días de rebalanceo grande el momentum de la última media hora es
−0,010 R (t −0,5) y en el resto +0,043 R (t 3,1; bruto, no paga su coste de 0,09 R); diferencia t −2,0. Bruto 0,1× el
coste, no supera el placebo, 3/15 años positivos. **Descartada**; familia "flujo de ETF apalancados en índices US"
cerrada. Coincide con el paper (en EE. UU. el flujo es pequeño frente a la liquidez de los índices) y con el momentum
de cierre del 25-10.

## b2 — W del dólar en los fixings (EURUSD, GBPUSD, USDJPY, oro; Dukascopy 2018-2026)

| Pata | Bruto pb (t) | Neto R (t) | Fuera 2023-26 | Misma pata 3 h más tarde |
| --- | --- | --- | --- | --- |
| Comprar dólar antes de Tokio | +0,18 (1,1) | −0,064 (−10,7) | −0,075 | −0,00 pb |
| Vender dólar después de Tokio | +0,78 (4,0) | −0,027 (−4,3) | −0,036 | −0,15 pb |
| Comprar dólar antes del BCE | +0,40 (2,0) | −0,034 (−4,5) | −0,044 | +0,02 pb |
| Comprar dólar antes de Londres | +0,22 (0,7) | −0,040 (−3,8) | −0,050 | +0,15 pb |
| Vender dólar después de Londres | −0,21 (−1,0) | −0,060 (−7,8) | −0,054 | −0,06 pb |
| **Cesta** | +0,27 pb | −0,040 R (t sem. −5,3) | −0,051 | −0,01 pb |

El patrón existe (supera al placebo; fix − horas desplazadas t 2,1; la pata "después de Tokio" +0,8 pb con t 4) pero
es diminuto: 0,3 pb de media frente a ~1,5-2 pb de horquilla + comisión FTMO. Bruto 0,3× el coste, 0/9 años
positivos netos, ni una pata ni un mercado neto positivo salvo USDJPY después de Tokio (+0,003 R). **Descartada**;
la familia "fixes de divisa" (cerrada en v9-B) queda cerrada también en las patas previas al fix.

## Lectura

Las dos ideas tienen un mecanismo real en otro sitio (Corea; el dólar antes de 2014), pero en lo que podemos operar
en una prop (US100/US500 y FX/oro en CFD) el tamaño queda muy por debajo del coste. La cesta no rescata nada porque
ningún miembro tiene bruto cerca del coste. Sigue vigente: no más rondas; ejecución (B 14-12, C ≤ 21-12, demo DZ).
Para la vigía: una ficha que no ha podido leer el paper no debe pasar como candidata (b1 se apoyaba en un efecto que el
paper no muestra).
