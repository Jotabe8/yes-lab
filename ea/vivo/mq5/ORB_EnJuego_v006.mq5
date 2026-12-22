//+------------------------------------------------------------------+
//| ORB_EnJuego_v006.mq5                                             |
//| ORB "en juego" en la apertura propia del mercado del gráfico.     |
//| Regla validada en Python: metodo/v13/PREREGISTRO_ORB_EN_JUEGO.md  |
//| (variante V2 rango). Una instancia por gráfico/símbolo:           |
//|   GER40.cash  zona 0 (Fráncfort) 9:00, salida 17:25               |
//|   UK100.cash  zona 1 (Londres)   8:00, salida 16:25               |
//|   JP225.cash  zona 2 (Tokio)     9:00, salida 15:25 (14:55 <2024-11-05) |
//|   XAUUSD      zona 3 (Nueva York) 8:20, salida 13:25              |
//|   USOIL.cash  zona 3 (Nueva York) 9:00, salida 14:25              |
//| Hora del servidor FTMO = Nueva York + 7 h (InpServidorMasNY).     |
//| v1.02 (16-11-2026): el oro no entra los dias de NFP (BLS,          |
//| InpFiltroNFP). Preregistro: PREREGISTRO_V2_ORO_SIN_NFP.md. Crudo fuera. |
//| v1.03: lotes <= InpMargenUsoPct del margen libre (FTMO Swing 1:15).|
//|        CSV en real: <EA>_<simbolo>_<cuenta>_ops.csv (varias cuentas). |
//| v1.04 (18-11-2026): solo robustez, la regla no cambia.            |
//|   - Precarga 90 dias de M1 al arrancar.                           |
//|   - Un fallo de datos (rango M1 incompleto, sin historia) ya no   |
//|     consume el dia: reintenta hasta 2 min tras el rango y, si no, |
//|     avisa por push.                                               |
//|   - Orden rechazada: push y hasta 3 intentos dentro de la ventana.|
//|   - Registra el recorte de lotes por margen y el fallo de         |
//|     OrderCalcProfit con su motivo real.                           |
//| v1.05 (25-11-2026): InpStandardNews (fondeada FTMO Standard):     |
//|   - Oro: no entra los dias de IPC ni de avance del PIB. Fuera del |
//|     calendario embebido no opera y avisa (falla cerrado).         |
//|   - Oro y US100: ningun cierre del EA dentro de la ventana de un  |
//|     evento restringido; se hace al salir de ella.                 |
//|   - Con InpStandardNews=false es identico a la v1.04.             |
//| v1.06 (20-12-2026): dias sin operar por cierre anticipado.        |
//|   FTMO no deja posiciones abiertas con el mercado cerrado (T&C    |
//|   5.15.2: cierre automatico de la cuenta). Los dias en que el     |
//|   simbolo cierra ANTES de la salida del EA no se entra:           |
//|   lista en el codigo por zona (Trading Update FTMO 17-12-2026) +  |
//|   InpDiasSinOperar. Si ya hubiera posicion abierta un dia de la   |
//|   lista (EA puesto tarde), se cierra al momento.                  |
//|   Todas las fechas son >= 2026-12-24: el backtest es identico.    |
//+------------------------------------------------------------------+
#property copyright "yes-lab"
#property version   "1.06"

#include <Trade/Trade.mqh>

//--- Mercado (hora LOCAL del mercado)
input int    InpZona             = 0;      // 0 Fráncfort, 1 Londres, 2 Tokio, 3 Nueva York
input int    InpAperturaHora     = 9;
input int    InpAperturaMin      = 0;
input int    InpSalidaHora       = 17;
input int    InpSalidaMin        = 25;
input int    InpFiltroNFP        = 2;      // v1.02: dias de NFP sin entrar: 0 = no, 1 = todos los simbolos, 2 = solo oro (XAU)
input bool   InpJP225Salida1525  = false;  // true en JP225: salida 15:25 desde 2024-11-05 (antes 14:55)
input int    InpServidorMasNY    = 7;      // horas que el servidor va por delante de Nueva York (FTMO: 7)
//--- Regla (no tocar: es la validada)
input int    InpRangoMin         = 10;     // minutos del rango de apertura
input double InpCuerpoMin        = 0.10;   // cuerpo mínimo / rango
input double InpStopATR          = 0.15;   // stop = x · ATR(14) de la sesión
input double InpUmbralRango      = 1.5;    // en juego si rango / media 14 días >= umbral
input int    InpDiasMedia        = 14;
//--- Riesgo
input double InpRiesgoPct        = 0.30;   // Riesgo por operación (% del balance)
input double InpLotesFijos       = 0.0;    // >0: lotes fijos (ignora el riesgo)
input double InpMargenUsoPct     = 95.0;   // v1.03: lotes <= este % del margen libre (0 = off)
//--- Límites de la cuenta (por debajo de los de FTMO, con margen por huecos)
input double InpPerdidaDiariaPct = 4.0;
input double InpPerdidaTotalPct  = 8.0;
input double InpBalanceInicial   = 0.0;    // 0 = el actual al arrancar
input double InpObjetivoPct      = 0.0;
input long   InpMagic            = 261301; // uno distinto por símbolo
input bool   InpRegistrarCSV     = true;
//--- Regla de noticias de la fondeada FTMO Standard (v1.05)
input bool   InpStandardNews     = false;  // true SOLO en la fondeada FTMO Standard (regla de noticias)
input string InpStdExtraNY       = "";     // Eventos restringidos extra, hora NY: AAAA.MM.DD HH:MM;...
//--- Festivos y cierres anticipados (v1.06)
input string InpDiasSinOperar    = "";     // Dias extra sin entrar, fecha LOCAL del mercado: AAAA.MM.DD,AAAA.MM.DD

