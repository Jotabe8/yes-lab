import pandas as pd

from metodo import realidad_vs_modelo as rm

COLS = "cuenta;fase;ea;Fecha;Hora;Simbolo;Lado;RiesgoPct;PnL_neto;R;Balance\n"


def _csv(tmp_path, filas):
    f = tmp_path / "ops.csv"
    f.write_text(COLS + "\n".join(filas) + "\n")
    return str(f)


def test_una_operacion_en_varias_cuentas_cuenta_una_vez_y_el_duplicado_se_avisa(tmp_path):
    e = "ORB_EnJuego_v005"
    ruta = _csv(tmp_path, [
        f"FTMO 2-Step 10K A;reto;{e};2026.12.03;10:00;GER40.cash;LONG;0.5;-50;-1.0;9950",
        f"FTMO 2-Step 10K B;reto;{e};2026.12.03;10:00;GER40.cash;LONG;0.5;-50;-1.0;9950",
        f"FTMO 2-Step 10K A;reto;{e};2026.12.04;10:00;UK100.cash;SHORT;0.5;-50;-1.0;9900",
        f"FTMO 2-Step 10K A;reto;{e};2026.12.04;10:01;UK100.cash;SHORT;0.5;-50;-1.0;9850"])
    d = rm.leer(ruta)
    u, repes = rm.una_vez(d)
    assert len(u) == 2 and len(repes) == 1 and repes.iloc[0]["cuenta3"] == "505"
    assert "repetida" in rm.informe(ruta)


def test_pocas_operaciones_no_concluyen_y_con_30_si(tmp_path):
    fila = "FTMO 1-Step 10K;reto;ORB_US100_AGR_v019;2026.{m:02d}.{d:02d};16:00;US100.cash;LONG;1;0;{r};0"
    pocas = [fila.format(m=1, d=d, r=0.1) for d in range(1, 11)]
    assert "sin conclusión" in rm.informe(_csv(tmp_path, pocas))
    malas = [fila.format(m=1 + i // 25, d=1 + i % 25, r=-0.3 if i % 2 else 0.1) for i in range(40)]
    txt = rm.informe(_csv(tmp_path, malas))
    assert "AVISO: por debajo de la alerta" in txt and "SPRT" in txt
