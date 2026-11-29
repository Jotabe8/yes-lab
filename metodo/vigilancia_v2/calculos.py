"""Cálculos de REGLA_PARADA_V2.md. Uso: python metodo/vigilancia_v2/calculos.py"""
import glob, numpy as np, pandas as pd
df = pd.concat([pd.read_csv(f) for f in glob.glob("metodo/v13/datos/*.csv")]); df["fecha"] = pd.to_datetime(df.fecha)
C = {"GER40": 0.0051, "UK100": 0.0079, "JP225": 0.0155, "XAUUSD": 0.0099}
df = df[df.sim.isin(C) & df.lado.notna() & (df.rrango >= 1.5) & (df.fecha >= "2012-03-01")].sort_values("fecha")
r = (df.r - df.sim.map(C) / 100 * df.px / df.dist).values
print(f"n {len(r)}, media {r.mean():+.3f} R, σ {r.std():.2f}")
rng = np.random.default_rng(7)
for N in (58, 116, 232):
    for mu in (0.0, 0.10, 0.22):
        rr = r - r.mean() + mu
        st = rng.integers(0, len(rr) - 20, (5000, N // 20 + 1))
        c = np.cumsum(rr[(st[:, :, None] + np.arange(20)).reshape(5000, -1)[:, :N]], 1)
        mn = c.min(1)
        print(N, mu, " ".join(f"P(≤{k}) {np.mean(mn <= k):.2f}" for k in (-10, -15, -20)))