CTrade trade;
string g_prefijo;
//--- v1.02: fechas de publicacion del Employment Situation (BLS), 8:30 NY. Fuente: bls.gov (16-11-2026)
string NFP_FECHAS =
   "2012.01.06,2012.02.03,2012.03.09,2012.04.06,2012.05.04,2012.06.01,2012.07.06,2012.08.03,2012.09.07,2012.10.05,2012.11.02,2012.12.07,"
   + "2013.01.04,2013.02.01,2013.03.08,2013.04.05,2013.05.03,2013.06.07,2013.07.05,2013.08.02,2013.09.06,2013.10.22,2013.11.08,2013.12.06,"
   + "2014.01.10,2014.02.07,2014.03.07,2014.04.04,2014.05.02,2014.06.06,2014.07.03,2014.08.01,2014.09.05,2014.10.03,2014.11.07,2014.12.05,"
   + "2015.01.09,2015.02.06,2015.03.06,2015.04.03,2015.05.08,2015.06.05,2015.07.02,2015.08.07,2015.09.04,2015.10.02,2015.11.06,2015.12.04,"
   + "2016.01.08,2016.02.05,2016.03.04,2016.04.01,2016.05.06,2016.06.03,2016.07.08,2016.08.05,2016.09.02,2016.10.07,2016.11.04,2016.12.02,"
   + "2017.01.06,2017.02.03,2017.03.10,2017.04.07,2017.05.05,2017.06.02,2017.07.07,2017.08.04,2017.09.01,2017.10.06,2017.11.03,2017.12.08,"
   + "2018.01.05,2018.02.02,2018.03.09,2018.04.06,2018.05.04,2018.06.01,2018.07.06,2018.08.03,2018.09.07,2018.10.05,2018.11.02,2018.12.07,"
   + "2019.01.04,2019.02.01,2019.03.08,2019.04.05,2019.05.03,2019.06.07,2019.07.05,2019.08.02,2019.09.06,2019.10.04,2019.11.01,2019.12.06,"
   + "2020.01.10,2020.02.07,2020.03.06,2020.04.03,2020.05.08,2020.06.05,2020.07.02,2020.08.07,2020.09.04,2020.10.02,2020.11.06,2020.12.04,"
   + "2021.01.08,2021.02.05,2021.03.05,2021.04.02,2021.05.07,2021.06.04,2021.07.02,2021.08.06,2021.09.03,2021.10.08,2021.11.05,2021.12.03,"
   + "2022.01.07,2022.02.04,2022.03.04,2022.04.01,2022.05.06,2022.06.03,2022.07.08,2022.08.05,2022.09.02,2022.10.07,2022.11.04,2022.12.02,"
   + "2023.01.06,2023.02.03,2023.03.10,2023.04.07,2023.05.05,2023.06.02,2023.07.07,2023.08.04,2023.09.01,2023.10.06,2023.11.03,2023.12.08,"
   + "2024.01.05,2024.02.02,2024.03.08,2024.04.05,2024.05.03,2024.06.07,2024.07.05,2024.08.02,2024.09.06,2024.10.04,2024.11.01,2024.12.06,"
   + "2025.01.10,2025.02.07,2025.03.07,2025.04.04,2025.05.02,2025.06.06,2025.07.03,2025.08.01,2025.09.05,2025.11.20,2025.12.16,2026.01.09,"
   + "2026.02.11,2026.03.06,2026.04.03,2026.05.08,2026.06.05,2026.07.02,2026.08.07,2026.09.04,2026.10.02,2026.11.06,2026.12.04,2027.01.08,"
   + "2027.02.05,2027.03.05,2027.04.02,2027.05.07,2027.06.04,2027.07.02,2027.08.06,2027.09.03,2027.10.08,2027.11.05,2027.12.03,";
bool AplicaNFP() { if(InpFiltroNFP == 0) return false; if(InpFiltroNFP == 1) return true; return StringFind(_Symbol, "XAU") >= 0 || StringFind(_Symbol, "GOLD") >= 0; }
bool EsNFP(datetime diaLocal) { return StringFind(NFP_FECHAS, TimeToString(diaLocal, TIME_DATE) + ",") >= 0; }

