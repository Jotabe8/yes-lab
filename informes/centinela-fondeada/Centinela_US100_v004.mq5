//+------------------------------------------------------------------+
//| Centinela_US100_v004.mq5                                        |
//| Tendencia intradía con banda de ruido y recorrido limpio (M5).    |
//| Regla congelada: sentry/01-ruido-limpio/PREREGISTRO.md            |
//| Hora del servidor = Nueva York + 7 h. Solo laboratorio/demo.      |
//| v2: filtro de noticias FTMO (Fed y actas, 14:00 NY) y registro    |
//| del deslizamiento de entrada y de stop. La señal no cambia.       |
//| v3 (20-12-2026): riesgo por tramos de pérdida (InpTramos). Con el |
//| balance por debajo del inicial en InpTramo1Pct baja al            |
//| InpTramo1Riesgo; en InpTramo2Pct al InpTramo2Riesgo. Al recuperar |
//| vuelve solo. La parada total sigue en InpPerdidaTotalPct y el     |
//| corte diario no cambia. Con InpTramos=false es idéntico a v2.     |
//| v4 (22-12-2026): apta para fondeada. Ventana de noticias          |
//| ajustable (InpVentanaMin: 2 = FTMO, 5 = FundingPips) y noticias   |
//| extra a cualquier hora (InpNoticiasExtra, hora NY). Un retiro o   |
//| ingreso ya no cuenta como pérdida del día (AjustarRetiros). Sin   |
//| operar el 17-03-2027 por defecto. Con InpVentanaMin=2, sin extras |
//| y sin fechas sin operar, da las mismas operaciones que v3.        |
//+------------------------------------------------------------------+
#property copyright "yes-lab"
#property version   "4.00"
#property strict

#include <Trade/Trade.mqh>

input group "Gestión de riesgo"
input double InpRiesgoPct        = 0.5;    // Riesgo por operación (% del balance)
input double InpLotesFijos       = 0.0;    // >0: lotes fijos (ignora el riesgo)
input double InpPerdidaDiariaPct = 4.0;    // Corte diario interno (% del inicial)
input double InpPerdidaTotalPct  = 8.0;    // Corte total interno (% del inicial)
input double InpBalanceInicial   = 0.0;    // Balance inicial (0 = el actual al arrancar)
input double InpObjetivoPct      = 0.0;    // >0: para al llegar al objetivo del reto
input double InpMaxSpreadPuntos  = 0;      // >0: no abre si el spread supera estos puntos
input bool   InpTramos           = true;   // v3: bajar el riesgo por tramos de pérdida en vez de parar
input double InpTramo1Pct        = 4.0;    // Pérdida desde el inicial (%) para el tramo 1
input double InpTramo1Riesgo     = 0.5;    // Riesgo por operación en el tramo 1 (%)
input double InpTramo2Pct        = 6.0;    // Pérdida desde el inicial (%) para el tramo 2
input double InpTramo2Riesgo     = 0.25;   // Riesgo por operación en el tramo 2 (%)
input group "Horarios de operación (Nueva York)"
input int    InpDesfaseNY        = 7;      // Horas del servidor por delante de Nueva York
input string InpDiasSinOperar    = "2027.03.17"; // Fechas extra sin operar: 2025.01.09,2026.04.03
input group "Parámetros de la señal"
input int    InpMedia            = 16;     // Media simple (velas M5)
input int    InpRuptura          = 8;      // Máximo/mínimo de las N velas anteriores
input int    InpVelasEficiencia  = 20;     // Velas de la eficiencia de Kaufman
input double InpEficiencia       = 0.40;   // Eficiencia mínima
input int    InpDiasBanda        = 14;     // Sesiones de la banda de ruido
input int    InpATR              = 14;     // Periodo del ATR (Wilder)
input double InpStopATR          = 2.0;    // Stop inicial (ATR)
input double InpTrailATR         = 3.5;    // Trailing (ATR de la entrada); 0 = sin trailing
input group "Noticias (cuenta FTMO Standard)"
input bool   InpNoticiasFTMO     = true;   // Fuera del mercado en decisiones y actas de la Fed (14:00 NY)
input string InpFedExtra         = "";     // Fechas extra de la Fed: 2026.12.17,2027.01.05
input string InpNoticiasExtra    = "";     // v4: noticias extra, hora NY: 2027.01.05 10:00;2027.01.06 09:45
input int    InpVentanaMin       = 2;      // v4: minutos sin órdenes antes y después (FTMO 2, FundingPips 5)
input group "Identificación y registro"
input long   InpMagic            = 260101; // Número mágico
input bool   InpRegistrarCSV     = true;   // Guarda las operaciones en Common/Files

