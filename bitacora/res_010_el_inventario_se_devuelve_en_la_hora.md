# res_010 — El inventario del creador de mercado se devuelve en la hora siguiente (idea 014)

> **Este informe NO lo ha escrito el motor.** La idea 014 dice que `criba/correr.py` no la puede medir:
> la apuesta dura de 15 a 60 **minutos** y la vara solo etiqueta de cierre a cierre en sesiones. Se ha
> medido con el contraste `bitacora/contrastes/025_medida_de_la_014.py`, que usa `tabla_ticker` del
> muestreo del creativo sin cambiarlo, y `ols_agrupado`, `dentro_de_sesion`, `listón` y `TRAMOS_MALOS`
> del motor sin tocarlos. Lo que sigue hasta «Lectura del implementador» es la salida literal del script
> (`025_medida_de_la_014.salida.txt`, sin las líneas de progreso). **No hay puertas 1, 2 ni 3 de la criba.**
>
> Está apuntado como **prueba n.º 8** de `registro_pruebas.csv` (listón |t| 2,04), como pide la idea (§4).
> El ridge de la segunda pregunta (que sería la prueba n.º 9) **no se ha corrido** (ver Lectura).

**Veredicto según las reglas de la idea (§4): MUERE por la regla (b).** El pago agregado es **+0,021σ
de la ventana**, con t 3,14. Supera el listón de 2,04 y el mínimo de +0,015σ, pero queda por debajo de
los +0,03σ que predecía la idea. En **2022-2024 es −0,003σ (t −0,20)**, y la idea fijó que muere si ese
tramo da ≤ 0. Además **no hay dosis**: el tercil de más volumen paga *menos* que el de menos volumen
(−0,019σ; la idea pedía ≥ +0,02σ).