//+------------------------------------------------------------------+
//| FTMO STANDARD FONDEADA: eventos restringidos USD (US100, XAUUSD)  |
//| Lista FTMO (ftmo.com/en/faq/can-i-trade-news, 25-11-2026): Fed,   |
//| actas del FOMC, NFP, IPC y avance del PIB. Fechas de Nueva York.  |
//| Fuentes: bls.gov (IPC y NFP), bea.gov (PIB), federalreserve.gov   |
//| (FOMC y actas). Actas desde 2026.12.30: ESTIMADAS (reunion + 3    |
//| semanas), la Fed no las ha publicado. Oficial solo hasta fin 2027.|
//+------------------------------------------------------------------+
string STD_IPC =
   "2021.01.13,2021.02.10,2021.03.10,2021.04.13,2021.05.12,2021.06.10,2021.07.13,2021.08.11,2021.09.14,2021.10.13,2021.11.10,2021.12.10,"
   + "2022.01.12,2022.02.10,2022.03.10,2022.04.12,2022.05.11,2022.06.10,2022.07.13,2022.08.10,2022.09.13,2022.10.13,2022.11.10,2022.12.13,"
   + "2023.01.12,2023.02.14,2023.03.14,2023.04.12,2023.05.10,2023.06.13,2023.07.12,2023.08.10,2023.09.13,2023.10.12,2023.11.14,2023.12.12,"
   + "2024.01.11,2024.02.13,2024.03.12,2024.04.10,2024.05.15,2024.06.12,2024.07.11,2024.08.14,2024.09.11,2024.10.10,2024.11.13,2024.12.11,"
   + "2025.01.15,2025.02.12,2025.03.12,2025.04.10,2025.05.13,2025.06.11,2025.07.15,2025.08.12,2025.09.11,2025.10.24,2025.12.18,2026.01.13,"
   + "2026.02.13,2026.03.11,2026.04.10,2026.05.12,2026.06.10,2026.07.14,2026.08.12,2026.09.11,2026.10.14,2026.11.10,2026.12.10,2027.01.13,"
   + "2027.02.11,2027.03.10,2027.04.13,2027.05.12,2027.06.10,2027.07.14,2027.08.11,2027.09.14,2027.10.14,2027.11.10,2027.12.10,";
string STD_PIB =
   "2021.01.28,2021.04.29,2021.07.29,2021.10.28,2022.01.27,2022.04.28,2022.07.28,2022.10.27,2023.01.26,2023.04.27,2023.07.27,2023.10.26,"
   + "2024.01.25,2024.04.25,2024.07.25,2024.10.30,2025.01.30,2025.04.30,2025.07.30,2025.12.23,2026.02.20,2026.04.30,2026.07.30,2026.10.29,"
   + "2027.01.28,2027.04.29,2027.07.29,2027.10.28,";
string STD_NFP =
   "2021.01.08,2021.02.05,2021.03.05,2021.04.02,2021.05.07,2021.06.04,2021.07.02,2021.08.06,2021.09.03,2021.10.08,2021.11.05,2021.12.03,"
   + "2022.01.07,2022.02.04,2022.03.04,2022.04.01,2022.05.06,2022.06.03,2022.07.08,2022.08.05,2022.09.02,2022.10.07,2022.11.04,2022.12.02,"
   + "2023.01.06,2023.02.03,2023.03.10,2023.04.07,2023.05.05,2023.06.02,2023.07.07,2023.08.04,2023.09.01,2023.10.06,2023.11.03,2023.12.08,"
   + "2024.01.05,2024.02.02,2024.03.08,2024.04.05,2024.05.03,2024.06.07,2024.07.05,2024.08.02,2024.09.06,2024.10.04,2024.11.01,2024.12.06,"
   + "2025.01.10,2025.02.07,2025.03.07,2025.04.04,2025.05.02,2025.06.06,2025.07.03,2025.08.01,2025.09.05,2025.11.20,2025.12.16,2026.01.09,"
   + "2026.02.11,2026.03.06,2026.04.03,2026.05.08,2026.06.05,2026.07.02,2026.08.07,2026.09.04,2026.10.02,2026.11.06,2026.12.04,2027.01.08,"
   + "2027.02.05,2027.03.05,2027.04.02,2027.05.07,2027.06.04,2027.07.02,2027.08.06,2027.09.03,2027.10.08,2027.11.05,2027.12.03,";
string STD_FOMC =
   "2021.01.27,2021.03.17,2021.04.28,2021.06.16,2021.07.28,2021.09.22,2021.11.03,2021.12.15,2022.01.26,2022.03.16,2022.05.04,2022.06.15,"
   + "2022.07.27,2022.09.21,2022.11.02,2022.12.14,2023.02.01,2023.03.22,2023.05.03,2023.06.14,2023.07.26,2023.09.20,2023.11.01,2023.12.13,"
   + "2024.01.31,2024.03.20,2024.05.01,2024.06.12,2024.07.31,2024.09.18,2024.11.07,2024.12.18,2025.01.29,2025.03.19,2025.05.07,2025.06.18,"
   + "2025.07.30,2025.09.17,2025.10.29,2025.12.10,2026.01.28,2026.03.18,2026.04.29,2026.06.17,2026.07.29,2026.09.16,2026.10.28,2026.12.09,"
   + "2027.01.27,2027.03.17,2027.04.28,2027.06.09,2027.07.28,2027.09.15,2027.10.27,2027.11.17,";
string STD_ACTAS =
   "2021.01.06,2021.02.17,2021.04.07,2021.05.19,2021.07.07,2021.08.18,2021.10.13,2021.11.24,2022.01.05,2022.02.16,2022.04.06,2022.05.25,"
   + "2022.07.06,2022.08.17,2022.10.12,2022.11.23,2023.01.04,2023.02.22,2023.04.12,2023.05.24,2023.07.05,2023.08.16,2023.10.11,2023.11.21,"
   + "2024.01.03,2024.02.21,2024.04.10,2024.05.22,2024.07.03,2024.08.21,2024.10.09,2024.11.26,2025.01.08,2025.02.19,2025.04.09,2025.05.28,"
   + "2025.07.09,2025.08.20,2025.10.08,2025.11.19,2025.12.30,2026.02.18,2026.04.08,2026.05.20,2026.07.08,2026.08.19,2026.10.07,2026.11.18,"
   + "2026.12.30,2027.02.17,2027.04.07,2027.05.19,2027.06.30,2027.08.18,2027.10.06,2027.11.17,2027.12.08,";