#define VELA_SEG   300
#define INI_MIN    420     // 07:00 NY: primera vela de los indicadores
#define APER_MIN   570     // 09:30 NY
#define SALIDA_MIN 955     // 15:55 NY
#define N_VELAS    108     // velas M5 de 07:00 a 16:00
#define K_APER     30      // índice de la vela de las 09:30
#define N_SESION   78

#define NOTICIA_MIN 840    // 14:00 NY
#define CAL_HASTA  D'2027.12.31'

// Eventos restringidos por FTMO que caen dentro del horario del EA (fecha de Nueva York).
// NFP, IPC y avance del PIB salen a las 08:30 NY, antes de la primera entrada (09:40): no hacen falta.
// Mismo calendario que ORB v024. Las actas desde 2026.12.30 son fechas ESTIMADAS.
string g_fomc =
   "2021.01.27,2021.03.17,2021.04.28,2021.06.16,2021.07.28,2021.09.22,2021.11.03,2021.12.15,2022.01.26,2022.03.16,2022.05.04,2022.06.15,"
   + "2022.07.27,2022.09.21,2022.11.02,2022.12.14,2023.02.01,2023.03.22,2023.05.03,2023.06.14,2023.07.26,2023.09.20,2023.11.01,2023.12.13,"
   + "2024.01.31,2024.03.20,2024.05.01,2024.06.12,2024.07.31,2024.09.18,2024.11.07,2024.12.18,2025.01.29,2025.03.19,2025.05.07,2025.06.18,"
   + "2025.07.30,2025.09.17,2025.10.29,2025.12.10,2026.01.28,2026.03.18,2026.04.29,2026.06.17,2026.07.29,2026.09.16,2026.10.28,2026.12.09,"
   + "2027.01.27,2027.03.17,2027.04.28,2027.06.09,2027.07.28,2027.09.15,2027.10.27,2027.11.17,";
string g_actas =
   "2021.01.06,2021.02.17,2021.04.07,2021.05.19,2021.07.07,2021.08.18,2021.10.13,2021.11.24,2022.01.05,2022.02.16,2022.04.06,2022.05.25,"
   + "2022.07.06,2022.08.17,2022.10.12,2022.11.23,2023.01.04,2023.02.22,2023.04.12,2023.05.24,2023.07.05,2023.08.16,2023.10.11,2023.11.21,"
   + "2024.01.03,2024.02.21,2024.04.10,2024.05.22,2024.07.03,2024.08.21,2024.10.09,2024.11.26,2025.01.08,2025.02.19,2025.04.09,2025.05.28,"
   + "2025.07.09,2025.08.20,2025.10.08,2025.11.19,2025.12.30,2026.02.18,2026.04.08,2026.05.20,2026.07.08,2026.08.19,2026.10.07,2026.11.18,"
   + "2026.12.30,2027.02.17,2027.04.07,2027.05.19,2027.06.30,2027.08.18,2027.10.06,2027.11.17,2027.12.08,";

CTrade   trade;
string   g_prefijo;
datetime g_dia = 0;
double   g_baseDia = 0, g_inicial = 0;
bool     g_paradoDia = false, g_paradoTotal = false;
int      g_opsHoy = 0;
int      g_noticias[];          // v4: minutos NY de las noticias de hoy
datetime g_tBase = 0;           // v4: momento en que se tomó la base del día
double   g_ajuste = 0;          // v4: retiros/ingresos de hoy ya sumados a la base
datetime g_diaHist = 0;         // día para el que vale la historia precalculada
double   g_banda[N_SESION];     // media de |mov. desde la apertura| por hora
double   g_atrPrevio = 0;       // ATR al acabar la última sesión válida

