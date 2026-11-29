"""Calendario histórico 2018-2026 a partir del Calendario Económico de MetaTrader (terminal del laboratorio).
Uso: python calendario.py <carpeta con los JSON de economic_calendar_list_values>
Las horas del MCP vienen con el desfase ACTUAL del servidor demo (UTC+2 el 25-11-2026), también para fechas de verano;
se comprueba abajo con NFP = 8:30 NY. Salida: datos/eventos.csv (utc, servidor FTMO = NY+7, divisa, evento, ftmo, amplia)."""
import sys, glob, json
import pandas as pd
# id: (divisa, nombre, ¿en la lista oficial de FTMO?)
IDS = {840030016:("USD","NFP",1), 840030007:("USD","IPC",1), 840050014:("USD","FOMC",1), 840050004:("USD","ActasFOMC",1),
 840010007:("USD","PIB",1), 840030001:("USD","IPP",0), 840020010:("USD","VentasMin",0), 840010001:("USD","PCE",0),
 840040001:("USD","ISM_Man",0), 840040003:("USD","ISM_Serv",0), 840030021:("USD","JOLTS",0), 840180002:("USD","ConfCB",0),
 840210001:("USD","UMich",0), 840140001:("USD","Peticiones",0),
 999010007:("EUR","BCE",0), 826020009:("GBP","BoE",0), 826010012:("GBP","IPC_UK",0), 392060022:("JPY","BoJ",0)}
fil = []
for f in glob.glob(sys.argv[1] + "/*list_values*.txt"):
    t = open(f, encoding="utf8").read()
    j = json.loads(t[t.index("{"):t.rindex("}") + 1])
    assert not j.get("truncated"), f
    for v in j["values"]:
        i = int(v["event_id"])
        if i in IDS: fil.append((v["time"], i, v["reference_period_start"], v["time_unknown"]))
d = pd.DataFrame(fil, columns=["t", "id", "ref", "sinhora"]).drop_duplicates()
d["utc"] = pd.to_datetime(d.t) - pd.Timedelta(hours=2)
d["divisa"] = d.id.map(lambda i: IDS[i][0]); d["evento"] = d.id.map(lambda i: IDS[i][1]); d["ftmo"] = d.id.map(lambda i: IDS[i][2])
d = d.sort_values("utc")
# PIB: solo el avance (primera publicación de cada trimestre) es restringido para FTMO
pri = d[d.evento == "PIB"].groupby("ref").utc.transform("min")
d.loc[d.evento == "PIB", "ftmo"] = (d.loc[d.evento == "PIB", "utc"] == pri).astype(int)
d.loc[(d.evento == "PIB") & (d.ftmo == 1), "evento"] = "PIB_avance"
ny = d.utc.dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None)
d["ny"] = ny; d["servidor"] = ny + pd.Timedelta(hours=7)
d = d.drop_duplicates(["evento", "utc"])
d[["utc", "ny", "servidor", "divisa", "evento", "ftmo", "sinhora"]].to_csv("datos/eventos.csv", index=False)
print(d.groupby(["divisa", "evento", "ftmo"]).utc.agg(["min", "max", "count"]).to_string())
print(d.groupby(["evento", d.ny.dt.strftime("%H:%M")]).size().to_string())
v9 = pd.read_csv("datos/eventos_v9.csv"); v9 = v9[v9.fecha >= "2018"]
for a, b in (("NFP", "NFP"), ("CPI", "IPC"), ("FOMC", "FOMC")):
    x = set(v9[v9.evento == a].fecha); y = set(d[d.evento == b].ny.dt.strftime("%Y-%m-%d"))
    y = {k for k in y if k <= max(x)}
    print(b, "v9", len(x), "MT5", len(y), "solo v9", sorted(x - y), "solo MT5", sorted(y - x))