```
universo: 796800 acciones-dia, 575 acciones distintas, 1992 sesiones
[12s] SPY en minutos: 2012 sesiones utiles
[1168s] tablas listas; acciones con error: 0 []
filas de tabla_ticker (todas las acciones, todas las sesiones): 3027509; guardada en /opt/lab/bitacora/contrastes/025_tabla_de_la_014.parquet
filas en el universo de 400: 2571050 (541 acciones, 1636 sesiones)
acciones-dia con alguna ventana de |retorno| > 25% que se quitan: 4
filas sin y_s60 (falta la vela de salida) que se quitan: 4165
elegibles: 2566866 filas (accion x sesion x hora), 1636 sesiones
sigma de la ventana de 60 min (sig_h): mediana 0.406%; en eventos 0.390%
eventos (|z| > 1,5 y vrel > 2): 86130 (3.36% de las elegibles); por sesion y hora con algun evento: mediana 8; sesiones-hora con algun evento: 7989 de 8158
  al alza (se vende) 44088, a la baja (se compra) 42042; mediana |z| 2.34, mediana vrel 2.74
  eventos en acciones-dia que cruzan un split en las 20 sesiones previas: 1217 (1.4%); en elegibles: 1.1%

## Medida principal: pago = -signo(z) x y_s60, menos la media de las elegibles de la misma sesion y hora

| corte | eventos | sesiones | pago (sigmas de la ventana) | t |
|---|---|---|---|---|
| **todo 2016-06 a 2024-05, salida a 60 min** | 86130 | 1634 | +0.0209 | 3.14 |
| salida a 15 min | 86123 | 1634 | +0.0048 | 1.34 |
| salida a 30 min | 86042 | 1634 | +0.0083 | 1.66 |
| sin restar la media de la sesion y hora (descriptivo) | 86130 | 1634 | +0.0234 | 2.57 |
| bruto (sin quitar beta x SPY), menos media de sesion y hora | 86130 | 1634 | +0.0168 | 2.07 |
| entrada en H (sin el minuto de margen) | 86125 | 1634 | +0.0306 | 4.60 |
| tramos malos | 19729 | 330 | +0.0290 | 1.69 |
| resto | 66401 | 1304 | +0.0184 | 2.66 |
| **2022-2024 (hasta 2024-05)** | 16347 | 380 | -0.0027 | -0.20 |
| 2016-2021 | 69783 | 1254 | +0.0264 | 3.50 |
| al alza (se vende) | 44088 | 1630 | +0.0237 | 2.60 |
| a la baja (se compra) | 42042 | 1627 | +0.0179 | 1.73 |
| sin acciones-dia que cruzan un split | 84913 | 1634 | +0.0193 | 2.90 |
| año 2016 | 4362 | 70 | +0.0106 | 0.31 |
| año 2017 | 13702 | 251 | +0.0384 | 2.12 |
| año 2018 | 14717 | 251 | +0.0241 | 1.53 |
| año 2019 | 12947 | 252 | +0.0134 | 0.98 |
| año 2020 | 15509 | 249 | +0.0425 | 2.19 |
| año 2021 | 8546 | 181 | +0.0095 | 0.62 |
| año 2022 | 9744 | 226 | +0.0051 | 0.34 |
| año 2023 | 4175 | 100 | -0.0066 | -0.25 |
| año 2024 | 2428 | 54 | -0.0272 | -0.56 |
| decision a las 10:30 | 20643 | 1609 | -0.0012 | -0.14 |
| decision a las 11:30 | 16866 | 1602 | +0.0063 | 0.46 |
| decision a las 12:30 | 16553 | 1594 | +0.0253 | 1.85 |
| decision a las 13:30 | 16352 | 1600 | +0.0429 | 2.18 |
| decision a las 14:30 | 15716 | 1584 | +0.0380 | 2.33 |

(descriptivo) dentro_de_sesion del motor con grupo = sesion y hora, eventos contra el resto: +0.0223 sigmas, t 3.24 (errores agrupados por sesion-hora, no por sesion), 7988 grupos
liston para la prueba n.º 8: 2.04

## Dosis: terciles de vrel dentro de los eventos (cortes fijos sobre todos los eventos)

cortes de vrel: 2.41 y 3.27
| corte | eventos | sesiones | pago (sigmas de la ventana) | t |
|---|---|---|---|---|
| tercil 1 de vrel | 28710 | 1620 | +0.0309 | 3.36 |
| tercil 2 de vrel | 28710 | 1613 | +0.0202 | 1.91 |
| tercil 3 de vrel | 28710 | 1614 | +0.0115 | 0.90 |
alto - bajo: -0.0193 sigmas, t -1.26

(descriptivo) |z| > 1,5 por tramos de vrel, todos los tramos:
| corte | eventos | sesiones | pago (sigmas de la ventana) | t |
|---|---|---|---|---|
| vrel en [0, 0.5) | 5072 | 1396 | +0.0166 | 1.34 |
| vrel en [0.5, 1) | 97023 | 1636 | +0.0026 | 0.67 |
| vrel en [1, 1.5) | 115150 | 1636 | +0.0064 | 1.63 |
| vrel en [1.5, 2) | 63974 | 1634 | -0.0011 | -0.21 |
| vrel en [2, 3) | 51261 | 1632 | +0.0275 | 3.37 |
| vrel en [3, 5) | 24136 | 1613 | +0.0110 | 0.92 |
| vrel en [5, inf) | 10733 | 1505 | +0.0116 | 0.48 |

(descriptivo) vrel > 2 por tramos de |z|:
| corte | eventos | sesiones | pago (sigmas de la ventana) | t |
|---|---|---|---|---|
| |z| en [0, 0.5) | 64311 | 1633 | -0.0043 | -0.88 |
| |z| en [0.5, 1) | 53986 | 1634 | -0.0062 | -1.25 |
| |z| en [1, 1.5) | 40818 | 1630 | -0.0019 | -0.29 |
| |z| en [1.5, 2.5) | 48490 | 1632 | +0.0123 | 1.99 |
| |z| en [2.5, 4) | 26225 | 1613 | +0.0318 | 2.81 |
| |z| en [4, inf) | 11415 | 1489 | +0.0323 | 1.10 |

## Placebo (c): |z| > 1,5 con volumen BAJO (vrel < 1)

| corte | eventos | sesiones | pago (sigmas de la ventana) | t |
|---|---|---|---|---|
| placebo, salida 60 min | 102095 | 1636 | +0.0033 | 0.86 |
| placebo, salida 15 min | 102082 | 1636 | +0.0054 | 2.66 |
| placebo, 2022-2024 | 22696 | 381 | +0.0068 | 0.87 |
evento - placebo: +0.0176 sigmas, t 2.30

## En euros (sin comisiones, §0.3): en cada sesion y hora con eventos, 150.000 EUR repartidos a partes iguales

cubierto beta x SPY: media +57.1 EUR/sesion (sobre 1636 sesiones), sd 1121, Sharpe anual 0.81; por año: 2016: -9, 2017: +111, 2018: +41, 2019: +116, 2020: +184, 2021: -7, 2022: +24, 2023: -91, 2024: -263
sin cubrir: media +41.6 EUR/sesion (sobre 1636 sesiones), sd 1269, Sharpe anual 0.52; por año: 2016: -3, 2017: +104, 2018: +27, 2019: +131, 2020: +103, 2021: -35, 2022: +15, 2023: -85, 2024: -222
ordenes por sesion (entrada y salida de cada evento): mediana 84

## Veredicto por las reglas de la idea (§4)

| medida | prediccion | resultado | que la mata | ¿muere? |
|---|---|---|---|---|
| pago a 60 min | +0,03σ, t >= 2.04 | +0.0209 (t 3.14) | (a) < +0,015σ | no; t >= liston |
| 2022-2024 | >= +0,015σ | -0.0027 (t -0.20) | (b) <= 0 | SI |
| dosis (tercil alto - bajo) | >= +0,02σ | -0.0193 (t -1.26) | — | no cumple |
| placebo vrel < 1 | menor que el evento | placebo +0.0033; evento - placebo +0.0176 (t 2.30) | (c) devuelve igual (decision: t de la diferencia < 2 o placebo >= evento) | no |
| entrada H+1 frente a H | parecidas | H+1 +0.0209; H +0.0306 | (d) H+1 mucho menor (decision: < mitad de H, con H > 0) | no |
| signo contrario | — | t 3.14 | t <= -2.04 es OTRA idea (continuacion) | no |

[1177s] fin
```