//+------------------------------------------------------------------+
int OnInit()
  {
   if(_Period != PERIOD_M5) { Print("Usar en M5"); return INIT_PARAMETERS_INCORRECT; }
   if(InpStopATR <= 0 || InpMedia < 1 || InpRuptura < 1 || InpDiasBanda < 1 || InpATR < 1 || InpVelasEficiencia < 1) return INIT_PARAMETERS_INCORRECT;
   if(AccountInfoDouble(ACCOUNT_BALANCE) <= 0) { Print("Cuenta sin balance o sin conexión: vuelve a cargar el EA"); return INIT_FAILED; }
   if(InpVentanaMin < 0 || InpVentanaMin > 30) { Print("InpVentanaMin entre 0 y 30"); return INIT_PARAMETERS_INCORRECT; }
   if(!NoticiasExtraValidas()) return INIT_PARAMETERS_INCORRECT;
   // El .set admite 255 caracteres por línea: con 238 o más en la lista, lo más probable es que llegue cortada
   if(StringLen(InpNoticiasExtra) >= 238) Avisar("InpNoticiasExtra puede venir cortada (máx. 14 noticias): revisar la última leída");
   trade.SetExpertMagicNumber(InpMagic);
   trade.SetDeviationInPoints(50);
   trade.SetTypeFillingBySymbol(_Symbol);
   g_prefijo = StringFormat("cn_%I64d_%I64d_%s_", AccountInfoInteger(ACCOUNT_LOGIN), InpMagic, _Symbol);
   g_inicial = InpBalanceInicial > 0 ? InpBalanceInicial : CargarGV("inicial", AccountInfoDouble(ACCOUNT_BALANCE));
   GuardarGV("inicial", g_inicial);
   g_paradoTotal = CargarGV("parado_total", 0) > 0;
   if(InpNoticiasFTMO && TimeCurrent() > CAL_HASTA - 45 * 86400) Avisar("El calendario de noticias acaba el 31-12-2027: actualizar el EA");
   NuevoDiaSiToca();
   PrintFormat("Centinela v4 en %s | riesgo %.2f %% | noticias %s (±%d min) | noticias hoy: %d", _Symbol, InpRiesgoPct, InpNoticiasFTMO ? "sí" : "no", InpVentanaMin, ArraySize(g_noticias));
   string extra[], ultima = "";
   int nExtra = 0;
   for(int i = StringSplit(InpNoticiasExtra, ';', extra) - 1; i >= 0; i--)
      if(StringLen(extra[i]) >= 16) { nExtra++; if(ultima == "") ultima = extra[i]; }
   if(nExtra > 0) PrintFormat("Centinela v4: %d noticias extra leídas, la última \"%s\"", nExtra, ultima);
   if(InpTramos) PrintFormat("Centinela v4: tramos %.2f %% hasta -%.1f %% | %.2f %% hasta -%.1f %% | %.2f %% hasta la parada -%.1f %% | inicial %.2f | riesgo vigente %.2f %%",
                             InpRiesgoPct, InpTramo1Pct, InpTramo1Riesgo, InpTramo2Pct, InpTramo2Riesgo, InpPerdidaTotalPct, g_inicial, RiesgoVigente());
   return INIT_SUCCEEDED;
  }

//+------------------------------------------------------------------+
//| v3: riesgo según la pérdida acumulada (balance cerrado vs inicial)  |
//+------------------------------------------------------------------+
double RiesgoVigente()
  {
   if(!InpTramos || g_inicial <= 0) return InpRiesgoPct;
   double dd = (g_inicial - AccountInfoDouble(ACCOUNT_BALANCE)) / g_inicial * 100.0;
   double r = InpRiesgoPct;
   if(dd >= InpTramo1Pct) r = MathMin(r, InpTramo1Riesgo);
   if(dd >= InpTramo2Pct) r = MathMin(r, InpTramo2Riesgo);
   static double ultimo = -1;
   if(r != ultimo)
     {
      if(ultimo >= 0) Avisar(StringFormat("riesgo por operación %.2f %% -> %.2f %% (pérdida %.2f %% del inicial)", ultimo, r, dd));
      ultimo = r;
     }
   return r;
  }

void OnDeinit(const int motivo) { PrintFormat("EA detenido, motivo %d", motivo); }

