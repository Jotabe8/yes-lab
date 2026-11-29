"""Genera v023 y v005 a partir de v022 y v004 (sustituciones exactas; si una no aparece una sola vez, falla)."""
import pandas as pd, re
from pathlib import Path

A = Path(__file__).resolve().parent
B = A.parent
F = "%Y.%m.%d"
e = pd.read_csv(B.parent / "filtro_noticias_standard/datos/eventos.csv", parse_dates=["ny"])


def hist(nom): return set(e[(e.evento == nom) & (e.ny >= "2021")].ny.dt.strftime(F))


ipc = sorted(hist("IPC") | set("2026.12.10 2027.01.13 2027.02.11 2027.03.10 2027.04.13 2027.05.12 2027.06.10 2027.07.14 "
                               "2027.08.11 2027.09.14 2027.10.14 2027.11.10 2027.12.10".split()))
# 2024.03.28 no es un avance: al calendario de MT5 le falta el avance real (2024.01.25)
pib = sorted((hist("PIB_avance") - {"2024.03.28"}) | set("2024.01.25 2027.01.28 2027.04.29 2027.07.29 2027.10.28".split()))
nfp = re.findall(r"20\d\d\.\d\d\.\d\d", (B / "v022_v004/ORB_EnJuego_v004.mq5").read_text(encoding="utf8").split("NFP_FECHAS =")[1].split(";")[0])
nfp = sorted(x for x in set(nfp) if x >= "2021")
fomc = sorted(hist("FOMC") | set("2026.12.09 2027.01.27 2027.03.17 2027.04.28 2027.06.09 2027.07.28 2027.09.15 2027.10.27 2027.11.17".split()))
act = """2021.01.06 2021.02.17 2021.04.07 2021.05.19 2021.07.07 2021.08.18 2021.10.13 2021.11.24 2022.01.05 2022.02.16 2022.04.06 2022.05.25
 2022.07.06 2022.08.17 2022.10.12 2022.11.23 2023.01.04 2023.02.22 2023.04.12 2023.05.24 2023.07.05 2023.08.16 2023.10.11 2023.11.21 2024.01.03
 2024.02.21 2024.04.10 2024.05.22 2024.07.03 2024.08.21 2024.10.09 2024.11.26 2025.01.08 2025.02.19 2025.04.09 2025.05.28 2025.07.09 2025.08.20
 2025.10.08 2025.11.19 2025.12.30 2026.02.18 2026.04.08 2026.05.20 2026.07.08 2026.08.19 2026.10.07 2026.11.18
 2026.12.30 2027.02.17 2027.04.07 2027.05.19 2027.06.30 2027.08.18 2027.10.06 2027.11.17 2027.12.08""".split()


def mq(nom, l):
    fil = [l[i:i + 12] for i in range(0, len(l), 12)]
    return f"string {nom} =\n   " + "\n   + ".join('"' + ",".join(x) + ',"' for x in fil) + ";\n"


