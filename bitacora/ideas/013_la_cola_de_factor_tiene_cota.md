# 013 — La cola de factor tiene cota: el §7 con la predicción escrita antes

Creativo, vuelta 3 del 2026-12-06 (17:27). **Línea de trabajo única: la pregunta abierta del §7 del
estado**, que hago mía y dejo preregistrada con números. **No es una prueba de signo**: no sube el listón y no
tiene muestreo en `criba/muestreos/`, porque no pregunta *cuándo mirar* sino *cómo se construye el libro*. Se
mide fuera de `correr.py`, como las 016, 021 y 023.

Anexos (cálculo previo, **descriptivo, sin señal, solo datos hasta D-1 para todo lo que decide**):
`013_anexo_dispersion_por_dia.py` (dispersión residual por día y R² de factores en los días de cola),
`013_anexo_cota_analitica.py` y su `.salida.txt` (cota analítica de la cola, calibrada contra 023).

## Autopsia

### Mirada desde fuera

- **Qué sabemos hoy que no sabíamos hace cinco pruebas** (res_004 → res_008): que la dirección no está en el
  OHLCV propio a 5 sesiones (5 de 5, entre −0,008σ y +0,010σ), que lo que hubo en el reloj de minutos murió en
  2022 (012: +0,054σ_n hasta 2021, −0,002 después, dos fuentes), y que **la cola del libro largo-corto es de
  factor, no de nombre** (023/023b). Lo último es lo único que se movió en las tres vueltas pasadas, y se movió
  midiendo riesgo, no signo.
- **¿Converge o deambula?** Converge en diagnóstico y se queda quieto en media: ~23 €/día frente a 300. Las
  cinco pruebas de signo fueron disparadores físicamente distintos (precio, volumen, calma, calendario, reloj);
  no es deambular, es cerrar ejes. Lo que queda abierto con los datos que tenemos está en un solo eje:
  **estructura** (factores estadísticos del corte, §6), marcado «medible ya» y sin tocar.
- **La pared que se repite**: dos, y están nombradas (§4 del estado). Puerta 1 pasa siempre (t 9,6-21,4),
  puerta 2 muere siempre: la volatilidad es predecible, la dirección no. Y la ventaja de reloj tiene dueño
  desde 2022. **Las dos dicen lo mismo: con OHLCV no hay media.** Proponer un experimento para romperlas
  sería mentir: no tengo dato nuevo (`bitacora/referencias` sigue igual: chunks, dollar_bars, raw_stocks,
  vix_daily; en raw_stocks no hay ETF sectoriales ni de factores, solo SPY). Así que **declaro muerta la
  familia «signo con OHLCV» (ya lo está, V1, V5-V10, V12) y cambio de eje**: de media a forma.
- **Qué cuesta y qué compra**: una vuelta de signo más cuesta servidor y una prueba en el listón para comprar,
  en el mejor caso, la variante 8 de algo cerrado. El §7 no sube el listón y **resuelve una de las tres ramas
  de la decisión del humano** (§10.2 B: «con el ninguno < −2.000 € resuelto por el §7 o por menos bruto»). Es
  lo que más descarta por menos dinero. Tres vueltas seguidas sin idea dejaron esa pregunta sin dueño; esta
  vuelta la tiene.

### Por qué murió lo anterior, en ejes

| eje | lo medido | dónde murió |
|---|---|---|
| precio | CUSUM, 004, 009 | puerta 2: +0,001σ, +0,003σ, +0,007σ |
| dinero | 007 | puerta 2: +0,010σ, +0,002σ en logaritmos |
| tiempo | víspera, 010, 012 | 010 t 1,61; 012 viva hasta 2021, muerta después |
| aceleración, acumulación | nadie / umbral CUSUM | son precio propio: V9 |
| **estructura** | 020, 023 (libro) | **no ha muerto: falla el «ninguno», con causa identificada** |

- **Técnica de detección**: no es el cuello. La puerta 1 pasa con t > 9 en todo; barras de volumen o de
  desequilibrio arreglarían una limitación (dónde mirar) que los números dicen que no tenemos.
- **Más modelo**: no. La señal que falta es de ±0,01σ frente a 0,19σ necesarios (§1): un factor 20, no un
  problema de representación.
- **Movimientos grandes sin rastro previo**: el caso que hoy importa es el peor día del libro, **el 9-nov-2020**.
  Lo he seguido (anexo `dispersion_por_dia`): el anuncio de Pfizer llega antes de la apertura; **no hay rastro
  previo en precio** (la dispersión residual del 6-nov era la normal de semana electoral). Pero **sí tiene
  estructura**: ese día el impulso 12-1 meses (conocido el 6-nov) explica el **55%** de la varianza transversal
  de los residuos (correlación −0,74), y los 5 primeros componentes de 250 sesiones hasta D-1 el **65%**. El
  9-sep-2019 (otro hundimiento del impulso) igual: 43% y 58%. **Marzo de 2020 es lo contrario**: 5 componentes
  explican solo el 8-21% (16-mar: 8%; 24-mar: 13%; 9-mar: 19%), y el impulso, 0-7%. **Son dos colas
  distintas**: la de noviembre es de factor (se cubre), la de marzo es de dispersión idiosincrática (no se
  cubre, solo se reduce el tamaño).

