# v24: reversión de varios días adaptada a props de futuros (cierre 16:45 y vuelta a entrar a las 18:00).
# Reglas, costes y puertas fijados antes en PREREGISTRO.md. Uso: python -m metodo.v24_futuros.prueba (desde yes-lab).
import os, sys, numpy as np, pandas as pd
from metodo.embudo import t_agrupado, t_requerido
from metodo.hipotesis import monotonia, posterior

RAIZ = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.dirname(os.path.dirname(RAIZ))
FUT = os.path.join(LAB, 'darwinex/reversion_dz/futuros')
COSTE = {'ES': 0.55, 'NQ': 1.0, 'YM': 4.0, 'RTY': 3.1}      # puntos por ida y vuelta diaria (1,5 $ + 1 tick, micros)
PV = {'ES': 5.0, 'NQ': 2.0, 'YM': 0.5, 'RTY': 5.0}         # $ por punto del micro
DECIDEN = ['ES', 'NQ', 'YM']; N_PRUEBAS = 6; TREQ = t_requerido(N_PRUEBAS)


def carga(m):
    d = pd.read_csv(f'{FUT}/{m}.csv', parse_dates=['Date']).set_index('Date').dropna()
    d = d[(d.High > d.Low) & (d.Close > 0) & (d.High >= d[['Open', 'Close']].max(axis=1)) & (d.Low <= d[['Open', 'Close']].min(axis=1))]
    tr = pd.concat([d.High - d.Low, (d.High - d.Close.shift()).abs(), (d.Low - d.Close.shift()).abs()], axis=1).max(axis=1)
    d['ATR'] = tr.rolling(20).mean()
    return d.dropna()


def dias_de(O, H, L, C, i, k_max, stop, salida_regla=True):
    """Recorre los días en posición desde i+1. Devuelve lista de (idx, pnl_pts, peor_pts, entrado) y el último índice."""
    n = len(C); s = O[i + 1] - stop if stop else -np.inf; out = []; j = i + 1
    while j < n:
        if O[j] <= s:                      # abre bajo el stop: no se vuelve a entrar a las 18:00
            out.append((j, 0.0, 0.0, False)); break
        if L[j] <= s:
            out.append((j, s - O[j], s - O[j], True)); break
        out.append((j, C[j] - O[j], L[j] - O[j], True))
        if (salida_regla and C[j] > H[j - 1]) or (j - i) >= k_max: break
        j += 1
    return out, j


def opera(d, m, variante, ibs=0.2):
    O, H, L, C, A = (d[c].values for c in ('Open', 'High', 'Low', 'Close', 'ATR')); idx = d.index
    IBS = (C - L) / (H - L); ops = []; dias = []; i = 1; n = len(C)
    while i < n - 1:
        if not (IBS[i] < ibs and C[i] < C[i - 1]): i += 1; continue
        if variante == 'seguido':          # referencia DZ: entra 18:00, sale al cierre del día de salida, sin cierres diarios
            j = i + 1
            while j < n - 1 and (j - i) < 5 and not C[j] > H[j - 1]: j += 1
            ops.append(dict(fecha=idx[i], m=m, r_bruto=(C[j] - O[i + 1]) / A[i], coste_r=COSTE[m] / A[i], dias=j - i)); i = j + 1; continue
        stop = A[i] if variante == 'B' else 0.0
        dd, j = dias_de(O, H, L, C, i, 5, stop)
        ent = sum(e for *_, e in dd)
        ops.append(dict(fecha=idx[i], m=m, r_bruto=sum(p for _, p, _, _ in dd) / A[i], coste_r=ent * COSTE[m] / A[i], dias=ent))
        for jj, p, w, e in dd:
            if e: dias.append(dict(d=idx[jj], m=m, pts=p, peor=w, atr=A[i], coste=COSTE[m]))
        i = j + 1
    return pd.DataFrame(ops), pd.DataFrame(dias)


def placebo(d, m, o, rng, reps=200):
    """Exposición igualada: mismas duraciones (días entrados) desde días al azar, mismo cierre diario y stop."""
    O, H, L, C, A = (d[c].values for c in ('Open', 'High', 'Low', 'Close', 'ATR')); n = len(C); k = o.dias.values.clip(1)
    res = []
    for _ in range(reps):
        e = rng.integers(1, n - 7, len(k)); tot = 0.0
        for i, kk in zip(e, k):
            dd, _ = dias_de(O, H, L, C, i, kk, A[i], salida_regla=False)
            tot += sum(p for _, p, _, _ in dd) / A[i]
        res.append(tot / len(k))
    return np.array(res)


net = lambda o, x=1: (o.r_bruto - x * o.coste_r).values
sem = lambda o: pd.to_datetime(o.fecha).dt.to_period('W').astype(str).values
tg = lambda o, x=1: t_agrupado(net(o, x), sem(o))