//+------------------------------------------------------------------+
void OnTick()
  {
   NuevoDiaSiToca();
   if(!ComprobarLimites()) return;

   int minuto = MinutoNY(TimeCurrent());
   ulong ticket = PosicionPropia();
   if(ticket != 0)
     {
      // Cierre a las 15:55 NY; una posición de otro día no debería existir: se cierra
      bool otroDia = (datetime)PositionGetInteger(POSITION_TIME) < g_dia;
      if(minuto >= SALIDA_MIN || otroDia) CerrarTodo("cierre horario");
      else if(EnNoticia(minuto, -InpVentanaMin - 1, -InpVentanaMin - 1)) CerrarTodo("noticia restringida");
      else if(EnNoticia(minuto, -InpVentanaMin, InpVentanaMin)) return;   // ventana de la firma: ninguna orden
      else Gestionar(ticket);
      return;
     }
   if(!VelaNueva()) return;
   if(g_opsHoy >= 1 || !VerificarHorario(minuto)) return;
   if(TimeCurrent() - iTime(_Symbol, PERIOD_M5, 0) >= 60) return;      // reinicio a mitad de vela: no entrar tarde
   if(EnNoticia(minuto, -10, InpVentanaMin + 3)) return;   // sin entradas junto a la noticia
   if(InpMaxSpreadPuntos > 0 && SymbolInfoInteger(_Symbol, SYMBOL_SPREAD) > InpMaxSpreadPuntos) return;

   double atr = 0;
   int dir = Senal(atr);
   if(dir == 0) return;
   Abrir(dir, atr);
  }

//+------------------------------------------------------------------+
//| v4: noticias de hoy (minuto NY): Fed y actas a las 14:00 y extras  |
//+------------------------------------------------------------------+
void CargarNoticiasDia()
  {
   ArrayResize(g_noticias, 0);
   if(!InpNoticiasFTMO) return;
   string f = TimeToString(g_dia, TIME_DATE);
   if(StringFind(g_fomc, f) >= 0 || StringFind(g_actas, f) >= 0 || StringFind(InpFedExtra, f) >= 0)
     {
      ArrayResize(g_noticias, 1);
      g_noticias[0] = NOTICIA_MIN;
     }
   string p[];
   int n = StringSplit(InpNoticiasExtra, ';', p);
   for(int i = 0; i < n; i++)
     {
      StringTrimLeft(p[i]); StringTrimRight(p[i]);
      if(StringSubstr(p[i], 0, 10) != f) continue;
      int k = ArraySize(g_noticias);
      ArrayResize(g_noticias, k + 1);
      g_noticias[k] = (int)StringToInteger(StringSubstr(p[i], 11, 2)) * 60 + (int)StringToInteger(StringSubstr(p[i], 14, 2));
     }
  }

// true si el minuto cae entre T+desde y T+hasta de alguna noticia de hoy
bool EnNoticia(int minuto, int desde, int hasta)
  {
   for(int i = 0; i < ArraySize(g_noticias); i++)
      if(minuto >= g_noticias[i] + desde && minuto <= g_noticias[i] + hasta) return true;
   return false;
  }

// Formato de InpNoticiasExtra: "AAAA.MM.DD HH:MM" separados por ';'. Un error no se ignora: el EA no arranca
bool NoticiasExtraValidas()
  {
   string p[];
   int n = StringSplit(InpNoticiasExtra, ';', p);
   for(int i = 0; i < n; i++)
     {
      StringTrimLeft(p[i]); StringTrimRight(p[i]);
      if(p[i] == "") continue;
      if(StringLen(p[i]) != 16 || StringSubstr(p[i], 10, 1) != " " || StringSubstr(p[i], 13, 1) != ":" || StringToTime(p[i]) <= 0)
        {
         PrintFormat("InpNoticiasExtra: \"%s\" no es AAAA.MM.DD HH:MM (hora NY)", p[i]);
         return false;
        }
     }
   return true;
  }

//+------------------------------------------------------------------+
//| Minuto del día en Nueva York                                      |
//+------------------------------------------------------------------+
int MinutoNY(datetime t) { return (int)(((long)t - InpDesfaseNY * 3600) % 86400) / 60; }

//| Entradas al cierre de velas entre 09:40 y 15:00 NY, sin festivos   |
bool VerificarHorario(int minuto)
  {
   if(minuto < APER_MIN + 10 || minuto >= 900 + 5) return false;
   return !DiaSinOperar(g_dia);
  }