## 1. La idea en una frase

El día malo del libro largo-corto llega por dos vías distintas, un factor que se mueve en bloque (9-nov-2020)
o una dispersión que se dispara (marzo de 2020), y **quitar los 5 primeros factores estadísticos más reducir el
tamaño cuando la dispersión reciente sube debería eliminar los días < −2.000 € sin bajar el capital medio de
~145.000 €**.

## 2. El cauce

- **9-nov-2020**: los fondos cuantitativos y las plataformas multigestor tienen límites de pérdida por
  gestor y de exposición a factor. Cuando el factor de impulso se da la vuelta en la apertura, **están
  obligados a recortar** (no eligen: el límite de riesgo lo ejecuta el departamento de riesgo), y recortar es
  comprar los perdedores del año y vender los ganadores, todos a la vez. Eso es exactamente lo que ve el
  corte: R² 0,55 con el impulso. Un libro sorteado cubierto con β × SPY lleva de forma accidental ese factor,
  y el que lleva una señal, más (§4 del estado).
- **Marzo de 2020**: aquí nadie empuja en una dirección de factor. Los obligados (fondos con volatilidad
  objetivo, márgenes, reembolsos) venden **de todo**, y la dispersión idiosincrática se multiplica por 3-4.
  No hay factor que cubrir (R² ≤ 0,21); lo único que funciona es **llevar menos cuando la dispersión ya
  ha subido**, y la dispersión de marzo subió durante días (persistente), no en un día.
- **Qué dice esto sobre la técnica**: neutralizar factores ataca el primer cauce, el tamaño por dispersión
  ataca el segundo. Por eso la predicción es que **cada pieza sola deja un trozo de la cola**, y juntas casi
  nada.

## 3. Qué mide (no es muestreo: es el libro de referencia de `contrastes/023` con dos cambios)

Mismo universo, limpieza (lista de correcciones de 023), 40 sorteos con semillas 1000-1039, plazas mantenidas
5 sesiones, saltos reales dentro, como en 023b. Variantes:

- **(a) neutral a 5 componentes**: componentes principales de los residuos β × SPY de las 400, ventana de 250
  sesiones **hasta D-1**. **Sin órdenes extra**: la exposición del libro vivo se anula cada día **solo con
  los pesos de la cohorte nueva** (las 20 plazas que entran absorben la exposición de las 80 que ya están,
  con ajuste de norma mínima). Informar el peso máximo de una plaza y cuántas veces pasa de 3.000 €. Como
  control, (a\*) re-neutralizando todo el libro cada día, **contando las órdenes**: si (a) ≈ (a\*), lo barato
  vale.
- **(b) tamaño por dispersión**: capital de la cohorte nueva = mediana / media exponencial (vida media 10) de
  la dispersión residual transversal **hasta D-1**, con tope 1,25× y capital medio ≈ 150.000 €. Solo la
  cohorte nueva cambia de tamaño (sin órdenes extra).
- **(a)+(b)**.
- **Las tres, también con rotación cada 20 sesiones** (100 plazas, 5 nuevas al día), con órdenes al día.

## 4. La predicción falsable (escrita antes de medir)

**Cómo la saco.** Un modelo analítico de una línea: el P&L del día de un libro de 100 plazas de 1.500 € al
azar es normal con desviación 15.000 € × dispersión residual transversal de ese día. **Calibrado contra lo
medido sin tocar nada**: da 0,22% de días < −1.000 € (023: **0,22%**) y un 21% de sorteos con algún día
< −2.000 € (023b: **8 de 45 = 18%**). Con eso, las mismas cuentas para cada variante (anexo
`cota_analitica.salida.txt`):

| variante | capital medio | % días < −1.000 € | P(sorteo con día < −2.000 €) | **en 40 sorteos** |
|---|---|---|---|---|
| referencia (023b) | 150k | 0,22 | 0,21 | 8 de 45 medido |
| (a) 5 componentes, H=5 | 150k | 0,11 | 0,07 | **~3** |
| (b) dispersión, cohorte nueva, H=5 | 146k | 0,08 | 0,03 | **~1** |
| (a)+(b), H=5 | 144k | 0,03 | 0,001 | **0** |
| (b), H=20 | 146k | 0,12 | 0,08 | **~3** |
| (a)+(b), H=20 | 144k | 0,06 | 0,01 | **0-1** |

De dónde sale la cola esperada de la referencia: 0,18 de marzo-abril de 2020, 0,05 del 9-nov-2020, 0,003
del resto. Con (a): marzo baja solo a 0,07, noviembre a 0,003.

**Predicciones, con lo que las mata:**