## Lectura del implementador

**Qué ha pasado, en una frase.** Antes de 2022, una acción que se movió fuerte contra el mercado durante
una hora y con más del doble de su volumen normal devolvía en la hora siguiente unas dos centésimas de
su σ horaria (+0,026σ, t 3,50). Desde 2022 no devuelve nada (−0,003σ). Y devuelve **menos** cuanto más
volumen hubo, que es lo contrario de lo que pide el mecanismo del inventario.

Para dar escala: la σ de la ventana de 60 minutos vale 0,39% en la mediana de los eventos, así que
+0,021σ son unos **0,8 puntos básicos por apuesta** antes de costes. Repartiendo 150.000 € en cada hora
con eventos, el libro cubierto da +57 €/sesión de media entre 2016 y 2024 (sin comisiones; en la idea,
la predicción era ~80 €/día y el objetivo es 300 €/día). Por años: 2017 +111, 2019 +116, 2020 +184,
**2023 −91 y 2024 −263** (2024 solo hasta mayo).

**Lo que he tenido que decidir yo**
- **No he usado `correr.py`.** El encargo pedía correrlo a 400 acciones, pero la idea y el propio
  muestreo dicen que su `instantes()` «NO es esta idea»: `correr.py` habría medido a 5 sesiones las
  sesiones con algún evento. Eso es otra hipótesis, y además habría gastado una plaza del registro.
  He seguido el camino de la 021 (contraste aparte, mismas piezas del motor).
- **Universo**: las 400 más líquidas de cada sesión por mediana de 20 sesiones de precio × volumen hasta
  D-1, igual que en la 021. `tabla_ticker` corre sobre la serie entera de cada acción, porque necesita
  las 20 sesiones previas aunque la acción no estuviera entre las 400 esas sesiones. Después se quedan
  solo las filas (acción, sesión) del universo.
- **Control**: a cada fila se le resta la media del pago de **todas** las elegibles de la misma sesión
  y hora, incluidos los propios eventos (como en la 021). La idea decía «el resto de elegibles»; con 8
  eventos frente a ~315 filas por sesión y hora, la diferencia es despreciable. El `t` está agrupado por
  sesión: las cinco horas de un mismo día cuentan como un solo grupo.
- **Filtro de splits de la idea (§5)**: he quitado la acción-día entera si **alguna** de sus ventanas
  tenía |retorno| > 25%. Han sido 4 acciones-día.