//+------------------------------------------------------------------+
//| Festivos y medias sesiones de EE. UU. (el backtest los excluye)    |
//+------------------------------------------------------------------+
bool DiaSinOperar(datetime dia)
  {
   MqlDateTime d; TimeToStruct(dia, d);
   if(d.day_of_week == 0 || d.day_of_week == 6) return true;
   if(StringFind(InpDiasSinOperar, TimeToString(dia, TIME_DATE)) >= 0) return true;
   int n = (d.day - 1) / 7 + 1;                                   // n-ésimo día de la semana del mes
   bool lunes = d.day_of_week == 1;
   if(lunes && n == 3 && (d.mon == 1 || d.mon == 2)) return true;   // Martin Luther King, Presidentes
   if(lunes && d.mon == 5 && d.day >= 25) return true;             // Memorial Day
   if(lunes && d.mon == 9 && d.day <= 7) return true;              // Labor Day
   if(d.mon == 11 && d.day_of_week == 4 && n == 4) return true;     // Acción de Gracias
   if(d.mon == 11 && d.day_of_week == 5 && d.day >= 23 && d.day <= 29) return true;   // viernes siguiente
   if(d.mon == 12 && (d.day == 24 || d.day == 25 || (d.day == 26 && lunes))) return true;
   if(d.mon == 1 && (d.day == 1 || (d.day == 2 && lunes))) return true;
   if(dia == ViernesSanto(d.year)) return true;
   if(d.mon == 7 && (d.day == 3 || d.day == 4 || (d.day == 5 && lunes))) return true;
   if(d.year >= 2022 && d.mon == 6 && (d.day == 19 || (d.day == 18 && d.day_of_week == 5) || (d.day == 20 && lunes))) return true;
   return false;
  }

//+------------------------------------------------------------------+
//| Viernes Santo (algoritmo gregoriano de la Pascua)                 |
//+------------------------------------------------------------------+
datetime ViernesSanto(int anio)
  {
   int a = anio % 19, b = anio / 100, c = anio % 100;
   int d = b / 4, e = b % 4, f = (b + 8) / 25, g = (b - f + 1) / 3;
   int h = (19 * a + b - d - g + 15) % 30, i = c / 4, k = c % 4;
   int l = (32 + 2 * e + 2 * i - h - k) % 7, m = (a + 11 * h + 22 * l) / 451;
   int mes = (h + l - 7 * m + 114) / 31, dia = (h + l - 7 * m + 114) % 31 + 1;
   return StringToTime(StringFormat("%04d.%02d.%02d", anio, mes, dia)) - 2 * 86400;
  }

//+------------------------------------------------------------------+
//| Índice de la vela M5 en la ventana 07:00-16:00 NY (-1 = fuera)      |
//+------------------------------------------------------------------+
int Indice(datetime t)
  {
   int k = (MinutoNY(t) - INI_MIN);
   return (k < 0 || k >= N_VELAS * 5) ? -1 : k / 5;
  }

double RangoVerdadero(const MqlRates &r, double cierrePrevio)
  {
   double tr = r.high - r.low;
   if(cierrePrevio > 0) tr = MathMax(tr, MathMax(MathAbs(r.high - cierrePrevio), MathAbs(r.low - cierrePrevio)));
   return tr;
  }

void PasoATR(double &atr, double tr)
  {
   if(tr <= 0) return;
   atr = atr <= 0 ? tr : atr + (tr - atr) / InpATR;
  }

