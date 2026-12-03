"""INFORMATIVO, no preregistrado: días FOMC con salida a las 13:59 NY (como el cierre FOMC del EA)."""
import numpy as np, pandas as pd
from metodo.noticias_830 import prueba as P

ev = pd.read_csv(P.R / "v9" / "eventos.csv", parse_dates=["fecha"])
ffomc = set(ev[ev.evento == "FOMC"].fecha)
for sim in ["US100", "US500"]:
    fe, x, atr = P.cargar(sim)
    for fin, nom in [(539, "salida 15:59"), (419, "salida 13:59 (cierre FOMC del EA)")]:
        P.I_FIN = fin
        df = P.orb(fe, x, atr); df = df[df.fecha >= "2012-01-01"]
        print(sim, nom); P.comparar(df, df.fecha.isin(ffomc), "FOMC")
    P.I_FIN = 539
