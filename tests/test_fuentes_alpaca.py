import unittest

import pandas as pd

from metodo.fuentes.alpaca import (barras_a_df, filtrar_sesion, iso, ruta, subastas_a_df, trades_a_df,
                                   tramos_anuales)


class TestAlpaca(unittest.TestCase):
    def test_ruta_formato_laboratorio(self):
        self.assertEqual(ruta("datos_alpaca", "barras", "spy", "m1", 2024),
                         "datos_alpaca/barras/SPY/spy-m1-2024.csv.gz")

    def test_tramos_por_anio_y_recorte_2016(self):
        t = tramos_anuales("2015-06-01", "2017-03-01")
        self.assertEqual([y for y, _, _ in t], [2016, 2017])
        self.assertEqual(t[0][1], pd.Timestamp("2016-01-01"))
        self.assertEqual(t[-1][2], pd.Timestamp("2017-03-01"))

    def test_iso_desde_hora_de_nueva_york(self):
        self.assertEqual(iso(pd.Timestamp("2024-07-01 09:30")), "2024-07-01T13:30:00Z")  # verano EDT
        self.assertEqual(iso(pd.Timestamp("2024-01-02 09:30")), "2024-01-02T14:30:00Z")  # invierno EST

    def test_barras_y_sesion_regular(self):
        b = [dict(t="2024-01-02T14:29:00Z", o=1, h=2, l=0.5, c=1.5, v=100, n=3, vw=1.2),
             dict(t="2024-01-02T14:30:00Z", o=1, h=2, l=0.5, c=1.5, v=100, n=3, vw=1.2),
             dict(t="2024-01-02T20:59:00Z", o=1, h=2, l=0.5, c=1.5, v=100, n=3, vw=1.2),
             dict(t="2024-01-02T21:00:00Z", o=1, h=2, l=0.5, c=1.5, v=100, n=3, vw=1.2)]
        df = barras_a_df(b)
        self.assertEqual(list(df.columns), ["timestamp", "open", "high", "low", "close", "volume", "trades", "vwap"])
        self.assertEqual(df.timestamp.iloc[1], int(pd.Timestamp("2024-01-02 14:30", tz="UTC").timestamp() * 1000))
        r = filtrar_sesion(df, "regular")
        self.assertEqual(len(r), 2)  # 09:30 y 15:59 ET
        self.assertEqual(len(filtrar_sesion(df, "extendida")), 4)

    def test_trades_condiciones_y_vacios(self):
        df = trades_a_df([dict(t="2024-01-02T14:30:00.123456789Z", p=400.0, s=10, x="Q", c=["@", "I"], z="C")])
        self.assertEqual(df.conditions.iloc[0], "@I")
        self.assertEqual(df.timestamp.iloc[0] % 1000, 123)
        self.assertTrue(trades_a_df([]).empty)

    def test_subastas_apertura_y_cierre(self):
        dias = [dict(d="2024-01-02", o=[dict(t="2024-01-02T14:30:00Z", x="Q", p=400.0, s=5000, c="Q")],
                     c=[dict(t="2024-01-02T21:00:00Z", x="Q", p=401.0, s=90000, c="M")])]
        df = subastas_a_df(dias)
        self.assertEqual(list(df.tipo), ["apertura", "cierre"])
        self.assertEqual(df["size"].iloc[1], 90000)
        self.assertTrue(subastas_a_df([]).empty)


if __name__ == "__main__":
    unittest.main()