//+------------------------------------------------------------------+
//| Banda y ATR con las sesiones anteriores completas (> 90 % velas)    |
//+------------------------------------------------------------------+
bool CargarHistoria()
  {
   if(g_diaHist == g_dia) return true;
   MqlRates r[];
   ArraySetAsSeries(r, false);
   int total = CopyRates(_Symbol, PERIOD_M5, g_dia - 60 * 86400, g_dia - 1, r);
   if(total <= 0) return false;
   double movs[];                 // sesiones válidas × 78
   int dias = 0;
   g_atrPrevio = 0;
   int i = 0;
   while(i < total)
     {
      datetime dia = r[i].time - (r[i].time % 86400);
      int fin = i;
      while(fin < total && r[fin].time < dia + 86400) fin++;
      double cierre[N_VELAS];
      ArrayInitialize(cierre, 0);
      int nSesion = 0;
      double apertura = 0;
      for(int j = i; j < fin; j++)
        {
         int k = Indice(r[j].time);
         if(k < 0) continue;
         cierre[k] = r[j].close;
         if(k >= K_APER) { nSesion++; if(apertura <= 0) apertura = r[j].open; }
        }
      if(nSesion > 0.9 * N_SESION)
        {
         double previo = 0;
         for(int j = i; j < fin; j++)          // ATR de Wilder continuo entre sesiones válidas
           {
            if(Indice(r[j].time) < 0) continue;
            PasoATR(g_atrPrevio, RangoVerdadero(r[j], previo));
            previo = r[j].close;
           }
         ArrayResize(movs, (dias + 1) * N_SESION, 8192);
         double ultimo = 0;
         for(int k = 0; k < N_VELAS; k++)
           {
            if(cierre[k] > 0) ultimo = cierre[k];
            if(k >= K_APER) movs[dias * N_SESION + k - K_APER] = MathAbs(ultimo / apertura - 1);
           }
         dias++;
        }
      i = fin;
     }
   if(dias < InpDiasBanda) { PrintFormat("Historia insuficiente: %d sesiones", dias); return false; }
   for(int k = 0; k < N_SESION; k++)
     {
      double s = 0;
      for(int d = dias - InpDiasBanda; d < dias; d++) s += movs[d * N_SESION + k];
      g_banda[k] = s / InpDiasBanda;
     }
   g_diaHist = g_dia;
   return true;
  }

//+------------------------------------------------------------------+
//| +1/-1 si la PRIMERA señal del día es la vela que acaba de cerrar.  |
//| Recorre el día entero, así un reinicio no abre una señal pasada.   |
//+------------------------------------------------------------------+
int Senal(double &atrSenal)
  {
   if(!CargarHistoria()) return 0;
   datetime actual = iTime(_Symbol, PERIOD_M5, 0);
   MqlRates r[];
   ArraySetAsSeries(r, false);
   int total = CopyRates(_Symbol, PERIOD_M5, g_dia + (INI_MIN + InpDesfaseNY * 60) * 60, actual - 1, r);
   if(total <= MathMax(InpMedia + 1, MathMax(InpRuptura + 1, InpVelasEficiencia + 1))) return 0;

   double atr = g_atrPrevio, previo = 0, apertura = 0;
   for(int j = 0; j < total; j++)
     {
      int k = Indice(r[j].time);
      if(k < 0) continue;
      PasoATR(atr, RangoVerdadero(r[j], previo));
      previo = r[j].close;
      if(k >= K_APER && apertura <= 0) apertura = r[j].open;
      int cierreMin = INI_MIN + (k + 1) * 5;
      if(cierreMin < APER_MIN + 10 || cierreMin > 900) continue;
      if(j < InpMedia || j < InpRuptura || j < InpVelasEficiencia) continue;

      double c = r[j].close;
      double sma = 0, smaAnt = 0;
      for(int i = 0; i < InpMedia; i++) { sma += r[j - i].close; smaAnt += r[j - 1 - i].close; }
      sma /= InpMedia; smaAnt /= InpMedia;
      double maxN = -DBL_MAX, minN = DBL_MAX;
      for(int i = 1; i <= InpRuptura; i++) { maxN = MathMax(maxN, r[j - i].high); minN = MathMin(minN, r[j - i].low); }
      double camino = 0;
      for(int i = 0; i < InpVelasEficiencia; i++) camino += MathAbs(r[j - i].close - r[j - i - 1].close);
      if(camino <= 0) continue;
      if(MathAbs(c - r[j - InpVelasEficiencia].close) / camino <= InpEficiencia) continue;
      double b = g_banda[k - K_APER];

      int dir = 0;
      if(c > sma && sma > smaAnt && c > maxN && c > apertura * (1 + b)) dir = +1;
      if(c < sma && sma < smaAnt && c < minN && c < apertura * (1 - b)) dir = -1;
      if(dir == 0) continue;
      atrSenal = atr;
      return r[j].time == actual - VELA_SEG ? dir : 0;   // primera señal del día: ahora o nunca
     }
   return 0;
  }