#define STD_CAL_DESDE D'2021.01.01'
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
// v1.05: solo los simbolos que FTMO marca con USD (oro e indices de EE. UU.)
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

//--- v1.06: dias en que el simbolo cierra antes de la salida del EA (fecha LOCAL del mercado).
// Fuente: Trading Update FTMO 17-12-2026 (hora servidor) y calendarios de las bolsas para 2027.
//   Zona 0 GER40: cerrado 24 y 31-dic.  Zona 1 UK100: cierra 14:50 servidor (12:50 Londres) 24 y 31-dic.
//   Zona 2 JP225: sin cierre anticipado en su sesion.  Zona 3 oro: metales cierran 20:45 servidor
//   (13:45 NY) el 24-dic, solo 20 min tras la salida 13:25: no se entra por margen.
string FESTIVOS_Z0 = "2026.12.24,2026.12.31,2027.12.24,2027.12.31,";
string FESTIVOS_Z1 = "2026.12.24,2026.12.31,2027.12.24,2027.12.31,";
string FESTIVOS_Z2 = "";
string FESTIVOS_Z3 = "2026.12.24,";
// 2027: fechas habituales de Londres/Xetra; confirmar con el Trading Update de FTMO de diciembre de 2027.
bool DiaSinOperar(datetime diaLocal)
  {
   string f = TimeToString(diaLocal, TIME_DATE) + ",";
   string lista = InpZona == 0 ? FESTIVOS_Z0 : (InpZona == 1 ? FESTIVOS_Z1 : (InpZona == 2 ? FESTIVOS_Z2 : FESTIVOS_Z3));
   if(StringFind(lista, f) >= 0) return true;
   string extra = InpDiasSinOperar;
   StringReplace(extra, " ", "");
   return StringFind(extra + ",", f) >= 0;
  }

datetime g_dia = 0;
double g_baseDia = 0;
bool   g_paradoDia = false;
bool   g_paradoTotal = false;
int    g_opsHoy = 0;
double g_inicial = 0;
datetime g_diaLocalHecho = 0;   // fecha local del mercado ya evaluada (una señal al día)
string   g_falloDatos = "";      // v1.04: último fallo de datos del día en curso
int      g_intentos = 0;         // v1.04: intentos de orden del día
datetime g_diaIntentos = 0;

//+------------------------------------------------------------------+
//| Husos horarios                                                    |
//+------------------------------------------------------------------+
datetime Domingo(int anio, int mes, int n)   // n-ésimo domingo (n = -1: el último)
  {
   MqlDateTime s; ZeroMemory(s); s.year = anio; s.mon = mes; s.day = 1;
   datetime d = StructToTime(s);
   MqlDateTime x; TimeToStruct(d, x);
   int primero = 1 + (7 - x.day_of_week) % 7;
   if(n > 0) { s.day = primero + 7 * (n - 1); return StructToTime(s); }
   int dias = (mes == 2) ? 28 : ((mes == 4 || mes == 6 || mes == 9 || mes == 11) ? 30 : 31);
   int u = primero; while(u + 7 <= dias) u += 7;
   s.day = u; return StructToTime(s);
  }
bool VeranoUSA(datetime utc)
  {
   MqlDateTime t; TimeToStruct(utc, t);
   datetime ini = Domingo(t.year, 3, 2) + 7 * 3600, fin = Domingo(t.year, 11, 1) + 6 * 3600;
   return utc >= ini && utc < fin;
  }
bool VeranoUE(datetime utc)
  {
   MqlDateTime t; TimeToStruct(utc, t);
   datetime ini = Domingo(t.year, 3, -1) + 3600, fin = Domingo(t.year, 10, -1) + 3600;
   return utc >= ini && utc < fin;
  }
int DesfaseNY(datetime utc) { return VeranoUSA(utc) ? -4 : -5; }
int DesfaseZona(datetime utc)
  {
   if(InpZona == 0) return VeranoUE(utc) ? 2 : 1;
   if(InpZona == 1) return VeranoUE(utc) ? 1 : 0;
   if(InpZona == 2) return 9;
   return DesfaseNY(utc);
  }
datetime ServidorAUtc(datetime srv)
  {
   datetime g = srv - 3 * 3600;                       // verano de EE. UU.: NY = UTC-4
   if(VeranoUSA(g)) return g;
   return srv - 2 * 3600;                             // invierno: NY = UTC-5
  }
datetime UtcAServidor(datetime utc) { return utc + (DesfaseNY(utc) + InpServidorMasNY) * 3600; }
datetime LocalAServidor(datetime local)
  {
   datetime utc = local - DesfaseZona(local - 3600 * 2) * 3600;
   utc = local - DesfaseZona(utc) * 3600;
   return UtcAServidor(utc);
  }
datetime DiaLocalDe(datetime srv)
  {
   datetime utc = ServidorAUtc(srv);
   datetime loc = utc + DesfaseZona(utc) * 3600;
   return loc - (loc % 86400);
  }
int SalidaMinutos(datetime diaLocal)
  {
   if(InpJP225Salida1525)
     {
      MqlDateTime c; ZeroMemory(c); c.year = 2024; c.mon = 11; c.day = 5;
      return diaLocal < StructToTime(c) ? 14 * 60 + 55 : 15 * 60 + 25;
     }
   return InpSalidaHora * 60 + InpSalidaMin;
  }