BLOQUE = """//+------------------------------------------------------------------+
//| FTMO STANDARD FONDEADA: eventos restringidos USD (US100, XAUUSD)  |
//| Lista FTMO (ftmo.com/en/faq/can-i-trade-news, 25-11-2026): Fed,   |
//| actas del FOMC, NFP, IPC y avance del PIB. Fechas de Nueva York.  |
//| Fuentes: bls.gov (IPC y NFP), bea.gov (PIB), federalreserve.gov   |
//| (FOMC y actas). Actas desde 2026.12.30: ESTIMADAS (reunion + 3    |
//| semanas), la Fed no las ha publicado. Oficial solo hasta fin 2027.|
//+------------------------------------------------------------------+
""" + mq("STD_IPC", ipc) + mq("STD_PIB", pib) + mq("STD_NFP", nfp) + mq("STD_FOMC", fomc) + mq("STD_ACTAS", act) + """#define STD_CAL_DESDE D'2021.01.01'
#define STD_CAL_HASTA D'2027.12.31'   // ultimo dia cubierto
#define STD_MARGEN_S  150             // ventana de FTMO (120 s) + 30 s

bool StdEn(string &lista, datetime dia) { return StringFind(lista, TimeToString(dia, TIME_DATE) + ",") >= 0; }
bool StdCubre(datetime dia) { return dia >= STD_CAL_DESDE && dia <= STD_CAL_HASTA; }
// Fechas extra "AAAA.MM.DD HH:MM" (hora NY) separadas por ';' (p. ej. si la Fed o el BLS cambian una fecha)
bool StdExtra(datetime ny, int margen, bool soloDia)
  {
   string p[];
   int n = StringSplit(InpStdExtraNY, ';', p);
   for(int i = 0; i < n; i++)
     {
      StringTrimLeft(p[i]); StringTrimRight(p[i]);
      if(StringLen(p[i]) < 16) continue;
      datetime ev = StringToTime(p[i]);
      if(soloDia ? (ev - ev % 86400 == ny - ny % 86400) : (MathAbs((long)ny - (long)ev) < margen)) return true;
     }
   return false;
  }
// true si la hora de Nueva York cae en la ventana de un evento restringido
bool StdVentanaNY(datetime ny)
  {
   datetime dia = ny - ny % 86400;
   long s = (long)(ny % 86400);
   if(MathAbs(s - (8 * 3600 + 1800)) < STD_MARGEN_S && (StdEn(STD_IPC, dia) || StdEn(STD_PIB, dia) || StdEn(STD_NFP, dia))) return true;
   if(MathAbs(s - 14 * 3600) < STD_MARGEN_S && (StdEn(STD_FOMC, dia) || StdEn(STD_ACTAS, dia))) return true;
   return StdExtra(ny, STD_MARGEN_S, false);
  }
"""
INPUTS = """input bool   InpStandardNews     = false;  // true SOLO en la fondeada FTMO Standard (regla de noticias)
input string InpStdExtraNY       = "";     // Eventos restringidos extra, hora NY: AAAA.MM.DD HH:MM;...
"""


def sus(t, a, b):
    assert t.count(a) == 1, (t.count(a), a)
    return t.replace(a, b)


# ---------------- v005 ----------------
t = (B / "v022_v004/ORB_EnJuego_v004.mq5").read_bytes().decode("utf8").replace("\r\n", "\n")
t = sus(t, "| ORB_EnJuego_v004.mq5 ", "| ORB_EnJuego_v005.mq5 ")
t = sus(t, '#property version   "1.04"', '#property version   "1.05"')
t = sus(t, "//|     OrderCalcProfit con su motivo real.                           |\n", """//|     OrderCalcProfit con su motivo real.                           |
//| v1.05 (25-11-2026): InpStandardNews (fondeada FTMO Standard):     |
//|   - Oro: no entra los dias de IPC ni de avance del PIB. Fuera del |
//|     calendario embebido no opera y avisa (falla cerrado).         |
//|   - Oro y US100: ningun cierre del EA dentro de la ventana de un  |
//|     evento restringido; se hace al salir de ella.                 |
//|   - Con InpStandardNews=false es identico a la v1.04.             |
""")
t = sus(t, "input bool   InpRegistrarCSV     = true;\n", "input bool   InpRegistrarCSV     = true;\n//--- Regla de noticias de la fondeada FTMO Standard (v1.05)\n" + INPUTS)
t = sus(t, "datetime g_dia = 0;\n", BLOQUE + """// v1.05: solo los simbolos que FTMO marca con USD (oro e indices de EE. UU.)
bool StdOro()
  {
   string s = _Symbol;
   StringToUpper(s);
   return InpStandardNews && (StringFind(s, "XAU") >= 0 || StringFind(s, "GOLD") >= 0);
  }
bool StdAfectado()
  {
   if(!InpStandardNews) return false;
   string s = _Symbol;
   StringToUpper(s);
   return StdOro() || StringFind(s, "US100") >= 0 || StringFind(s, "US500") >= 0 || StringFind(s, "US30") >= 0 || StringFind(s, "US2000") >= 0;
  }
datetime StdNY(datetime srv) { return srv - InpServidorMasNY * 3600; }

datetime g_dia = 0;
""")
t = sus(t, "   if(AplicaNFP() && EsNFP(hoy)) {", """   if(StdOro())   // v1.05: fondeada Standard
     {
      if(!StdCubre(hoy))
        {
         g_diaLocalHecho = hoy;
         nota = "FUERA DEL CALENDARIO de noticias: el oro no opera";
         Avisar("hoy no opera: calendario de noticias agotado, actualizar el EA");
         return 0;
        }
      if(StdEn(STD_IPC, hoy) || StdEn(STD_PIB, hoy) || StdExtra(hoy, 0, true))
        { g_diaLocalHecho = hoy; nota = "Standard: IPC/PIB avance, hoy no opera"; return 0; }
     }
   if(AplicaNFP() && EsNFP(hoy)) {""")