//+------------------------------------------------------------------+
void Abrir(int dir, double atr)
  {
   double dist = InpStopATR * atr;
   double minimo = SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL) * _Point;
   if(dist <= minimo) { PrintFormat("Stop %.2f por debajo del mínimo del bróker", dist); return; }
   GuardarGV("atr", atr);                                  // antes de enviar, por si la confirmación no llega
   for(int intento = 0; intento < 3; intento++)
     {
      if(PosicionPropia() != 0) return;
      double precio = SymbolInfoDouble(_Symbol, dir > 0 ? SYMBOL_ASK : SYMBOL_BID);
      double sl = NormalizarPrecio(precio - dir * dist);
      double lotes = Lotes(dir, precio, sl);
      if(lotes <= 0) { Print("Sin lotes válidos para el riesgo"); return; }
      GuardarGV("pedido", precio);                        // para medir el deslizamiento de la entrada
      // Sin TP: la salida es dinámica (trailing y 15:55), como en el backtest
      bool ok = dir > 0 ? trade.Buy(lotes, _Symbol, 0, sl, 0, "Centinela") : trade.Sell(lotes, _Symbol, 0, sl, 0, "Centinela");
      uint ret = trade.ResultRetcode();
      if(ok && (ret == TRADE_RETCODE_DONE || ret == TRADE_RETCODE_PLACED || ret == TRADE_RETCODE_DONE_PARTIAL))
        {
         g_opsHoy++;
         GuardarGV("ops_hoy", g_opsHoy);
         return;
        }
      PrintFormat("Entrada rechazada: %u %s (error %d)", ret, trade.ResultRetcodeDescription(), GetLastError());
      if(ret != TRADE_RETCODE_REQUOTE && ret != TRADE_RETCODE_PRICE_CHANGED && ret != TRADE_RETCODE_PRICE_OFF) return;
     }
  }

double NormalizarPrecio(double p)
  {
   double t = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_SIZE);
   return NormalizeDouble(t > 0 ? MathRound(p / t) * t : p, _Digits);
  }

//+------------------------------------------------------------------+
//| Trailing: una vez por minuto, con los M1 ya cerrados               |
//+------------------------------------------------------------------+
void Gestionar(ulong ticket)
  {
   if(InpTrailATR <= 0 || !PositionSelectByTicket(ticket)) return;
   static datetime ultimo = 0;
   datetime m1 = iTime(_Symbol, PERIOD_M1, 0);
   if(m1 == ultimo) return;
   ultimo = m1;
   datetime entrada = (datetime)PositionGetInteger(POSITION_TIME);
   entrada -= entrada % 60;
   if(m1 <= entrada) return;
   double atr = CargarGV("atr", 0);
   if(atr <= 0) { Print("Sin ATR de la entrada: no se mueve el stop"); return; }
   MqlRates r[];
   int n = CopyRates(_Symbol, PERIOD_M1, entrada, m1 - 1, r);
   if(n <= 0) return;
   bool largo = PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY;
   double mejor = PositionGetDouble(POSITION_PRICE_OPEN), sl = PositionGetDouble(POSITION_SL);
   for(int i = 0; i < n; i++) mejor = largo ? MathMax(mejor, r[i].high) : MathMin(mejor, r[i].low);
   double nuevo = NormalizarPrecio(largo ? mejor - InpTrailATR * atr : mejor + InpTrailATR * atr);
   if(largo ? nuevo <= sl : nuevo >= sl) return;
   double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID), ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
   // Si el precio ya ha pasado el nuevo stop, se cierra a mercado
   if(largo ? bid <= nuevo : ask >= nuevo) { CerrarTodo("trailing superado"); return; }
   if(!trade.PositionModify(ticket, nuevo, 0))
     {
      PrintFormat("No se pudo mover el stop: %u %s", trade.ResultRetcode(), trade.ResultRetcodeDescription());
      ultimo = 0;                                          // se reintenta en el siguiente tick
     }
  }

