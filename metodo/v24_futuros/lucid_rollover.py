# v24 bis (pregunta de Jorge, 04-12): la versión SIN stop (A) en LucidFlex 50K comprando cuenta nueva cada vez que se
# pierde. A no era la candidata del preregistro: esto es P4 informativo sobre la ventaja ya validada en DZ, no una
# prueba nueva de la señal. Motor de reglas = informes/lucid_mnq/lucid_sim.py (objetivo 3.000 $, MLL 2.000 $ EOD que
# se bloquea en +100 $, consistencia 40 % en el reto, retiros 5 días >= 150 $, 50 % hasta 2.000 $, mín. 500, 90 %,
# 5 retiros → cuenta terminada y se compra otra). La MLL se comprueba también con el peor punto del día.
import os, numpy as np, pandas as pd
from metodo.v24_futuros.prueba import carga, opera, COSTE, PV, DECIDEN, net, tg
from metodo.embudo import t_requerido
RAIZ = os.path.dirname(os.path.abspath(__file__)); EUR = 1.12; DAYS = 252; BLOCK = 20; COM = 1.5
N_PRUEBAS = 7; K = t_requerido(N_PRUEBAS) - 1.645


def serie(riesgo, desde='2018', coste_x=1.0, ajuste_r=0.0):
    """P&L diario en $ con micros enteros: q = redondeo(riesgo / (ATR × $/punto)); sin operar si q = 0.
    ajuste_r: R que se resta a cada operación (repartida entre sus días) para el recorte y el control."""
    filas = []
    for m in DECIDEN:
        d = carga(m).loc[desde:]; o, dd = opera(d, m, 'A')
        dd = dd.copy(); dd['q'] = np.floor(riesgo / (dd.atr * PV[m]) + 0.5)
        dias_op = o.dias.mean()
        dd['pnl'] = dd.q * ((dd.pts - ajuste_r * dd.atr / dias_op) * PV[m] - coste_x * COSTE[m] * PV[m])
        dd['peor'] = dd.q * (np.minimum(dd.peor, 0) * PV[m]) - dd.q * coste_x * COM
        filas.append(dd[['d', 'pnl', 'peor', 'q']])
    x = pd.concat(filas).groupby('d').sum()
    cal = pd.bdate_range(x.index.min(), x.index.max())
    return x.reindex(cal).fillna(0.0)


def simula(x, fee=89.0, N=10000, seed=7):
    P, W = x.pnl.values, x.peor.values; rng = np.random.default_rng(seed)
    st = rng.integers(0, len(P) - BLOCK, (N, DAYS // BLOCK + 1)); I = (st[:, :, None] + np.arange(BLOCK)).reshape(N, -1)[:, :DAYS]
    bal = np.zeros(N); hi = np.zeros(N); fl = np.full(N, -2000.); fund = np.zeros(N, bool); best = np.zeros(N)
    qd = np.zeros(N); cyc = np.zeros(N); npa = np.zeros(N); cash = np.zeros((N, 12)); cash[:, 0] -= fee / EUR
    compradas = np.ones(N); perdidas = np.zeros(N); npay = np.zeros(N); pasa = np.zeros(N)
    for t in range(DAYS):
        m = min(t * 12 // DAYS, 11); pnl = P[I[:, t]]; peor = W[I[:, t]]
        fail = (bal + peor <= fl) | (bal + pnl <= fl)
        bal = bal + pnl; hi = np.maximum(hi, bal); fl = np.maximum(fl, np.minimum(hi - 2000, 100))
        best = np.where(~fund, np.maximum(best, pnl), best)
        ok = ~fund & ~fail & (bal >= 3000) & (best <= 0.40 * bal)
        qd = np.where(fund & (pnl >= 150), qd + 1, qd); cyc = np.where(fund, cyc + pnl, cyc)
        amt = np.minimum(2000, 0.5 * np.maximum(bal, 0)); can = fund & ~fail & (qd >= 5) & (cyc > 0) & (amt >= 500)
        cash[:, m] += np.where(can, amt * 0.9 / EUR, 0); npay += can; npa += can
        bal = np.where(can, bal - amt, bal); fl = np.where(can, np.maximum(fl, 100), fl); qd = np.where(can, 0, qd); cyc = np.where(can, 0, cyc)
        termina = fund & (npa >= 5); perdidas += fail; fail = fail | termina; pasa += ok
        cash[:, m] -= np.where(fail, fee / EUR, 0); compradas += fail
        fund = np.where(fail, False, np.where(ok, True, fund)); z = fail | ok
        bal = np.where(z, 0, bal); hi = np.where(z, 0, hi); fl = np.where(z, -2000, fl); best = np.where(z, 0, best)
        qd = np.where(z, 0, qd); cyc = np.where(z, 0, cyc); npa = np.where(fail, 0, npa)
    n = cash.sum(1); cum = np.cumsum(cash, 1)
    return dict(media=n.mean(), mediana=np.median(n), p_neg=(n < 0).mean() * 100, caja_p10=np.percentile(cum.min(1), 10),
                cuentas=compradas.mean(), perdidas=perdidas.mean(), aprobadas=pasa.mean(), retiros=npay.mean(),
                perdidas_por_retiro=perdidas.sum() / max(npay.sum(), 1))


if __name__ == '__main__':
    pd.set_option('display.width', 250); pd.set_option('display.float_format', lambda v: f'{v:,.2f}')
    ops = pd.concat([opera(carga(m).loc['2003':], m, 'A')[0] for m in DECIDEN])
    se = net(ops).mean() / tg(ops)   # error estándar agrupado por semana
    print(f'A 2003-fin (ES+NQ+YM, micros): n={len(ops)} neto {net(ops).mean():+.3f} R t(semana) {tg(ops):.2f}; '
          f'2018-fin {net(ops[ops.fecha >= "2018"]).mean():+.3f}; recorte {K:.2f} × e.e. = {K*se:.3f} R por op')
    filas = []
    for r in (150, 200, 300, 400):
        for esc, kw in (('real', {}), ('costes ×2', dict(coste_x=2)), ('recortada', dict(ajuste_r=K * se)),
                        ('control media 0', dict(ajuste_r=net(ops[ops.fecha >= '2018']).mean()))):
            x = serie(r, **kw); o = simula(x); o.update(riesgo_atr=r, esc=esc, micros_medios=x.q[x.q > 0].mean()); filas.append(o)
    D = pd.DataFrame(filas).set_index(['riesgo_atr', 'esc']); print(D.to_string())
    D.to_csv(os.path.join(RAIZ, 'lucid_rollover.csv'))
    c = pd.concat([serie(300)['pnl'].rename('rev'),
                   pd.read_csv(os.path.join(RAIZ, '../../informes/lucid_mnq/ref_combinada.csv'), parse_dates=['d']).set_index('d').Rf_reto.rename('orb')], axis=1).dropna()
    print(f'corr diaria con ORB MNQ (2018-26): {c.corr().iloc[0, 1]:+.3f}')