t = sus(t, "   static datetime ultimoIntento = 0;\n", """   if(StdAfectado() && StdVentanaNY(StdNY(TimeCurrent())))   // v1.05: ningun cierre en la ventana; se reintenta al salir
     {
      static datetime avisado = 0;
      if(PosicionPropia() != 0 && TimeCurrent() - avisado > 600)
        { avisado = TimeCurrent(); PrintFormat("%s: cierre aplazado por evento restringido (%s)", _Symbol, motivo); }
      return;
     }
   static datetime ultimoIntento = 0;
""")
t = sus(t, "   // v1.04: precargar", """   if(StdOro())
     {
      PrintFormat("%s v1.05: FTMO Standard fondeada, calendario hasta %s", _Symbol, TimeToString(STD_CAL_HASTA, TIME_DATE));
      if(TimeCurrent() > STD_CAL_HASTA - 45 * 86400) Avisar("el calendario de noticias caduca el " + TimeToString(STD_CAL_HASTA, TIME_DATE) + ": actualizar el EA");
     }
   // v1.04: precargar""")
t = sus(t, '"%s v1.04: precarga', '"%s v1.05: precarga')
(A / "ORB_EnJuego_v005.mq5").write_bytes(t.replace("\n", "\r\n").encode("utf8"))

# ---------------- v023 ----------------
t = (B / "v022_v004/ORB_US100_AGR_v022.mq5").read_bytes().decode("latin-1").replace("\r\n", "\n")
t = sus(t, "|  ORB_US100_AGR_v022.mq5 -", "|  ORB_US100_AGR_v023.mq5 -")
t = sus(t, "|  Version 0.22 AGR - 18/11/2026 ", "|  Version 0.23 AGR - 25/11/2026 ")
t = sus(t, "//  NOVEDADES v0.22 (18/11/2026)", """//  NOVEDADES v0.23 (25/11/2026) respecto a v0.22 - solo con InpStandardNews=true (fondeada FTMO Standard)
//  ------------------------------------------------------------------
//   - Dias de actas del FOMC: entre las 20:57:00 y las 20:57:30 (evento -180 s a -150 s) cierra si el
//     stop esta a menos de InpStdActasR R. Si no, mantiene.
//   - Ningun cierre del EA (frenos, objetivo, hora) dentro de la ventana de un evento restringido:
//     queda pendiente y se ejecuta al salir.
//   - Con InpStandardNews=true el cierre del FOMC cubre tambien 2021-2023.
//   Con InpStandardNews=false es identica a la v0.22 salvo la fecha FOMC 2027.12.08 -> 2027.11.17 (error de la v0.22).
//
//  NOVEDADES v0.22 (18/11/2026)""")
t = sus(t, '#property version   "0.22"', '#property version   "0.23"')
t = sus(t, '"ORB US100 v0.22 - v0.21 + filtro de volatilidad falla cerrado y avisos de fallos"', '"ORB US100 v0.23 - v0.22 + regla de noticias de la fondeada FTMO Standard"')
m = re.search(r"^input int    InpFomcServerHHMM.*\n", t, re.M)
t = sus(t, m.group(0), m.group(0) + INPUTS + "input double InpStdActasR         = 1.5;    // Actas del FOMC: cerrar si el stop esta a menos de X R\n")
t = sus(t, "datetime g_fomcDays[];\n", 'datetime g_fomcDays[];\nstring   g_pendClose = "";     // v0.23: cierre aplazado por la ventana de un evento restringido\n')
t = sus(t, "double RoundToTick(double price)\n", BLOQUE + """// Hora NY a partir del servidor (InpFomcServerHHMM = 14:00 de Nueva York)
datetime StdNY(datetime srv) { return srv - ((InpFomcServerHHMM / 100) * 3600 + (InpFomcServerHHMM % 100) * 60 - 14 * 3600); }
bool StdVentana(datetime srv) { return InpStandardNews && StdVentanaNY(StdNY(srv)); }

double RoundToTick(double price)
""")
t = sus(t, "void CloseAll(string why)\n{\n   DeletePending();\n", """void CloseAll(string why)
{
   DeletePending();
   if(StdVentana(TimeCurrent()))   // v0.23
   {
      if(HasPosition() && g_pendClose == "")
      {
         g_pendClose = why;
         PrintFormat("Cierre (%s) aplazado: ventana de evento restringido", why);
      }
      return;
   }
""")
t = sus(t, "      if(g_fomcDays[i] == g_curDay) return true;\n   return false;\n",
        "      if(g_fomcDays[i] == g_curDay) return true;\n   if(InpStandardNews && StdEn(STD_FOMC, g_curDay)) return true;   // v0.23\n   return false;\n")