if __name__ == '__main__':
    rng = np.random.default_rng(24)
    D = {m: carga(m) for m in COSTE}
    aj = {m: D[m].loc['2003':'2022'] for m in COSTE}
    print(f'n_pruebas {N_PRUEBAS} → t requerido {TREQ:.2f}; datos hasta {min(D[m].index[-1] for m in DECIDEN).date()}')

    print('\n=== P1 (2003-2022), B = cierre diario + stop 1 ATR ===')
    R = {v: {m: opera(aj[m], m, v)[0] for m in COSTE} for v in ('seguido', 'A', 'B')}
    plac = np.zeros(200); pos = 0
    for m in COSTE:
        o = R['B'][m]; p = placebo(aj[m], m, o, rng) if m in DECIDEN else np.zeros(200)
        if m in DECIDEN: plac += p * len(o); pos += o.r_bruto.mean() > 0
        print(f'{m}{"" if m in DECIDEN else " (informativo)"}: n={len(o)} ({len(o)/20:.0f}/año) días/op {o.dias.mean():.1f} | seguido {R["seguido"][m].r_bruto.mean():+.3f} '
              f'| A {R["A"][m].r_bruto.mean():+.3f} | B bruto {o.r_bruto.mean():+.3f} coste {o.coste_r.mean():.3f} neto {net(o).mean():+.3f} '
              f'| placebo media {p.mean():+.3f} p95 {np.percentile(p, 95):+.3f}')
    b = pd.concat([R['B'][m] for m in DECIDEN]); plac /= len(b)
    sg = pd.concat([R['seguido'][m] for m in DECIDEN]); a = pd.concat([R['A'][m] for m in DECIDEN])
    print(f'B agregado: n={len(b)} bruto {b.r_bruto.mean():+.3f} R, coste {b.coste_r.mean():.3f} (×{b.r_bruto.mean()/b.coste_r.mean():.1f}), '
          f'placebo media {plac.mean():+.3f} p95 {np.percentile(plac, 95):+.3f}, mercados > 0: {pos}/3')
    # Mecanismo (a): sesión siguiente según quintil de IBS (todos los días); (b) A frente a seguido
    xs, rs, gs = [], [], []
    for m in DECIDEN:
        d = aj[m]; ibs = ((d.Close - d.Low) / (d.High - d.Low)).values
        nxt = ((d.Close - d.Open).shift(-1) / d.ATR).values
        ok = np.isfinite(nxt); xs.append(ibs[ok]); rs.append(nxt[ok]); gs.append(d.index[ok].to_period('W').astype(str))
    mo = monotonia(np.concatenate(xs), np.concatenate(rs), grupos=np.concatenate(gs), creciente=False, reps=500)
    print(f'(a) sesión siguiente por quintil de IBS (bajo → alto): {mo["medias"]} | J {mo["J"]:+.4f} p {mo["p"]:.3f} → monótona: {mo["monotono"]}')
    q1 = np.concatenate(rs)[np.concatenate(xs) < np.quantile(np.concatenate(xs), 0.2)]
    q5 = np.concatenate(rs)[np.concatenate(xs) >= np.quantile(np.concatenate(xs), 0.8)]
    t_q = (q1.mean() - q5.mean()) / np.sqrt(q1.var(ddof=1) / len(q1) + q5.var(ddof=1) / len(q5))
    ratio = a.r_bruto.mean() / sg.r_bruto.mean()
    print(f'    quintil bajo − alto: {q1.mean()-q5.mean():+.4f} R, t {t_q:.2f}')
    print(f'(b) A (cierre diario, sin stop) {a.r_bruto.mean():+.3f} R vs seguido {sg.r_bruto.mean():+.3f} R → conserva {ratio*100:.0f} % (umbral 80 %)')
    p1 = (b.r_bruto.mean() >= 3 * b.coste_r.mean() and b.r_bruto.mean() > np.percentile(plac, 95) and pos >= 2
          and (t_q >= 2 or ratio >= 0.8))
    print('P1', 'PASA' if p1 else 'NO PASA')

    print('\n=== P2 (2003-2022) ===')
    an = pd.Series(net(b)).groupby(pd.to_datetime(b.fecha).dt.year.values).sum()
    print(f'neto {net(b).mean():+.3f} R t(semana) {tg(b):.2f} | coste ×2 {net(b, 2).mean():+.3f} R | años > 0 {(an > 0).sum()}/{len(an)}')
    print('   ', ' '.join(f'{y}:{v:+.1f}' for y, v in an.items()))
    p2 = tg(b) >= 2 and net(b, 2).mean() > 0 and (an > 0).mean() >= 0.6
    print('P2', 'PASA' if p2 else 'NO PASA')

    print('\n=== P3 (2023-fin; la señal ya se vio en DZ, la adaptación no) ===')
    o3 = pd.concat([opera(D[m].loc['2023':], m, 'B')[0] for m in DECIDEN])
    for m in DECIDEN: x = o3[o3.m == m]; print(f'{m}: n={len(x)} neto {net(x).mean():+.3f}')
    ot = pd.concat([opera(D[m].loc['2003':], m, 'B')[0] for m in DECIDEN])
    print(f'2023-fin: n={len(o3)} neto {net(o3).mean():+.3f} R t(semana) {tg(o3):.2f}')
    pst = posterior(tg(ot), 'publicada')
    print(f'Total 2003-fin: neto {net(ot).mean():+.3f} R t(semana) {tg(ot):.2f} vs requerido {TREQ:.2f}; posterior "publicada" {pst*100:.0f} %')
    p3 = net(o3).mean() > 0 and tg(o3) >= 1 and tg(ot) >= TREQ and pst >= 0.8
    print('P3', 'PASA' if p3 else 'NO PASA')
    ot.to_csv(os.path.join(RAIZ, 'ops_B.csv'), index=False)
    dias = pd.concat([opera(D[m].loc['2003':], m, 'B')[1] for m in DECIDEN]); dias.to_csv(os.path.join(RAIZ, 'dias_B.csv'), index=False)
