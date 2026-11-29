import unittest

import numpy as np
import pandas as pd

from metodo.embudo import embudo
from metodo.hipotesis import (antes_despues, esperado_tras_publicar, expansion, monotonia, posterior, replica_ok,
                              t_para_posterior)


def _ops(media=0.1, n=2000, semilla=0):
    rng = np.random.default_rng(semilla)
    f = pd.bdate_range("2011-01-03", periods=n)
    r = np.where(rng.random(n) < 0.6, -1.0, rng.exponential(1.8, n)) + media - 0.08
    return pd.DataFrame({"fecha": f, "r_bruto": r, "coste_r": 0.03})


class TestPosterior(unittest.TestCase):
    def test_casos_del_informe(self):
        self.assertAlmostEqual(posterior(3.25, "publicada"), 0.91, delta=0.01)   # ORB en juego v13
        self.assertAlmostEqual(posterior(2.48, "publicada"), 0.53, delta=0.01)   # tendencia cripto v19
        self.assertGreater(posterior(5.67, "publicada"), 0.999)                  # reversión DZ
        self.assertEqual(posterior(-1, "propia"), 0.0)

    def test_t_necesario(self):
        self.assertAlmostEqual(t_para_posterior("publicada"), 2.94, delta=0.01)
        self.assertAlmostEqual(t_para_posterior("propia"), 3.25, delta=0.01)
        self.assertAlmostEqual(posterior(t_para_posterior("propia"), "propia"), 0.80, delta=1e-6)


class TestMonotonia(unittest.TestCase):
    def test_dosis_respuesta_real_pasa_y_ruido_no(self):
        rng = np.random.default_rng(3)
        x = rng.random(3000)
        r_dosis = 1.0 * x + rng.normal(0, 1, 3000)
        r_ruido = rng.normal(0, 1, 3000)
        r_u = -np.abs(x - 0.5) + rng.normal(0, 0.3, 3000)    # en U invertida: sube y baja
        self.assertTrue(monotonia(x, r_dosis, reps=300)["monotono"])
        self.assertFalse(monotonia(x, r_ruido, reps=300)["monotono"])
        self.assertFalse(monotonia(x, r_u, reps=300)["monotono"])

    def test_decreciente(self):
        rng = np.random.default_rng(4)
        x = rng.random(3000)
        self.assertTrue(monotonia(x, -1.0 * x + rng.normal(0, 1, 3000), reps=300, creciente=False)["monotono"])


class TestPublicacion(unittest.TestCase):
    def test_recorte_y_replica(self):
        self.assertAlmostEqual(esperado_tras_publicar(0.20), 0.084)
        self.assertTrue(replica_ok(0.11, 0.10))
        self.assertFalse(replica_ok(0.05, 0.10))
        self.assertFalse(replica_ok(-0.10, 0.10))

    def test_antes_despues(self):
        f = pd.bdate_range("2015-01-01", periods=1000)
        r = np.where(f < "2018-01-01", 0.2, 0.05)
        ad = antes_despues(f, r, "2018-01-01")
        self.assertAlmostEqual(ad["ratio"], 0.25, delta=1e-9)


class TestExpansion(unittest.TestCase):
    def test_copia_de_un_sistema_vivo_no_aporta_alfa(self):
        rng = np.random.default_rng(5)
        f = pd.bdate_range("2015-01-01", periods=2000)
        vivo = pd.Series(rng.normal(0.05, 1, 2000), index=f)
        indice = pd.Series(rng.normal(0.03, 1, 2000), index=f)
        copia = 0.8 * vivo + rng.normal(0, 0.3, 2000)
        nuevo = pd.Series(rng.normal(0.08, 1, 2000), index=f)
        fac = pd.DataFrame({"indice": indice, "vivo": vivo})
        self.assertLess(abs(expansion(copia, fac)["alfa"]), 0.03)
        self.assertGreater(expansion(nuevo, fac)["t_alfa"], 2.0)


class TestEmbudoHipotesis(unittest.TestCase):
    def test_puertas_nuevas_aparecen_y_bloquean(self):
        o = _ops()
        txt = str(embudo(o, 10, "2017-01-01"))
        for nombre in ("implicaciones del mecanismo", "explicaciones rivales", "posterior por origen"):
            self.assertIn(nombre, txt)
        r = embudo(o, 10, "2017-01-01", implicaciones={"dosis": 0.5, "ventana": 1.1})
        self.assertFalse(r.pasa)
        r = embudo(o, 10, "2017-01-01", efecto_publicado=0.10)        # 0,042 < 3 × 0,03
        self.assertIn("NO  publicado tras recorte", str(r))

    def test_factores_y_fecha_publicacion(self):
        o = _ops(media=0.15)
        f = pd.bdate_range("2011-01-03", periods=2000)
        fac = pd.DataFrame({"indice": np.random.default_rng(9).normal(0, 1, 2000)}, index=f)
        txt = str(embudo(o, 10, "2017-01-01", factores=fac, fecha_publicacion="2016-01-01", origen="publicada"))
        self.assertIn("alfa de expansión", txt)
        self.assertIn("antes / después de publicar", txt)


if __name__ == "__main__":
    unittest.main()
