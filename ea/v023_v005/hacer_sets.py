from pathlib import Path
A=Path(__file__).resolve().parent;B=A.parent
def h(src,dst,nuevo,nota):
    t=src.read_text(encoding="utf-16").replace("\r\n","\n").strip("\n").split("\n")
    t[0]="; "+nota
    (A/dst).write_text("\r\n".join(t+nuevo)+"\r\n",encoding="utf-16",newline="")
for f in ("fase1","fase2","fondeada"):
    on="true" if f=="fondeada" else "false"
    h(B/f"ORB_v021_FTMO_2Step_10K_{f}.set",f"ORB_v023_FTMO_2Step_Standard_10K_{f}.set",[f"InpVolMaxPauseDays=21","InpVolPauseRiskMult=0.25",f"InpStandardNews={on}","InpStdExtraNY=","InpStdActasR=1.5"],f"FTMO 2-Step Standard 10K - {f} - v023 - 25/11/2026")
    for s in ("GER40","UK100","JP225","XAUUSD"):
        h(B/f"v2/V2_{s}_FTMO_2Step_10K_{f}.set",f"V2v005_{s}_FTMO_2Step_Standard_10K_{f}.set",[f"InpStandardNews={on}","InpStdExtraNY="],f"ORB en juego V2 v005 - {s} - FTMO 2-Step Standard 10K - {f} - 25/11/2026")