t = sus(t, "   if(!InpNewsExit || MQLInfoInteger(MQL_TESTER)) return;\n   static", """   StdActasCheck(now);   // v0.23
   if(!InpNewsExit || MQLInfoInteger(MQL_TESTER)) return;
   static""")
t = sus(t, "// Cierra la posicion antes de noticias USD de alto impacto y del FOMC.\n", """// v0.23: actas del FOMC. De -180 s a -150 s cierra si el stop esta a menos de InpStdActasR R
void StdActasCheck(datetime now)
{
   if(!InpStandardNews || !StdEn(STD_ACTAS, g_curDay)) return;
   datetime ev = AtHHMM(g_curDay, InpFomcServerHHMM);
   if(now < ev - 180 || now >= ev - 150) return;
   double R = TradeRiskDist();
   bool cerca = false, hay = false;
   double peor = DBL_MAX;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong t = PositionGetTicket(i);
      if(t == 0 || !IsOurPosition()) continue;
      hay = true;
      bool   buy = PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY;
      double sl  = PositionGetDouble(POSITION_SL);
      double px  = buy ? SymbolInfoDouble(_Symbol, SYMBOL_BID) : SymbolInfoDouble(_Symbol, SYMBOL_ASK);
      // sin datos fiables (R o stop desconocidos) se cierra: es lo seguro para la cuenta
      double d = (R > 0 && sl > 0) ? (buy ? px - sl : sl - px) / R : 0;
      if(d < peor) peor = d;
      if(d < InpStdActasR) cerca = true;
   }
   if(!hay) return;
   static datetime logDia = 0;
   if(cerca || logDia != g_curDay)
   {
      logDia = g_curDay;
      PrintFormat("Actas FOMC %s: stop a %.2f R -> %s", TimeToString(now, TIME_DATE | TIME_SECONDS), peor, cerca ? "CIERRA" : "mantiene");
   }
   if(cerca) { d_newsexit++; CloseAll("antes de las actas FOMC"); }
}

// Cierra la posicion antes de noticias USD de alto impacto y del FOMC.
""")
t = sus(t, "   UpdateDay(now);\n\n   double eq", """   UpdateDay(now);
   if(g_pendClose != "" && !StdVentana(now))   // v0.23: cierre aplazado, ya fuera de la ventana
   {
      string w = g_pendClose;
      g_pendClose = "";
      if(HasPosition()) CloseAll(w + " (aplazado)");
   }

   double eq""")
t = sus(t, "   ArrayResize(g_fomcDays, ArraySize(FOMC_DATES));\n", """   if(InpStandardNews)
   {
      PrintFormat("ORB v0.23: FTMO Standard fondeada ACTIVA (actas < %.2f R), calendario hasta %s", InpStdActasR, TimeToString(STD_CAL_HASTA, TIME_DATE));
      if(InpStage != 2) Print("AVISO: InpStandardNews=true en una fase que no es la fondeada");
      if(TimeCurrent() > STD_CAL_HASTA - 45 * 86400) Push("El calendario de noticias caduca el " + TimeToString(STD_CAL_HASTA, TIME_DATE) + ": actualizar el EA");
   }
   ArrayResize(g_fomcDays, ArraySize(FOMC_DATES));
""")
t = sus(t, '"2027.09.15","2027.10.27","2027.12.08"', '"2027.09.15","2027.10.27","2027.11.17"')   # Fed: la ultima reunion de 2027 es el 16-17 de noviembre
(A / "ORB_US100_AGR_v023.mq5").write_bytes(t.replace("\n", "\r\n").encode("latin-1"))
print(len(ipc), len(pib), len(nfp), len(fomc), len(act))
