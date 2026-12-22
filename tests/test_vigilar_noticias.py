import unittest
from datetime import date

from metodo.vigilar_noticias import listas_ea, revisar


class TestVigilarNoticias(unittest.TestCase):
    def test_cruce_con_listas_del_ea(self):
        listas = listas_ea()
        items = [  # semana del 09-12-2026: FOMC 14:00 NY restringido y en el EA; un evento inventado que falta
            {"date": "2026-12-09T20:00:00+01:00", "instrument": "USD + US Indices + XAUUSD + DXY",
             "restriction": True, "impact": "high", "title": "Federal Funds Rate"},
            {"date": "2026-12-11T16:00:00+01:00", "instrument": "USD + US Indices + XAUUSD + DXY",
             "restriction": True, "impact": "high", "title": "Evento nuevo"},
        ]
        avisos = revisar(items, listas, date(2026, 12, 7), date(2026, 12, 13))
        faltan = [a for a in avisos if a.startswith("FALTA")]
        self.assertEqual(len(faltan), 1)
        self.assertIn("2026.12.11 10:00", faltan[0])
        no_restr = [a for a in avisos if a.startswith("NO RESTRINGIDO")]
        self.assertEqual(len(no_restr), 1)          # el IPC del 10-12 está en el EA y aquí no viene
        self.assertIn("STD_IPC", no_restr[0])


if __name__ == "__main__":
    unittest.main()
