"""Palancas de la auditoría del embudo (04-12-2026): previa 'extension', cesta preregistrada y t_historia."""
import unittest

import numpy as np
import pandas as pd

from metodo.cesta import cesta, resumen_miembros
from metodo.embudo import embudo
from metodo.hipotesis import posterior, t_para_posterior, t_tras_publicar


def _ops(media=0.1, n=2000, semilla=0, inicio="2011-01-03"):
    rng = np.random.default_rng(semilla)
    f = pd.bdate_range(inicio, periods=n)
    r = np.where(rng.random(n) < 0.6, -1.0, rng.exponential(1.8, n)) + media - 0.08
    return pd.DataFrame({"fecha": f, "r_bruto": r, "coste_r": 0.03})


def _puerta(res, nombre):
    return next(p for p in res.puertas if p[0] == nombre)


class TestExtension(unittest.TestCase):
    def test_previa_y_t(self):
        self.assertAlmostEqual(t_para_posterior("extension"), 2.50, delta=0.01)
        self.assertGreater(posterior(2.5, "extension"), posterior(2.5, "publicada"))


class TestCesta(unittest.TestCase):
    def test_exige_todos_los_preregistrados(self):
        m = {"a": _ops(semilla=1), "b": _ops(semilla=2)}
        with self.assertRaises(ValueError):
            cesta({"a": m["a"]}, ["a", "b"], {"a": "publicada", "b": "publicada"})
        with self.assertRaises(ValueError):
            cesta(m, ["a"], {"a": "publicada"})

    def test_toma_la_previa_mas_baja(self):
        m = {"a": _ops(semilla=1), "b": _ops(semilla=2)}
        ops, origen = cesta(m, ["a", "b"], {"a": "extension", "b": "propia"})
        self.assertEqual(origen, "propia")
        self.assertEqual(len(ops), 4000)
        self.assertEqual(list(resumen_miembros(ops).index), ["a", "b"])


class TestHistoriaLarga(unittest.TestCase):
    def test_solo_cuenta_tras_publicar(self):
        f = pd.bdate_range("1960-01-04", "2020-12-31")
        r = np.where(f < "1990-01-01", 0.2, 0.0) + np.random.default_rng(0).standard_normal(len(f))
        self.assertGreater(t_tras_publicar(f, r)["t"], 4)
        self.assertLess(abs(t_tras_publicar(f, r, "1990-01-01")["t"]), 2.5)

    def test_usa_historia_solo_si_aqui_confirma(self):
        bueno = _ops(media=0.12, n=1500, semilla=3, inicio="2018-01-02")
        res = embudo(bueno, 3, "2023-01-01", origen="publicada", t_historia=4.0)
        self.assertIn("t historia 4.00", _puerta(res, "posterior por origen")[2])
        malo = bueno.assign(r_bruto=bueno.r_bruto - 0.3)
        res = embudo(malo, 3, "2023-01-01", origen="publicada", t_historia=4.0)
        self.assertFalse(_puerta(res, "historia larga confirmada aquí")[1])
        self.assertNotIn("t historia 4.00", _puerta(res, "posterior por origen")[2])


if __name__ == "__main__":
    unittest.main()
