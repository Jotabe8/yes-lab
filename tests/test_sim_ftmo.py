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


def test_noticias_quitan_ganancia_solo_cerca_del_evento():
    d = pd.DataFrame({"fecha": ["2024-01-02", "2024-01-03"], "r": [2.0, 2.0], "mae": [-0.5, -0.5], "coste": 0.0,
                      "k_ent": [160, 160], "k_sal": [535, 535]})
    ev = pd.DataFrame({"fecha": ["2024-01-02"], "hora": ["09:41"]})   # minuto 161 = a 1 min de la entrada
    out = sm.aplicar_noticias(d, ev)
    assert out["r"].tolist() == [0.0, 2.0] and out["noticia"].tolist() == [True, False]


def test_hueco_sin_operar():
    d = pd.DataFrame({"fecha": ["2024-01-02", "2024-01-05", "2024-03-01"]})
    assert sm.max_dias_sin_operar(d) == 56


def test_preregistro_exige_secciones_y_dos_predicciones(tmp_path):
    from metodo.sim_ftmo import preregistro as pr
    ok = ("## Origen\npublicada\n\n## Mecanismo\nAlguien pierde.\n\n## Predicciones\n- a\n- b\n\n"
          "## Variantes\n3\n\n## Criterio de descarte\nt < 2\n")
    f = tmp_path / "ok.md"; f.write_text(ok)
    ficha, fallos = pr.comprobar(f)
    assert not fallos and ficha["n_variantes"] == 3 and ficha["origen"] == "publicada"
    mal = tmp_path / "mal.md"; mal.write_text(ok.replace("- b\n", "").replace("publicada", "gurú"))
    assert len(pr.comprobar(mal)[1]) == 2


def test_walk_forward_elige_con_el_pasado():
    rng = np.random.default_rng(0)
    f = pd.bdate_range("2015-01-01", "2023-12-31")
    bueno = pd.DataFrame({"fecha": f, "r_bruto": rng.normal(0.3, 1, len(f)), "coste_r": 0.0})
    malo = pd.DataFrame({"fecha": f, "r_bruto": rng.normal(-0.3, 1, len(f)), "coste_r": 0.0})
    from metodo.sim_ftmo import walk_forward as wf
    w = wf.walk_forward({"bueno": bueno, "malo": malo})
    assert w["pasa"] and (w["tabla"]["variante"] == "bueno").all()
    w2 = wf.walk_forward({"malo": malo})
    assert not w2["pasa"]


def test_ejecutor_descarta_sin_preregistro_valido(tmp_path):
    from metodo.sim_ftmo import ejecutor
    f = tmp_path / "vacio.md"; f.write_text("## Origen\npropia\n")
    ops = pd.DataFrame({"fecha": pd.bdate_range("2020-01-01", periods=50), "r_bruto": 0.1, "coste_r": 0.0})
    v = ejecutor.correr(f, ops, corte_oos="2022-01-01")
    assert not v.pasa and v.motivos[0][0] == "preregistro"


def test_p5_genera_ops_python_con_hora_de_salida():
    from metodo.sim_ftmo import p5
    o = p5.ops_python(desde="2025-01-01")
    assert {"hora", "lado", "r"} <= set(o.columns) and (o["lado"].abs() == 1).all() and len(o) > 5


def _dia(precios):
    """Matriz de un día: cada minuto con open=high=low=close = precio, desde el minuto de entrada (160)."""
    d = np.full((600, 5), np.nan)
    for k, p in precios.items():
        d[k, :4] = p
    return d


def test_trailing_del_ea_sale_a_1R_del_maximo_y_el_simple_no():
    ent, dist = 100.0, 1.0
    ruta = {160: 100.0}
    for i, p in enumerate([101, 102, 103, 104, 105, 106], start=161):   # sube hasta +6 R
        ruta[i] = p
    for i, p in enumerate([105.5, 104.9], start=167):                      # cae: stop del trailing en 105 (máx 106 − 1 R)
        ruta[i] = p
    ruta[535] = 100.0
    d = _dia(ruta)
    r_ea, mae_ea, k_ea = sm._recorre(d, 1.0, ent, dist, 535, True)
    assert abs(r_ea - 4.9) < 1e-9 and k_ea == 168 and mae_ea == 0.0
    r_simple, _, k_s = sm._recorre(d, 1.0, ent, dist, 535, False)
    assert k_s == 535 and abs(r_simple) < 1e-9


