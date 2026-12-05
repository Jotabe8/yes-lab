import shutil
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from metodo import inventario
from metodo.inventario import leer_cuentas
from metodo.revisar_reglas import revisar_fila

CAB_V2 = "cierre;posicion;tipo;volumen;precio;beneficio;comision;swap;apertura;precio_entrada;sl_inicial;r_bruto\n"
CAB_ORB = "Fecha;Hora;Simbolo;Lado;Lotes;PrecioEntrada;PrecioSalida;Salida;RiesgoPct;R;PnL_neto;Balance\n"


class TestInventario(unittest.TestCase):
    def test_repo_cuadra(self):
        self.assertEqual(inventario.comprobar(), [])

    def test_detecta_cambio_y_set_que_falta(self):
        with tempfile.TemporaryDirectory() as t:
            v = Path(t) / "vivo"
            shutil.copytree(inventario.VIVO, v)
            f = v / "mq5" / "ORB_US100_AGR_v024.mq5"
            f.write_bytes(f.read_bytes() + b"// cambio\n")
            (v / "sets" / "V2v005_UK100_FTMO_2Step_Standard_10K_fase1.set").unlink()
            errores = inventario.comprobar(v)
            self.assertTrue(any("ORB_US100_AGR_v024.mq5" in e for e in errores))
            self.assertTrue(any("falta sets/V2v005_UK100" in e for e in errores))


def _vivo(t: Path, filas: str) -> Path:
    v = t / "vivo"
    shutil.copytree(inventario.VIVO, v)
    (v / "cuentas.csv").write_text(
        "cuenta;login;desde;ea;simbolo;set;fase_log;csv_real;terminal\n" + filas)
    return v


V2_UK = ("FTMO 2-Step 10K A;510355505;2026-12-03;ORB_EnJuego_v005;UK100.cash;"
         "V2v005_UK100_FTMO_2Step_Standard_10K_fase1.set;;uk.csv;A|X\n")
ORB_1S = ("FTMO 1-Step 10K;531498006;2026-11-30;ORB_US100_AGR_v019;US100.cash;"
          "ORB_US100_AGR_v019_FTMO_1Step_10K_cuenta_real.set;;orb.csv;D0\n")


def _log(t: Path, nombre: str, lineas: list[str]):
    (t / "logs").mkdir(exist_ok=True)
    (t / "logs" / nombre).write_text("\n".join(lineas), encoding="utf-8")


def _l(hora, ea, sim, texto):
    return f"XX\t0\t{hora}.000\t{ea} ({sim},M1)\t{texto}"


class TestRevisarReglas(unittest.TestCase):
    def _estado(self, t, csv_nombre, texto):
        (t / "csv").mkdir(exist_ok=True)
        (t / "csv" / csv_nombre).write_text(texto)

    def test_incidente_03_12_dos_mt5(self):
        # dos MT5 en la cuenta A: dos posiciones UK100 escritas dos veces y la línea del día en los dos logs a la vez
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            v = _vivo(t, V2_UK)
            fila = "2026.12.03 10:17:49;{p};cierra_largo;2.14;10947.2;-50.71;0.0;0.0;2026.12.03 10:10:00;10965.35;10947.34;-1.008\n"
            filas = fila.format(p=1) + fila.format(p=2)
            self._estado(t, "uk.csv", CAB_V2 + filas + filas)
            linea = _l("09:09:59", "ORB_EnJuego_v005", "UK100.cash", "UK100.cash 2026.12.03: rrango 1.82 atr 120.09")
            _log(t, "20261203_A.txt", [linea])
            _log(t, "20261203_X.txt", [linea])
            avisos = revisar_fila(leer_cuentas(v)[0], t, pd.Timestamp("2026-12-03"), v)
            self.assertEqual(len(avisos), 2, avisos)
            self.assertIn("DUPLICADA: 2 posiciones", avisos[0])
            self.assertIn("DOS DECISIONES", avisos[1])

    def test_dia_normal_cumple(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            v = _vivo(t, V2_UK)
            self._estado(t, "uk.csv", CAB_V2 + "2026.12.03 10:17:49;1;cierra_largo;2.14;10947.2;-50.71;0;0;"
                                              "2026.12.03 10:10:00;10965.35;10947.34;-1.008\n")
            _log(t, "20261203_A.txt", [_l("09:09:59", "ORB_EnJuego_v005", "UK100.cash", "UK100.cash 2026.12.03: rrango 1.82 atr 1")])
            self.assertEqual(revisar_fila(leer_cuentas(v)[0], t, pd.Timestamp("2026-12-03"), v), [])

    def test_riesgo_hora_y_sin_decision(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            v = _vivo(t, V2_UK)
            # 03-12: 1,5 % de riesgo (el .set dice 0,5 %) y entrada a las 12:00 servidor (ventana 10:10-10:25)
            self._estado(t, "uk.csv", CAB_V2 + "2026.12.03 13:00:00;1;cierra_largo;1;1;-150;0;0;"
                                              "2026.12.03 12:00:00;1;1;-1.0\n")
            _log(t, "20261204_A.txt", [_l("15:39:58", "ORB_US100_AGR_v024", "US100.cash", "ORB: hoy no opera")])
            avisos = " | ".join(revisar_fila(leer_cuentas(v)[0], t, pd.Timestamp("2026-12-04"), v))
            self.assertIn("03-12 RIESGO ALTO: 1.50 %", avisos)
            self.assertIn("03-12 FUERA DE HORA: entrada 12:00, ventana 10:10-10:25", avisos)
            self.assertIn("04-12 SIN DECISIÓN", avisos)

    def test_orb_us100_varias_lineas_y_tarde(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            v = _vivo(t, ORB_1S)
            self._estado(t, "orb.csv", CAB_ORB)
            _log(t, "20261130_D0.txt", [  # dos líneas "ORB:" de la misma decisión: no es un duplicado
                _l("15:40:00", "ORB_US100_AGR_v019", "US100.cash", "ORB: volatilidad extrema pero 23 dias: opera con el 25%"),
                _l("15:40:00", "ORB_US100_AGR_v019", "US100.cash", "ORB: hoy no opera: vela del rango sin cuerpo")])
            _log(t, "20261201_D0.txt", [_l("16:52:47", "ORB_US100_AGR_v019", "US100.cash",
                                           "ORB: rango terminado a las 16:40 y ahora son las 17:52: entrada tardia descartada")])
            avisos = revisar_fila(leer_cuentas(v)[0], t, pd.Timestamp("2026-12-01"), v)
            self.assertEqual(len(avisos), 1, avisos)
            self.assertIn("01-12 TARDE/FALLO", avisos[0])


if __name__ == "__main__":
    unittest.main()