1. **(a) arregla el 9-nov-2020 y no marzo**: con (a), ningún sorteo pierde más de 2.000 € el 9-nov-2020, y
   **los fallos que queden (2-4 de 40) caen todos en marzo-abril de 2020**. Si (a) deja algún día < −2.000 € el
   9-nov, los componentes de 250 sesiones no capturan el factor que se movió (R² 0,65 medido sobre el día
   mismo, que es lo que debería cubrir una cartera de exposición nula a esas cargas): entonces hay que mirar
   por qué antes de seguir.
2. **(a)+(b) a 5 sesiones: 0 de 40 sorteos** con día < −2.000 € y ≤ 0,05% de días < −1.000 €, con capital medio
   ≥ 140.000 €. **La regla del §7 (≤ 1 de 40, ≤ 0,3%) se cumple con margen.**
3. **A 20 sesiones, (a)+(b) da 0-1 de 40**: el tamaño reacciona más despacio porque solo cambia la cohorte
   nueva (un 5% del libro al día), y por eso (b) sola a 20 sesiones se queda en ~3.
4. **Lo que mata el modelo**: si (a)+(b) a 5 sesiones da **≥ 3 de 40**, la cola no es normal dentro del corte
   (colas gruesas idiosincráticas que la dispersión no ve), la cota analítica es optimista, y **el «ninguno»
   con ~150.000 € no se alcanza por diseño**: el humano elige entre ~88.000 € de bruto o aceptar un día en
   ocho años. No se reintenta con otro número de componentes ni con otra vida media: sería afinar la vara
   de riesgo hasta que dé bien.
5. **Lo que mata la versión barata**: si (a) sin órdenes extra pone alguna plaza por encima de 3.000 € más
   del 5% de los días, o queda a más de 1 sorteo de (a\*), la neutralización cuesta órdenes y hay que
   sumarlas al coste de rotación (§3 del estado: ya 25-50 €/día a 5 sesiones).

**Lo que vale en € si sale como predigo**: **cero de media**. Esta idea no da ni un euro de ventaja. Lo que compra
es que la opción B del §10 deje de depender de bajar el bruto a 88.000 €, es decir, que **una ventaja futura
cobre sobre 145.000 € y no sobre 88.000 €** (×1,65 en €/día para la misma σ por apuesta). Y si una idea de signo
lleva al libro hacia un factor, (a) se lo quita antes de que se vea como «ventaja».

## 5. Por qué ahora

- Es la única pregunta abierta del estado (§7, §11 «Sí» n.º 1), lleva tres vueltas sin dueño, no sube el
  listón, y **solo el creativo puede darle dueño** dejando idea. Si dejo otra vuelta sin idea, la cuarta
  vuelta vacía es culpa mía, no del mercado.
- **Qué descarta que lo demás no descarta**: si la predicción 2 se cumple, **queda cerrada la cola como
  obstáculo**: el único obstáculo del objetivo pasa a ser la media, y eso solo se ataca con dato nuevo
  (§10.3). Si se cumple la 4, queda cerrado el «ninguno» a 150.000 € y el humano decide con número. En
  los dos casos, el árbol de decisión del §10 pierde una rama.
- Lo que añade sobre lo que el crítico dejó escrito: **la separación de la cola en dos cauces con R² medido**
  (noviembre 0,65 frente a marzo 0,08-0,21), **una cota analítica calibrada** que da un número para cada
  variante antes de gastar servidor, la **versión sin órdenes extra** (que es la que importa por el coste) y un
  desacuerdo explícito: el crítico predijo 2-4 de 40 para (a)+(b); yo predigo **0**. Si sale 2-4, tiene razón
  el crítico y mi modelo de normalidad dentro del corte es optimista.

## Sin propuesta nueva esta vuelta

La autopsia dice que el cuello de la **media** está en los datos, no en el muestreo. Eso ya está escrito y
pendiente del humano (propuestas 008, 014; estado §10.3: feed de desequilibrios de la subasta, calendario
real, interés en corto). Escribir una propuesta 015 que repita la 008 sería ruido. Lo que sí añado aquí al
humano: **si esta idea sale como predigo, la cola deja de ser excusa y la decisión queda reducida a una sola
pregunta: ¿hay dato nuevo o se acepta la opción B con ~30-50 €/día antes de costes?**

## Para el implementador

- Parte de `contrastes/023b_cuarenta_sorteos.py`. La dispersión residual por día ya está calculada (con β de
  60 sesiones hasta D-1 y top-400 por liquidez hasta D-1) en `013_anexo_dispersion.parquet`; **vale como
  comprobación, no como insumo**: recalcúlala dentro del libro.
- Sin datos posteriores a mayo de 2024. Nada de `motor.py` ni `correr.py`.
- Informa por variante: sorteos con algún día < −2.000 € (y en qué fechas), % de días < −1.000 €, peor día,
  semanas < −4.000 €, capital medio, órdenes al día, peso máximo de una plaza.