//+------------------------------------------------------------------+
//| Datos de una sesión (en M1)                                       |
//+------------------------------------------------------------------+
bool Sesion(datetime diaLocal, double &h, double &l, double &c, double &rh, double &rl, double &ro, double &rc, int &nr)
  {
   int a0 = InpAperturaHora * 60 + InpAperturaMin;
   datetime ini = LocalAServidor(diaLocal + a0 * 60);
   datetime fin = LocalAServidor(diaLocal + SalidaMinutos(diaLocal) * 60);
   datetime finR = LocalAServidor(diaLocal + (a0 + InpRangoMin) * 60);
   MqlRates r[];
   int n = CopyRates(_Symbol, PERIOD_M1, ini, fin - 1, r);
   if(n < 60) return false;
   h = -DBL_MAX; l = DBL_MAX; rh = -DBL_MAX; rl = DBL_MAX; nr = 0; ro = 0; rc = 0;
   for(int i = 0; i < n; i++)
     {
      h = MathMax(h, r[i].high); l = MathMin(l, r[i].low);
      if(r[i].time < finR)
        {
         if(nr == 0) ro = r[i].open;
         rc = r[i].close; rh = MathMax(rh, r[i].high); rl = MathMin(rl, r[i].low); nr++;
        }
     }
   c = r[n - 1].close;
   return nr >= 7;
  }

// ATR(14) de sesión y media del rango de apertura de los días válidos anteriores
bool Historia(datetime hoyLocal, double &atr, double &mediaRango)
  {
   double H[], L[], C[], R[];
   int k = 0;
   ArrayResize(H, InpDiasMedia + 1); ArrayResize(L, InpDiasMedia + 1); ArrayResize(C, InpDiasMedia + 1); ArrayResize(R, InpDiasMedia + 1);
   for(int d = 1; d <= 60 && k < InpDiasMedia + 1; d++)
     {
      datetime dl = hoyLocal - d * 86400;
      MqlDateTime t; TimeToStruct(dl, t);
      if(t.day_of_week == 0 || t.day_of_week == 6) continue;
      double h, l, c, rh, rl, ro, rc; int nr;
      if(!Sesion(dl, h, l, c, rh, rl, ro, rc, nr)) continue;
      H[k] = h; L[k] = l; C[k] = c; R[k] = rh - rl; k++;          // k = 0 es el día más reciente
     }
   if(k < InpDiasMedia + 1) return false;
   double sTR = 0, sR = 0;
   for(int i = 0; i < InpDiasMedia; i++)
     {
      double pc = C[i + 1];
      sTR += MathMax(H[i] - L[i], MathMax(MathAbs(H[i] - pc), MathAbs(L[i] - pc)));
      sR  += R[i];
     }
   atr = sTR / InpDiasMedia; mediaRango = sR / InpDiasMedia;
   return atr > 0 && mediaRango > 0;
  }

//+------------------------------------------------------------------+
//| Señal: +1/-1 una vez al día al cerrar el rango; sl en precio      |
//+------------------------------------------------------------------+
int Senal(double &sl, string &nota)
  {
   datetime ahora = TimeCurrent();
   datetime hoy = DiaLocalDe(ahora);
   if(hoy == g_diaLocalHecho) return 0;
   MqlDateTime t; TimeToStruct(hoy, t);
   if(t.day_of_week == 0 || t.day_of_week == 6) return 0;
   int a0 = InpAperturaHora * 60 + InpAperturaMin;
   datetime finR = LocalAServidor(hoy + (a0 + InpRangoMin) * 60);
   datetime salida = LocalAServidor(hoy + SalidaMinutos(hoy) * 60);
   if(ahora < finR) return 0;
   if(g_diaIntentos != hoy) { g_diaIntentos = hoy; g_intentos = 0; g_falloDatos = ""; }
   if(StdOro())   // v1.05: fondeada Standard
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
   if(AplicaNFP() && EsNFP(hoy)) { g_diaLocalHecho = hoy; nota = "NFP: hoy no opera"; return 0; }   // v1.02
   if(DiaSinOperar(hoy)) { g_diaLocalHecho = hoy; nota = "festivo/cierre anticipado: hoy no opera"; return 0; }   // v1.06
   if(ahora >= finR + 120 || ahora >= salida - 600)
     {
      g_diaLocalHecho = hoy;                  // v1.04: el día se cierra aquí, no antes
      if(g_falloDatos != "")
        {
         nota = "tarde tras FALLO DE DATOS: " + g_falloDatos;
         Avisar("hoy no opera: FALLO DE DATOS (" + g_falloDatos + ")");
        }
      else if(g_intentos > 0)
        {
         nota = StringFormat("tarde tras %d intentos de orden rechazados", g_intentos);
         Avisar(nota);
        }
      else nota = "tarde";
      return 0;
     }
   static datetime ultimo = 0;               // v1.04: reintentos de datos como mucho una vez por segundo
   if(ahora == ultimo) return 0;
   ultimo = ahora;
   // rango de hoy
   datetime ini = LocalAServidor(hoy + a0 * 60);
   MqlRates r[];
   ResetLastError();
   int n = CopyRates(_Symbol, PERIOD_M1, ini, finR - 1, r);
   if(n < 7)
     {
      string f = StringFormat("rango M1 incompleto (%d velas, error %d)", n, GetLastError());
      if(f != g_falloDatos) PrintFormat("%s %s: %s, reintento", _Symbol, TimeToString(hoy, TIME_DATE), f);
      g_falloDatos = f;
      return 0;
     }
   double O = r[0].open, C = r[n - 1].close, H = -DBL_MAX, L = DBL_MAX;
   for(int i = 0; i < n; i++) { H = MathMax(H, r[i].high); L = MathMin(L, r[i].low); }
   if(H - L <= 0 || MathAbs(C - O) < InpCuerpoMin * (H - L)) { g_diaLocalHecho = hoy; nota = "cuerpo pequeño"; return 0; }
   double atr, media;
   ResetLastError();
   if(!Historia(hoy, atr, media))
     {
      string f = StringFormat("sin historia M1 de %d sesiones (error %d)", InpDiasMedia + 1, GetLastError());
      if(f != g_falloDatos) PrintFormat("%s %s: %s, reintento", _Symbol, TimeToString(hoy, TIME_DATE), f);
      g_falloDatos = f;
      return 0;
     }
   g_falloDatos = "";
   double rr = (H - L) / media;
   nota = StringFormat("rrango %.2f atr %.2f", rr, atr);
   if(rr < InpUmbralRango) { g_diaLocalHecho = hoy; return 0; }
   if(g_intentos >= 3) { g_diaLocalHecho = hoy; nota += " | 3 intentos de orden rechazados"; return 0; }
   int dir = C > O ? 1 : -1;
   double p = dir > 0 ? SymbolInfoDouble(_Symbol, SYMBOL_ASK) : SymbolInfoDouble(_Symbol, SYMBOL_BID);
   sl = NormalizeDouble(p - dir * InpStopATR * atr, _Digits);
   return dir;
  }

