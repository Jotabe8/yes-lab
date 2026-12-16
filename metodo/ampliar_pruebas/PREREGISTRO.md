# Preregistro · Ampliar gratis las pruebas de los EAs vivos (16-12-2026)

Escrito antes de bajar o mirar ningún dato nuevo. Visto bueno de Jorge: opción «Reversión + V2 en mercados nuevos».
No cambia ningún EA ni ningún .set. Son pruebas de confirmación de sistemas que ya están en marcha: si fallan,
no se apaga nada de forma automática; se lleva el resultado a Jorge (reversión: revisión DZ del 16-01; V2: regla
de parada vigente del 29-11).

## Prueba A · Reversión DZ hacia atrás (antes de 2003)

Regla idéntica a `darwinex/reversion_dz/PREREGISTRO.md` (IBS < 0,20 y C < C ayer, largo al cierre, salida al cierre
con C > máximo de ayer o a las 5 sesiones, sin stop, R = movimiento / ATR20). Código `reversion.py` sin cambios.

- Datos: diario al contado de Yahoo (^GSPC, ^NDX, ^RUT, ^DJI), bajado una vez desde el contenedor.
- **Periodo que decide: 1985-10 → 2002-12** (^GSPC, ^NDX desde 1985, ^RUT desde 1987, ^DJI desde 1992).
- Informativo: ^GSPC 1970-1985 (máximos y mínimos de Yahoo de esa época poco fiables).
- Coste: el mismo coste de cada mercado en **porcentaje del precio** que tuvo de media en 2003-22 (los puntos fijos
  no valen con índices 5-10 veces más bajos). Estrés: coste ×2.
- Lo que se espera (dicho antes): la autocorrelación diaria del S&P fue positiva en los 70-90 (precios rancios), así
  que es razonable que la ventaja salga **más débil** antes de 2000. Por eso la prueba es exigente.

Pasa si (todas, 1985-2002, 4 mercados juntos):
1. Neto > 0 con t ≥ 2.
2. Bruto > percentil 95 del placebo de exposición (200 réplicas, igual que el original).
3. Bruto > 0 en al menos 3 de 4 mercados.
4. Neto con coste ×2 > 0.

Siempre se informa (decide el tamaño de riesgo, no el pase): peor operación en R (crac del 19-10-1987), las 5 peores,
peor racha en R, y qué habría supuesto con el riesgo actual de la demo (0,30 % por ATR).

## Prueba B · ORB en juego V2 en mercados que nunca vio

Regla idéntica a `metodo/v13/PREREGISTRO_ORB_EN_JUEGO.md`, variante V2 (rango de los 10 primeros minutos ≥ 1,5 × su
media de 14 días), sin cambiar nada: lado del cuerpo (≥ 10 %), entrada en el minuto 10, stop 0,15 × ATR(14) de
sesión, salida a hora fija, stop vela a vela con huecos.

| Mercado | Zona | Apertura | Salida |
|---|---|---|---|
| HK50 | Asia/Hong_Kong | 9:30 | 15:55 |
| AUS200 | Australia/Sydney | 10:00 | 15:55 |
| EU50 | Europe/Berlin | 9:00 | 17:25 |
| FRA40 | Europe/Paris | 9:00 | 17:25 |

- Datos: M1 Dukascopy del PC de Jorge (los años que haya; se informa el periodo exacto).
- HK50 y AUS200 son las réplicas independientes; EU50 y FRA40 van muy ligados al GER40 (se informan aparte).
- **Decide el bruto** (precio medio, sin coste): la pregunta es si el mecanismo existe fuera de los 4 mercados.
  Con horquillas FTMO (HK50 0,027 %, EU50 0,027 %, FRA40 0,020 %, AUS200 0,012 %) el neto es solo informativo:
  **esta prueba no añade mercados al EA**.

Pasa si (todas, 4 mercados juntos):
1. Bruto > 0 con t ≥ 2.
2. Placebo de días: bruto en juego > percentil 95 de 2.000 subconjuntos al azar del mismo tamaño (por mercado)
   sacados de los días con señal ORB.
3. Bruto > 0 en al menos 3 de 4 mercados.
4. Placebo de lado: el lado contrario en días en juego da bruto < 0.

n_pruebas de esta ronda = 2 (A y B). Sin rescates: no se cambian umbrales, horas ni mercados después de ver datos.