- **Splits en el volumen**: los minutos no están ajustados por splits, así que durante las 20 sesiones
  siguientes a un split el volumen «normal» no es comparable. Esto no lo pedía la idea, así que lo he
  dejado como corte descriptivo y no como filtro. Afecta al 1,4% de los eventos, y sin ellos el pago es
  +0,019 (t 2,90).
- **Dosis**: los terciles de volumen relativo se cortan sobre todos los eventos juntos (2,41 y 3,27), no
  sesión a sesión, porque hay pocos eventos por sesión y hora.
- **Regla (c), «devuelve igual»**: he decidido que el placebo «devuelve igual» si la diferencia
  evento − placebo tiene t < 2 o si el placebo paga igual o más que el evento. Ha salido evento − placebo
  +0,018σ (t 2,30), así que **no muere por (c)**.
- **Regla (d), «mucho menor»**: he decidido que es «menos de la mitad» del pago con entrada en H. Ha
  salido +0,021 frente a +0,031, así que **no muere por (d)**. Aun así, **un tercio del pago bruto estaba
  en el minuto de margen**.
- **Euros**: aproximo el retorno cubierto con el log-residual × σ y reparto el capital a partes iguales
  entre los eventos de cada sesión y hora. No hay comisión (§0.3).
- **Mirar al futuro**: he revisado `tabla_ticker` línea por línea y **no he encontrado nada**. La beta
  es de 60 sesiones hasta D-1 (`shift(1)`). La σ y el volumen normal salen solo de las 20 sesiones
  previas (`hist` se actualiza después del día). Las variables usan velas con minuto < H, y la entrada es
  la apertura de H+1. La liquidez y el retorno de ayer van desplazados un día. Lo único que mira hacia
  adelante es exigir que existan la vela de entrada y la de salida (hasta 3 minutos de tolerancia); eso
  quita 4.165 filas de 2,57 millones y no decide nada. Datos cortados en 2024-05-31, y se comprueba la
  fecha antes de abrir cada fichero de minutos.
- **Registro**: no repite ninguna fila. La más cercana es la 3 (caída residual diaria, a 5 sesiones);
  cambian el plazo, el reloj y la dosis.

**Lo que no se puede concluir de esto.**
- **Falta el 19% de las sesiones, y sobre todo de 2022-2024.** Solo entran 1.636 de las ~2.010
  sesiones. La causa es del muestreo: la beta usa el cierre de SPY de la vela de las 15:59 (o la de las
  15:58), y en **4 medias sesiones** (2020-12-24, 2022-11-25, 2023-07-03, 2023-11-24) esas velas no
  existen porque el mercado cerró a las 13:00. Cada hueco deja la beta en blanco las ~61 sesiones
  siguientes **para todas las acciones**. Faltan 150 sesiones de 2023, 51 de 2024, 71 de 2021 y 24 de
  2022 (más 76 de 2016, que son el arranque normal de la ventana). La lectura de 2022-2024 se ha hecho
  con 380 sesiones en vez de ~600. Los huecos los pone el calendario y no el resultado, así que no
  deberían torcer el signo, pero **el intervalo de 2022-2024 es más ancho de lo necesario**. Su error
  estándar ronda 0,013σ, así que +0,015σ no se puede descartar con fuerza. No lo he arreglado: sería
  cambiar el muestreo y volver a correr. Lo dejo como queja al creativo (para la tabla) y al crítico (si
  merece repetir la medida con el arreglo, que costaría otros ~20 minutos y la tabla está guardada).
- **Que el pago sea del inventario.** La dosis va al revés, y el pago se concentra a las 12:30-14:30
  (+0,025 a +0,043) mientras a las 10:30 es cero. Con volumen relativo de 2 a 3 paga +0,028; con 5 o
  más, +0,012. Lo medido se parece más a «movimientos de media sesión que se deshacen un poco» que a
  «concesión proporcional al flujo absorbido». Las cifras por hora son cortes y no suben el listón, pero
  tampoco se pueden cobrar: elegir ahora las horas buenas sería escoger con el resultado delante.
- **Que el efecto siga vivo.** Por años, solo 2017 (t 2,12) y 2020 (t 2,19) pasan de t 2. 2022, 2023 y
  2024 dan +0,005, −0,007 y −0,027. Es la misma forma que la 012: algo antes de 2022 y nada después. Y en
  2021 cambia la fuente de los minutos (Alpha Vantage → Polygon), así que **no puedo separar** «el mercado
  cambió» de «cambió el dato».
