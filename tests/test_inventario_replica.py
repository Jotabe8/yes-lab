import shutil
import tempfile
import unittest
from pathlib import Path

from metodo import inventario
from metodo.replica_diaria import cargar, comparar_dias, informe, regla
from metodo.comparar_ops import cargar_mt5

CAB_V2 = "cierre;posicion;tipo;volumen;precio;beneficio;comision;swap;apertura;precio_entrada;sl_inicial;r_bruto\n"
CAB_ORB = "Fecha;Hora;Simbolo;Lado;Lotes;PrecioEntrada;PrecioSalida;Salida;R;PnL_neto;Balance\n"


def _v2(filas):
    return CAB_V2 + "".join(f"{d} 10:{m:02d}:00;{i};{t};1;100;0;0;0;{d} 09:10:00;100;99;{r}\n"
                            for i, (d, m, t, r) in enumerate(filas))


def _orb(filas):
    return CAB_ORB + "".join(f"{d};17:30;US100.cash;{l};1;100;101;SL;{r};0;10000\n" for d, l, r in filas)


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


class TestReplica(unittest.TestCase):
    def _df(self, texto):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write(texto)
        return cargar_mt5(f.name)

    def test_veredictos(self):
        # 03-12: la cuenta duplicó UK100 (dos MT5 abiertos); 04-12 cuadra; 05-12 falta en real; 08-12 lado; 09-12 R
        real = self._df(_v2([("2026.12.03", 10, "cierra_largo", -1.008), ("2026.12.03", 10, "cierra_largo", -1.008),
                             ("2026.12.04", 15, "cierra_largo", 1.50), ("2026.12.08", 15, "cierra_corto", 0.5),
                             ("2026.12.09", 15, "cierra_largo", 0.2)]))
        rep = self._df(_v2([("2026.12.03", 10, "cierra_largo", -1.0), ("2026.12.04", 16, "cierra_largo", 1.45),
                            ("2026.12.05", 15, "cierra_corto", -1.0), ("2026.12.08", 15, "cierra_largo", 0.5),
                            ("2026.12.09", 15, "cierra_largo", 0.9)]))
        d = comparar_dias(real, rep, "2026-11-30", "2026-12-31")
        self.assertEqual(list(d.veredicto), ["DUPLICADA", "ok", "FALTA EN REAL", "LADO DISTINTO", "R DISTINTA"])
        self.assertEqual(regla(d)[0], "REVISAR")

    def test_todo_cuadra_y_fuera_de_periodo(self):
        real = self._df(_orb([("2026.11.20", "LONG", 2.0), ("2026.12.01", "SHORT", -1.012)]))
        rep = self._df(_orb([("2026.11.20", "SHORT", -1.0), ("2026.12.01", "SHORT", -1.0)]))
        d = comparar_dias(real, rep, "2026-11-30", "2026-12-03")   # el 20-11 es anterior al arranque
        self.assertEqual(list(d.veredicto), ["ok"])
        self.assertEqual(regla(d)[0], "SEGUIR")

    def test_informe_con_carpetas(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            (t / "real").mkdir(); (t / "rep").mkdir()
            (t / "rep" / "periodo.txt").write_text("2026-10-20;2026-12-03")
            (t / "real" / "ORB_EnJuego_v005_UK100.cash_510355505_ops.csv").write_text(
                _v2([("2026.12.03", 10, "cierra_largo", -1.008), ("2026.12.03", 10, "cierra_largo", -1.008)]))
            (t / "rep" / "510355505_ORB_EnJuego_v005_UK100.cash.csv").write_text(
                _v2([("2026.12.03", 10, "cierra_largo", -1.0)]))
            lineas, alerta = informe(t / "real", t / "rep")
            texto = "\n".join(lineas)
            self.assertTrue(alerta)
            self.assertIn("2026-12-03: DUPLICADA (real 2 ops, réplica 1", texto)
            self.assertIn("ORB_US100_AGR_v024 US100.cash: sin réplica", texto)

    def test_misma_posicion_escrita_dos_veces_cuenta_una(self):
        # 03-12 real: dos MT5 escribieron cada cierre dos veces -> 4 filas, 2 posiciones
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "x.csv"
            filas = "2026.12.03 10:17:49;313109324;cierra_largo;2.14;10947.2;-50.71;0.0;0.0;2026.12.03 10:10:00;10965.35;10947.34;-1.008\n"
            filas += filas.replace("313109324", "313109325")
            f.write_text(CAB_V2 + filas + filas)
            self.assertEqual(len(cargar_mt5(str(f))), 4)
            self.assertEqual(len(cargar(f)), 2)

    def test_sin_periodo_avisa(self):
        with tempfile.TemporaryDirectory() as t:
            lineas, alerta = informe(Path(t), Path(t))
            self.assertTrue(alerta)


if __name__ == "__main__":
    unittest.main()