//+------------------------------------------------------------------+
int OnInit()
  {
   trade.SetExpertMagicNumber(InpMagic);
   trade.SetDeviationInPoints(50);
   g_prefijo = StringFormat("oej_%I64d_%I64d_%s_", AccountInfoInteger(ACCOUNT_LOGIN), InpMagic, _Symbol);
   g_inicial = InpBalanceInicial > 0 ? InpBalanceInicial : CargarGV("inicial", AccountInfoDouble(ACCOUNT_BALANCE));
   GuardarGV("inicial", g_inicial);
   g_paradoTotal = CargarGV("parado_total", 0) > 0;
   g_diaLocalHecho = (datetime)CargarGV("dia_local_hecho", 0);
   NuevoDiaSiToca();
   if(StdOro())
     {
      PrintFormat("%s v1.05: FTMO Standard fondeada, calendario hasta %s", _Symbol, TimeToString(STD_CAL_HASTA, TIME_DATE));
      if(TimeCurrent() > STD_CAL_HASTA - 45 * 86400) Avisar("el calendario de noticias caduca el " + TimeToString(STD_CAL_HASTA, TIME_DATE) + ": actualizar el EA");
     }
   // v1.04: precargar el M1 de 90 días (la media de 14 sesiones mira hasta 60 días atrás)
   MqlRates pre[];
   ResetLastError();
   int np = CopyRates(_Symbol, PERIOD_M1, TimeCurrent() - 90 * 86400, TimeCurrent(), pre);
   PrintFormat("%s v1.06: precarga M1 %d velas (error %d, sincronizado %d)", _Symbol, np, GetLastError(),
               (int)SeriesInfoInteger(_Symbol, PERIOD_M1, SERIES_SYNCHRONIZED));
   return INIT_SUCCEEDED;
  }

void OnTick()
  {
   NuevoDiaSiToca();
   if(!ComprobarLimites()) return;
   datetime ahora = TimeCurrent();
   datetime hoy = DiaLocalDe(ahora);
   datetime salida = LocalAServidor(hoy + SalidaMinutos(hoy) * 60);
   ulong ticket = PosicionPropia();
   if(ticket != 0)
     {
      datetime abierta = (datetime)PositionGetInteger(POSITION_TIME);
      if(ahora >= salida || DiaLocalDe(abierta) != hoy) CerrarTodo("salida horaria");
      else if(DiaSinOperar(hoy)) CerrarTodo("festivo/cierre anticipado");   // v1.06
      return;
     }
   double sl; string nota = "";
   int dir = Senal(sl, nota);
   if(nota != "") PrintFormat("%s %s: %s", _Symbol, TimeToString(hoy, TIME_DATE), nota);
   if(dir == 0) { if(g_diaLocalHecho == hoy) GuardarGV("dia_local_hecho", (double)g_diaLocalHecho); return; }
   double precio = dir > 0 ? SymbolInfoDouble(_Symbol, SYMBOL_ASK) : SymbolInfoDouble(_Symbol, SYMBOL_BID);
   double lotes = Lotes(dir, precio, sl);
   if(lotes <= 0) { g_diaLocalHecho = hoy; GuardarGV("dia_local_hecho", (double)g_diaLocalHecho); return; }   // Lotes() ya dijo el motivo
   g_intentos++;
   bool ok = dir > 0 ? trade.Buy(lotes, _Symbol, 0, sl, 0, "ORB en juego")
                     : trade.Sell(lotes, _Symbol, 0, sl, 0, "ORB en juego");
   if(ok && trade.ResultRetcode() == TRADE_RETCODE_DONE)
     {
      g_opsHoy++; GuardarGV("ops_hoy", g_opsHoy);
      g_diaLocalHecho = hoy; GuardarGV("dia_local_hecho", (double)g_diaLocalHecho);
     }
   else   // v1.04: aviso y reintento en el siguiente tick (hasta 3 intentos, dentro de la ventana de 2 min)
     {
      string m = StringFormat("ORDEN RECHAZADA (intento %d/3): retcode %u %s, lotes %.2f, sl %s", g_intentos,
                              trade.ResultRetcode(), trade.ResultRetcodeDescription(), lotes, DoubleToString(sl, _Digits));
      if(g_intentos >= 3) { Avisar(m); g_diaLocalHecho = hoy; GuardarGV("dia_local_hecho", (double)g_diaLocalHecho); }
      else Print(m);
     }
  }