def test_cierre_fomc_sale_a_las_1359():
    d = _dia({160: 100.0, 300: 101.0, sm.K_FOMC: 101.5, 535: 99.0})
    r, _, k = sm._recorre(d, 1.0, 100.0, 5.0, sm.K_FOMC, True)
    assert k == sm.K_FOMC and abs(r - 0.3) < 1e-9


def test_p5_por_dia_pasa_con_el_propio_python_y_falla_si_cambia_el_lado(tmp_path):
    from metodo.sim_ftmo import p5
    o = p5.ops_python(desde="2025-01-01")
    h = o["hora"] + pd.Timedelta("7h")
    csv = pd.DataFrame({"Fecha": h.dt.strftime("%Y-%m-%d"), "Hora": h.dt.strftime("%H:%M"),
                        "Lado": o["lado"].map({1: "LONG", -1: "SHORT"}), "R": o["r"]})
    f = tmp_path / "ok.csv"; csv.to_csv(f, sep=";", index=False)
    assert p5.p5_por_dia(str(f))["pasa"]
    csv["Lado"] = csv["Lado"].map({"LONG": "SHORT", "SHORT": "LONG"})
    g = tmp_path / "mal.csv"; csv.to_csv(g, sep=";", index=False)
    assert not p5.p5_por_dia(str(g))["pasa"]


_BASE = ("## Origen\nextension\n\n## Mecanismo\nrango de apertura\n\n## Predicciones\n- vol: crece con la volatilidad\n"
         "- lado: la vela predice el lado\n\n## Variantes\n1\n\n## Criterio de descarte\nR neta <= 0 fuera de muestra\n")


def _ops(semilla, n=400):
    r = np.random.default_rng(semilla)
    return pd.DataFrame({"fecha": pd.bdate_range("2019-01-01", periods=n), "r_bruto": r.normal(0.2, 1, n),
                         "coste_r": 0.03})


def test_preregistro_lee_historia_cesta_y_nombres(tmp_path):
    from metodo.sim_ftmo import preregistro
    f = tmp_path / "p.md"
    f.write_text(_BASE + "\n## Historia\nt 3,1 (paper)\n\n## Cesta\n- ger40: extension\n- jp225: publicada\n")
    ficha, fallos = preregistro.comprobar(f)
    assert not fallos
    assert ficha["t_historia"] == 3.1 and ficha["miembros"] == {"ger40": "extension", "jp225": "publicada"}
    assert ficha["nombres_predicciones"] == ["vol", "lado"]
    f.write_text(_BASE + "\n## Cesta\n- solo: extension\n")
    assert any("Cesta" in x for x in preregistro.comprobar(f)[1])


def test_ejecutor_cesta_exige_los_miembros_preregistrados_y_rechaza_implicaciones_nuevas(tmp_path):
    from metodo.sim_ftmo import ejecutor
    f = tmp_path / "p.md"
    f.write_text(_BASE + "\n## Cesta\n- ger40: extension\n- jp225: publicada\n")
    v = ejecutor.correr(f, _ops(1), "2022-01-01", miembros={"ger40": _ops(1)})   # falta jp225: no se quita ni se añade
    assert not v.pasa and v.motivos[-1][0] == "cesta" and not v.motivos[-1][1]
    ok = ejecutor.correr(f, _ops(1), "2022-01-01", miembros={"ger40": _ops(1), "jp225": _ops(2)},
                         implicaciones={"vol": 2.5})
    assert [m for m in ok.motivos if m[0] == "cesta"][0][1]
    mal = ejecutor.correr(f, _ops(1), "2022-01-01", miembros={"ger40": _ops(1), "jp225": _ops(2)},
                          implicaciones={"inventada": 3.0})
    assert not mal.pasa and mal.motivos[-1][0] == "implicaciones"