//+------------------------------------------------------------------+
//| Lotes para arriesgar InpRiesgoPct del balance hasta el stop       |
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
      if(!OrderCalcProfit(tipo, _Symbol, 1.0, precio, sl, perdida1) || perdida1 >= 0) return 0;
      double riesgo = AccountInfoDouble(ACCOUNT_BALANCE) * RiesgoVigente() / 100.0;
      lotes = riesgo / -perdida1;
     }
   lotes = MathFloor(lotes / paso) * paso;  // hacia abajo: nunca arriesgar de más
   if(lotes < minL) return 0;               // el stop es demasiado ancho para el riesgo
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
   CargarNoticiasDia();
   GuardarGV("inicial", g_inicial);                        // refrescar: caducan a las 4 semanas
   if(g_paradoTotal) GuardarGV("parado_total", 1);
   if((datetime)CargarGV("dia", 0) == dia)   // reinicio dentro del mismo día: recuperar
     {
      g_baseDia = CargarGV("base_dia", AccountInfoDouble(ACCOUNT_BALANCE));
      g_tBase = (datetime)CargarGV("base_t", (double)dia);
      g_ajuste = CargarGV("ajuste", 0);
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
      g_tBase = ahora;
      g_ajuste = 0;
      GuardarGV("base_t", (double)g_tBase);
      GuardarGV("ajuste", 0);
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
   if(!g_paradoDia && eq <= g_baseDia - g_inicial * InpPerdidaDiariaPct / 100.0) AjustarRetiros();   // v4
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
//| v4: un retiro o ingreso de hoy (después de tomar la base) mueve la  |
//| base del día; si no, un retiro contaría como pérdida y pararía el EA |
//+------------------------------------------------------------------+
void AjustarRetiros()
  {
   if(!HistorySelect(g_tBase, TimeCurrent() + 60)) return;
   double suma = 0;
   for(int i = 0; i < HistoryDealsTotal(); i++)
     {
      ulong d = HistoryDealGetTicket(i);
      if(d != 0 && HistoryDealGetInteger(d, DEAL_TYPE) == DEAL_TYPE_BALANCE && (datetime)HistoryDealGetInteger(d, DEAL_TIME) >= g_tBase)
         suma += HistoryDealGetDouble(d, DEAL_PROFIT);
     }
   if(suma == g_ajuste) return;
   g_baseDia += suma - g_ajuste;
   g_ajuste = suma;
   GuardarGV("base_dia", g_baseDia);
   GuardarGV("ajuste", g_ajuste);
   Avisar(StringFormat("Retiro/ingreso de hoy %.2f: base del día ajustada a %.2f", suma, g_baseDia));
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

void GuardarGV(string clave, double valor)
  {
   GlobalVariableSet(g_prefijo + clave, valor);
   if(!MQLInfoInteger(MQL_TESTER)) GlobalVariablesFlush();
  }

//+------------------------------------------------------------------+
//| Registro de operaciones cerradas para comparar con Python:        |
//| Common/Files/<EA>_<símbolo>_ops.csv                               |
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
   bool     porSL  = HistoryDealGetInteger(trans.deal, DEAL_REASON) == DEAL_REASON_SL;
   double   slFin  = HistoryDealGetDouble(trans.deal, DEAL_SL);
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
   // Deslizamiento en % del precio; positivo = en contra. La salida solo se mide en cierres por stop
   double pedido = CargarGV("pedido", 0);
   double desEnt = (pedido > 0 && p_ent > 0) ? (largo ? p_ent - pedido : pedido - p_ent) / pedido * 100 : 0;
   double desSal = (porSL && slFin > 0) ? (largo ? slFin - precio : precio - slFin) / slFin * 100 : 0;
   PrintFormat("Operación cerrada: %.2f R | deslizamiento entrada %.4f %%, stop %.4f %%", r, desEnt, desSal);
   string nombre = MQLInfoString(MQL_PROGRAM_NAME) + "_" + _Symbol + "_ops.csv";
   int f = FileOpen(nombre, FILE_READ | FILE_WRITE | FILE_CSV | FILE_COMMON | FILE_ANSI, ';');
   if(f == INVALID_HANDLE) return;
   // Columnas nuevas al final (14-11-2026): borra un CSV antiguo antes de un backtest nuevo
   if(FileSize(f) == 0) FileWrite(f, "cierre", "posicion", "tipo", "volumen", "precio", "beneficio", "comision", "swap",
                                  "apertura", "precio_entrada", "sl_inicial", "r_bruto",
                                  "desliz_entrada_pct", "desliz_stop_pct", "por_stop");
   FileSeek(f, 0, SEEK_END);
   FileWrite(f, TimeToString(cierre, TIME_DATE | TIME_SECONDS), pos, largo ? "cierra_largo" : "cierra_corto",
             vol, precio, benef, comi, swap,
             TimeToString(apertura, TIME_DATE | TIME_SECONDS), DoubleToString(p_ent, _Digits),
             DoubleToString(sl_ini, _Digits), DoubleToString(r, 3),
             DoubleToString(desEnt, 5), DoubleToString(desSal, 5), porSL ? 1 : 0);
   FileClose(f);
  }
//+------------------------------------------------------------------+