//+------------------------------------------------------------------+
double Lotes(int dir, double precio, double sl)
  {
   double paso = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP);
   double minL = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
   double maxL = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MAX);
   double lotes = InpLotesFijos;
   if(lotes <= 0)
     {
      double perdida1 = 0;
      ENUM_ORDER_TYPE tipo = dir > 0 ? ORDER_TYPE_BUY : ORDER_TYPE_SELL;
      ResetLastError();
      if(!OrderCalcProfit(tipo, _Symbol, 1.0, precio, sl, perdida1) || perdida1 >= 0)
        { PrintFormat("%s: hoy no opera: OrderCalcProfit falló (pérdida/lote %.2f, error %d)", _Symbol, perdida1, GetLastError()); return 0; }
      double riesgo = AccountInfoDouble(ACCOUNT_BALANCE) * InpRiesgoPct / 100.0;
      lotes = riesgo / -perdida1;
     }
   double mpl = 0;   // v1.03: tope por margen libre
   if(InpMargenUsoPct > 0 && OrderCalcMargin(dir > 0 ? ORDER_TYPE_BUY : ORDER_TYPE_SELL, _Symbol, 1.0, precio, mpl) && mpl > 0)
     {
      double capM = AccountInfoDouble(ACCOUNT_MARGIN_FREE) * InpMargenUsoPct / 100.0 / mpl;
      if(lotes > capM) { PrintFormat("%s v1.04 margen: lotes %.2f -> %.2f", _Symbol, lotes, capM); lotes = capM; }   // v1.04: queda registrado
     }
   lotes = MathFloor(lotes / paso) * paso;  // hacia abajo: nunca arriesgar de más
   if(lotes < minL) { PrintFormat("%s: hoy no opera: lotes %.3f < mínimo %.2f (stop ancho o sin margen)", _Symbol, lotes, minL); return 0; }
   return NormalizeDouble(MathMin(lotes, maxL), 2);
  }

//+------------------------------------------------------------------+
//| Día de servidor, base diaria y límites (estado persistente)       |
//+------------------------------------------------------------------+
void NuevoDiaSiToca()
  {
   datetime ahora = TimeCurrent();
   datetime dia = ahora - (ahora % 86400);
   if(dia == g_dia) return;
   g_dia = dia;
   if((datetime)CargarGV("dia", 0) == dia)   // reinicio dentro del mismo día: recuperar
     {
      g_baseDia = CargarGV("base_dia", AccountInfoDouble(ACCOUNT_BALANCE));
      g_paradoDia = CargarGV("parado_dia", 0) > 0;
      g_opsHoy = (int)CargarGV("ops_hoy", 0);
     }
   else
     {
      g_baseDia = MathMax(AccountInfoDouble(ACCOUNT_BALANCE), AccountInfoDouble(ACCOUNT_EQUITY));
      g_paradoDia = false;
      g_opsHoy = 0;
      GuardarGV("dia", (double)dia);
      GuardarGV("base_dia", g_baseDia);
      GuardarGV("parado_dia", 0);
      GuardarGV("ops_hoy", 0);
     }
  }

bool ComprobarLimites()
  {
   double eq = AccountInfoDouble(ACCOUNT_EQUITY);
   if(!g_paradoTotal && eq <= g_inicial * (1 - InpPerdidaTotalPct / 100.0))
     {
      g_paradoTotal = true;
      GuardarGV("parado_total", 1);
      Avisar("Corte TOTAL alcanzado: EA parado hasta revisión manual");
     }
   if(!g_paradoTotal && InpObjetivoPct > 0 && eq >= g_inicial * (1 + InpObjetivoPct / 100.0))
     {
      g_paradoTotal = true;
      GuardarGV("parado_total", 1);
      Avisar("Objetivo del reto alcanzado: EA parado");
     }
   // FTMO mide la pérdida diaria como % del balance INICIAL desde el balance del inicio del día
   if(!g_paradoDia && eq <= g_baseDia - g_inicial * InpPerdidaDiariaPct / 100.0)
     {
      g_paradoDia = true;
      GuardarGV("parado_dia", 1);
      Avisar("Corte DIARIO alcanzado: sin operar hasta mañana");
     }
   if(g_paradoDia || g_paradoTotal)
     {
      CerrarTodo("límite de la cuenta");
      return false;
     }
   return true;
  }

//+------------------------------------------------------------------+
//| Utilidades                                                        |
//+------------------------------------------------------------------+
ulong PosicionPropia()
  {
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      if(tk != 0 && PositionGetString(POSITION_SYMBOL) == _Symbol && PositionGetInteger(POSITION_MAGIC) == InpMagic)
         return tk;
     }
   return 0;
  }

