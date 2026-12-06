import csv
import os
import tempfile
import unittest
from datetime import datetime, timezone

from grabadora.ig import filas, guardar


class TestGrabadoraIG(unittest.TestCase):
    def test_filas_y_guardar(self):
        sent = [{"marketId": "US-TECH", "longPositionPercentage": 41.0, "shortPositionPercentage": 59.0},
                {"marketId": "DAX", "longPositionPercentage": 70.5, "shortPositionPercentage": 29.5},
                {"marketId": "OTRO", "longPositionPercentage": 50, "shortPositionPercentage": 50}]
        f = filas(sent, {"US100": "US-TECH", "GER40": "DAX", "UK100": "FALTA"}, "2026-12-06 15:00")
        self.assertEqual([x["simbolo"] for x in f], ["US100", "GER40"])
        with tempfile.TemporaryDirectory() as d:
            ruta = guardar(f, d, datetime(2026, 12, 6, tzinfo=timezone.utc))
            with open(ruta, encoding="utf-8") as h:
                self.assertEqual(len(list(csv.DictReader(h))), 2)

    def test_vacio_falla(self):
        with self.assertRaises(RuntimeError):
            filas([], {"US100": "X"}, "x")


if __name__ == "__main__":
    unittest.main()
