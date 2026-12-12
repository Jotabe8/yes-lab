import numpy as np
import pandas as pd

from metodo import rapido as rp
from metodo.sim_ftmo import simulador as sm

RUTA = "metodo/v9/datos/US100_2019_m1.npz"


def _datos():
    f, x = rp.cargar(RUTA)
    return f, x, rp.atr_sesion(x)


def test_paridad_r_con_rapido_y_mae_coherente():
    f, x, atr = _datos()
    d = sm.dias_orb_us100(f, x, atr)
    ref = rp.orb_r_python(x, atr, np.zeros(len(x), np.int8))
    ref = ref[np.isfinite(ref)]
    assert len(d) == len(ref)
    assert np.abs(d["r"].to_numpy() - ref).max() < 1e-9
    assert (d["mae"] <= 1e-12).all()
    assert (d["r"] >= d["mae"] - 1e-9).all()


def _serie(n=800, media=0.0, mae_extra=0.0, semilla=1):
    rng = np.random.default_rng(semilla)
    r = rng.choice([-1.0, 1.0], n) + media
    mae = np.minimum(r, 0) - mae_extra
    return pd.DataFrame({"fecha": pd.bdate_range("2020-01-01", periods=n), "r": r, "mae": mae, "coste": 0.0})


def test_sin_ventaja_no_da_ev_positivo():
    d = _serie(media=-0.25)
    res = sm.cuenta_2step(d, riesgo=0.01, n=300)
    assert res["ev_cuota"] <= 0


def test_mas_riesgo_intradia_baja_p_pasar():
    base = sm.cuenta_2step(_serie(media=0.3), riesgo=0.02, n=400)
    peor = sm.cuenta_2step(_serie(media=0.3, mae_extra=2.0), riesgo=0.02, n=400)
    assert peor["p_pasar"] < base["p_pasar"]