void CerrarTodo(string motivo)
  {
   if(StdAfectado() && StdVentanaNY(StdNY(TimeCurrent())))   // v1.05: ningun cierre en la ventana; se reintenta al salir
     {
      static datetime avisado = 0;
      if(PosicionPropia() != 0 && TimeCurrent() - avisado > 600)
        { avisado = TimeCurrent(); PrintFormat("%s: cierre aplazado por evento restringido (%s)", _Symbol, motivo); }
      return;
     }
   static datetime ultimoIntento = 0;
   if(TimeCurrent() - ultimoIntento < 1) return;   // reintento como mucho una vez por segundo
   ultimoIntento = TimeCurrent();
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      if(tk != 0 && PositionGetString(POSITION_SYMBOL) == _Symbol && PositionGetInteger(POSITION_MAGIC) == InpMagic)
         if(!trade.PositionClose(tk))
            PrintFormat("No se pudo cerrar %I64u (%s): %d", tk, motivo, trade.ResultRetcode());
     }
  }

bool VelaNueva()
  {
   static datetime ultima = 0;
   datetime v = iTime(_Symbol, PERIOD_CURRENT, 0);
   if(v == ultima) return false;
   ultima = v;
   return true;
  }

void Avisar(string texto)
  {
   Print(texto);
   if(!MQLInfoInteger(MQL_TESTER)) { Alert(texto); SendNotification(_Symbol + ": " + texto); }
  }

double CargarGV(string clave, double defecto)
  {
   string n = g_prefijo + clave;
   return GlobalVariableCheck(n) ? GlobalVariableGet(n) : defecto;
  }

void GuardarGV(string clave, double valor) { GlobalVariableSet(g_prefijo + clave, valor); }

//+------------------------------------------------------------------+
//| Registro de operaciones cerradas para comparar con Python:        |
//| Common/Files/<EA>_<símbolo>[_<cuenta> en real]_ops.csv           |
//+------------------------------------------------------------------+
void OnTradeTransaction(const MqlTradeTransaction &trans, const MqlTradeRequest &req, const MqlTradeResult &res)
  {
   if(!InpRegistrarCSV || trans.type != TRADE_TRANSACTION_DEAL_ADD) return;
   if(!HistoryDealSelect(trans.deal)) return;
   if(HistoryDealGetInteger(trans.deal, DEAL_MAGIC) != InpMagic) return;
   if(HistoryDealGetInteger(trans.deal, DEAL_ENTRY) != DEAL_ENTRY_OUT) return;
   // Datos de la salida antes de HistorySelectByPosition (cambia la selección del historial)
   datetime cierre = (datetime)HistoryDealGetInteger(trans.deal, DEAL_TIME);
   long     pos    = HistoryDealGetInteger(trans.deal, DEAL_POSITION_ID);
   bool     largo  = HistoryDealGetInteger(trans.deal, DEAL_TYPE) == DEAL_TYPE_SELL;
   double   vol    = HistoryDealGetDouble(trans.deal, DEAL_VOLUME);
   double   precio = HistoryDealGetDouble(trans.deal, DEAL_PRICE);
   double   benef  = HistoryDealGetDouble(trans.deal, DEAL_PROFIT);
   double   comi   = HistoryDealGetDouble(trans.deal, DEAL_COMMISSION);
   double   swap   = HistoryDealGetDouble(trans.deal, DEAL_SWAP);
   // Entrada de la misma posición: hora, precio y stop inicial, para calcular R igual que Python
   // (metodo/comparar_ops.py empareja operación a operación con esto)
   datetime apertura = 0;
   double   p_ent = 0, sl_ini = 0;
   if(HistorySelectByPosition(pos))
      for(int i = 0; i < HistoryDealsTotal(); i++)
        {
         ulong d = HistoryDealGetTicket(i);
         if(HistoryDealGetInteger(d, DEAL_ENTRY) != DEAL_ENTRY_IN) continue;
         apertura = (datetime)HistoryDealGetInteger(d, DEAL_TIME);
         p_ent    = HistoryDealGetDouble(d, DEAL_PRICE);
         sl_ini   = HistoryDealGetDouble(d, DEAL_SL);
         break;
        }
   double riesgo = (sl_ini > 0 && p_ent > 0) ? MathAbs(p_ent - sl_ini) : 0;
   double r = (riesgo > 0) ? (largo ? precio - p_ent : p_ent - precio) / riesgo : 0;
   if(riesgo <= 0) PrintFormat("CSV: posición %I64d sin stop en la entrada, r_bruto = 0", pos);
   string nombre = MQLInfoString(MQL_PROGRAM_NAME) + "_" + _Symbol + (MQLInfoInteger(MQL_TESTER) ? "" : "_" + IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN))) + "_ops.csv";   // v1.03: n.º de cuenta en real
   int f = FileOpen(nombre, FILE_READ | FILE_WRITE | FILE_CSV | FILE_COMMON | FILE_ANSI, ';');
   if(f == INVALID_HANDLE) return;
   // Columnas nuevas al final (14-11-2026): borra un CSV antiguo antes de un backtest nuevo
   if(FileSize(f) == 0) FileWrite(f, "cierre", "posicion", "tipo", "volumen", "precio", "beneficio", "comision", "swap",
                                  "apertura", "precio_entrada", "sl_inicial", "r_bruto");
   FileSeek(f, 0, SEEK_END);
   FileWrite(f, TimeToString(cierre, TIME_DATE | TIME_SECONDS), pos, largo ? "cierra_largo" : "cierra_corto",
             vol, precio, benef, comi, swap,
             TimeToString(apertura, TIME_DATE | TIME_SECONDS), DoubleToString(p_ent, _Digits),
             DoubleToString(sl_ini, _Digits), DoubleToString(r, 3));
   FileClose(f);
  }
//+------------------------------------------------------------------+
