import csv
import os
import tempfile
import unittest
from datetime import datetime, timezone

from grabadora.myfxbook import filas, guardar

EJEMPLO = {"error": False, "symbols": [
    {"name": "EURUSD", "shortPercentage": 62, "longPercentage": 38, "shortVolume": 1200.5,
     "longVolume": 740.2, "longPositions": 3000, "shortPositions": 4100,
     "avgShortPrice": 1.0812, "avgLongPrice": 1.0950},
    {"name": "XAUUSD", "shortPercentage": 30, "longPercentage": 70, "shortVolume": 10,
     "longVolume": 23, "longPositions": 900, "shortPositions": 400,
     "avgShortPrice": 4100.1, "avgLongPrice": 4180.7},
]}


class TestGrabadora(unittest.TestCase):
    def test_filas_y_guardar(self):
        f = filas(EJEMPLO, "2026-12-06 14:00")
        self.assertEqual([x["simbolo"] for x in f], ["EURUSD", "XAUUSD"])
        self.assertEqual(f[0]["pct_cortos"], 62)
        with tempfile.TemporaryDirectory() as d:
            ahora = datetime(2026, 12, 6, 14, tzinfo=timezone.utc)
            ruta = guardar(f, d, ahora)
            guardar(f, d, ahora)  # segunda hora: sin cabecera repetida
            with open(ruta, encoding="utf-8") as h:
                leidas = list(csv.DictReader(h))
            self.assertEqual(len(leidas), 4)
            self.assertTrue(ruta.endswith("myfxbook_2026-12.csv"))

    def test_sin_simbolos_falla(self):
        with self.assertRaises(RuntimeError):
            filas({"error": False, "symbols": []}, "x")


if __name__ == "__main__":
    unittest.main()