- **Que esto sean euros.** +57 €/sesión es el promedio de 2016-2024, con ~84 órdenes al día y sin
  comisión. Con 2023 y 2024 negativos, el promedio histórico no dice lo que cobraría hoy.
- **La segunda pregunta (ridge, prueba n.º 9) sigue abierta.** No la he corrido porque la idea la deja
  para cuando el cauce quede en pie o lo pida el humano, y el cauce ha muerto por (b). Además pedía un
  `alpha` «fijo antes de mirar» que la idea no da. La tabla con las 19 variables está guardada en
  `bitacora/contrastes/025_tabla_de_la_014.parquet` (3,0 millones de filas, 560 MB, sin filtrar por
  universo). Si el humano quiere cerrar la familia «precio y volumen propios» a cualquier plazo, correrlo
  son segundos. Pero hay que fijar antes el `alpha` y tener en cuenta el hueco de sesiones de arriba.

**Coste**: ~20 minutos de servidor (una pasada completa de 19,6 minutos con 7 procesos, más ~1,5
minutos entre la prueba de humo con 6 acciones y la comprobación de los huecos de SPY). No se ha usado
`correr.py`.

## El muestreo que se midio

Pegado aqui al terminar la vuelta: el fichero se borra para no acumular,
y con esto el informe se basta solo para reproducir la prueba.

```python
"""IDEA 014: el inventario del creador de mercado se devuelve en la hora siguiente.

A QUIEN LE TOCA LEER ESTO (el implementador): `correr.py` solo sabe etiquetar de cierre a cierre,
en sesiones. Esta hipotesis vive en MINUTOS, asi que la medida real es un contraste aparte, como el
021 (usa `ols_agrupado`, `dentro_de_sesion` y `TRAMOS_MALOS` del motor sin tocarlos). Este fichero
pone lo que si es del creativo: QUE momentos marca y QUE variables ve. No pone el veredicto.

    tabla_ticker(ticker, diario, cargar_minutos, spy_min)   -> una fila por (sesion, hora de decision)
    instantes(...)                                          -> compatibilidad con la firma; NO es la
                                                               medida (marca sesiones con algun evento;
                                                               a 5 sesiones mediria otra cosa)

La tabla se construye UNA vez (es lo caro: ~800.000 ficheros de minutos) y de ella salen la medida
principal, la curva por horizonte (cortes de la misma tabla, no cuentan como prueba) y el modelo de la
segunda pregunta.

CAUSALIDAD. Todo lo que decide en la hora H usa velas con minuto < H. La entrada es la APERTURA de la
vela H+1 (un minuto de margen: la ultima vela de la ventana no se puede cobrar). La sigma y el volumen
"normal" de cada ventana salen de las 20 sesiones ANTERIORES, a la misma hora. La beta es la diaria de 60
sesiones hasta D-1. Nada usa el resto del dia.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# horas de decision, en minutos desde las 9:30. Fijadas AQUI, no se barren: 60 minutos de señal y 60 de
# resultado, sin solaparse. 10:30, 11:30, 12:30, 13:30, 14:30. La ultima sale a las 15:31: no toca la subasta
# ni la vela de las 16:00 (que en Polygon mira al futuro, estado §9.11).
DECISIONES = (60, 120, 180, 240, 300)
VENTANA = 60
SALIDAS = {"s15": 15, "s30": 30, "s60": 60}   # minutos de tenencia desde la entrada (open H+1)
LOOK = 20                                      # sesiones previas para sigma y volumen normal
MIN_VELAS = 45                                 # de 60 minutos de ventana, al menos 45 con operaciones


def _dia_a_arrays(m: pd.DataFrame):
    """Minutos desde las 9:30 (0..389) -> arrays O, H, L, C, V con NaN donde no hubo vela."""
    if m is None or m.empty:
        return None
    ix = m.index
    mod = (ix.hour * 60 + ix.minute) - 570
    ok = (mod >= 0) & (mod < 390)
    if ok.sum() < 200:
        return None
    mod = np.asarray(mod)[ok]
    out = {}
    for k, n in (("Open", "O"), ("High", "H"), ("Low", "L"), ("Close", "C"), ("Volume", "V")):
        a = np.full(390, np.nan)
        a[mod] = m[k].astype(float).to_numpy()[ok]
        out[n] = a
    return out


def _ret(a_open, a_close, i0, i1):
    """log(cierre de la vela i1-1 / apertura de la vela i0). NaN si faltan los extremos."""
    o = a_open[i0]
    c = a_close[i1 - 1]
    if not (np.isfinite(o) and np.isfinite(c) and o > 0 and c > 0):
        return np.nan
    return float(np.log(c / o))


def _px(a_open, a_close, i):
    """Apertura de la vela i; si falta, la primera apertura conocida despues (hasta 3 velas)."""
    for j in range(i, min(i + 4, 390)):
        v = a_open[j]
        if np.isfinite(v) and v > 0:
            return float(v)
    return np.nan


def tabla_ticker(ticker: str, diario: pd.DataFrame, cargar_minutos, spy_min: dict | None = None) -> pd.DataFrame:
    """spy_min: dict {fecha: arrays de SPY} ya cargado (o None: se carga aqui, mas lento)."""
    c_d = diario["Close"].astype(float)
    r_d = np.log(c_d).diff()
    dias = list(diario.index)
    hist = []   # por sesion previa: dict hora -> (residuo ventana, volumen ventana)
    filas = []
    spy_cache = spy_min if spy_min is not None else {}
    # SPY diario para la beta: lo traemos de los minutos del dia (cierre de las 15:59 como aproximacion
    # de la beta, solo se usa HASTA D-1)
    spy_cl = {}

    def spy_arr(dia):
        if dia not in spy_cache:
            spy_cache[dia] = _dia_a_arrays(cargar_minutos("SPY", dia))
        return spy_cache[dia]

    ret_spy_d = {}
    for dia in dias:
        sa = spy_arr(dia)
        if sa is not None and np.isfinite(sa["C"][389 if np.isfinite(sa["C"][389]) else 388]):
            spy_cl[dia] = float(sa["C"][389] if np.isfinite(sa["C"][389]) else sa["C"][388])
    spy_serie = pd.Series(spy_cl).sort_index()
    rspy = np.log(spy_serie).diff().reindex(c_d.index)
    beta = (r_d.rolling(60).cov(rspy) / rspy.rolling(60).var()).shift(1)
    adv = (c_d * diario["Volume"].astype(float)).rolling(20).median().shift(1)   # liquidez hasta D-1
    r_prev = r_d.shift(1)

    for dia in dias:
        a = _dia_a_arrays(cargar_minutos(ticker, dia))
        s = spy_arr(dia)
        b = float(beta.get(dia, np.nan))
        if a is None or s is None or not np.isfinite(b):
            hist.append(None)
            continue
        h_dia = {}
        for H in DECISIONES:
            i0 = H - VENTANA
            nv = int(np.isfinite(a["C"][i0:H]).sum())
            if nv < MIN_VELAS:
                continue
            r_acc = _ret(a["O"], a["C"], i0, H)
            r_spy = _ret(s["O"], s["C"], i0, H)
            if not (np.isfinite(r_acc) and np.isfinite(r_spy)):
                continue
            res = r_acc - b * r_spy
            vol = float(np.nansum(a["V"][i0:H]))
            h_dia[H] = (res, vol)
            # --- normales a esta hora, de las LOOK sesiones anteriores (nunca la de hoy) ---
            prev = [x[H] for x in hist[-LOOK:] if x is not None and H in x]
            if len(prev) < 15:
                continue
            sig = float(np.std([p[0] for p in prev], ddof=1))
            vmed = float(np.median([p[1] for p in prev]))
            if not (sig > 0 and vmed > 0):
                continue
            # --- entrada y salidas (resultado, NO se usa para decidir) ---
            pe = _px(a["O"], a["C"], H + 1)
            pe_s = _px(s["O"], s["C"], H + 1)
            if not (np.isfinite(pe) and np.isfinite(pe_s)):
                continue
            f = {"ticker": ticker, "sesion": dia, "hora": H, "z": res / sig, "vrel": vol / vmed,
                 "sig_h": sig, "beta": b, "r_spy_win": r_spy}
            for nombre, n in SALIDAS.items():
                px = _px(a["O"], a["C"], H + 1 + n)
                ps = _px(s["O"], s["C"], H + 1 + n)
                if np.isfinite(px) and np.isfinite(ps):
                    rr = float(np.log(px / pe))
                    rs = float(np.log(ps / pe_s))
                    f["y_" + nombre] = (rr - b * rs) / sig       # residual frente a SPY, en sigmas de la ventana
                    f["yb_" + nombre] = rr / sig                 # bruto, para mirar que no sea solo el mercado
            # --- variables para la segunda pregunta (todas con minuto < H) ---
            for nombre, n in (("z30", 30), ("z15", 15), ("z5", 5)):
                rr = _ret(a["O"], a["C"], H - n, H)
                rs = _ret(s["O"], s["C"], H - n, H)
                f[nombre] = (rr - b * rs) / (sig * np.sqrt(n / VENTANA)) if np.isfinite(rr) and np.isfinite(rs) else np.nan
            # aceleracion: ritmo de los ultimos 15 min frente al ritmo de los 45 anteriores (en z)
            f["acel"] = f["z15"] - (f["z"] - f["z15"] * np.sqrt(15 / 60)) / np.sqrt(45 / 60) if np.isfinite(f["z15"]) else np.nan
            ro = _ret(a["O"], a["C"], 0, H)
            rso = _ret(s["O"], s["C"], 0, H)
            f["z_desde_apertura"] = (ro - b * rso) / (sig * np.sqrt(H / VENTANA)) if np.isfinite(ro) and np.isfinite(rso) else np.nan
            f["r_spy_desde_apertura"] = rso
            tp = (a["H"][:H] + a["L"][:H] + a["C"][:H]) / 3
            vv = a["V"][:H]
            ok = np.isfinite(tp) & np.isfinite(vv) & (vv > 0)
            if ok.sum() > 10:
                vwap = float((tp[ok] * vv[ok]).sum() / vv[ok].sum())
                f["dist_vwap"] = float(np.log(a["C"][H - 1] / vwap)) / sig if np.isfinite(a["C"][H - 1]) else np.nan
            hi = np.nanmax(a["H"][:H]) if np.isfinite(a["H"][:H]).any() else np.nan
            lo = np.nanmin(a["L"][:H]) if np.isfinite(a["L"][:H]).any() else np.nan
            f["pos_rango_dia"] = float((a["C"][H - 1] - lo) / (hi - lo)) if np.isfinite(hi) and hi > lo else np.nan
            v5 = float(np.nansum(a["V"][H - 5:H]))
            f["vrel_5m"] = v5 / (vol / 12.0) if vol > 0 else np.nan          # forma del volumen DENTRO de la ventana
            f["vol_realizada_15_60"] = (np.nanstd(np.diff(np.log(a["C"][H - 15:H]))) /
                                        max(np.nanstd(np.diff(np.log(a["C"][i0:H]))), 1e-9)) if nv > 50 else np.nan
            f["rango_ventana"] = float(np.log(np.nanmax(a["H"][i0:H]) / np.nanmin(a["L"][i0:H]))) / sig
            f["liq"] = float(np.log(max(adv.get(dia, np.nan), 1))) if np.isfinite(adv.get(dia, np.nan)) else np.nan
            f["res_ayer"] = float(r_prev.get(dia, np.nan)) / max(sig, 1e-9) if np.isfinite(r_prev.get(dia, np.nan)) else np.nan
            f["hueco_noche"] = (float(np.log(a["O"][0] / c_d.shift(1).get(dia, np.nan)))
                                if np.isfinite(a["O"][0]) and np.isfinite(c_d.shift(1).get(dia, np.nan)) else np.nan)
            filas.append(f)
        hist.append(h_dia)
    return pd.DataFrame(filas)


# --------------------------------------------------------------- firma de la casa ----
def instantes(ticker, diario, cargar_minutos):
    """Solo cumple la firma. La medida es intradia (contraste aparte). Marca las sesiones con algun evento
    de la medida principal en cualquier hora de decision (|z| > 1,5 con volumen > 2x normal), por si alguien quiere ver
    el CUSUM-style a 5 sesiones; NO es esta idea."""
    try:
        t = tabla_ticker(ticker, diario, cargar_minutos)
    except Exception:
        return []
    if t.empty:
        return []
    e = t[(t["z"].abs() > 1.5) & (t["vrel"] > 2.0)]
    return list(pd.to_datetime(e["sesion"]).unique())
```
