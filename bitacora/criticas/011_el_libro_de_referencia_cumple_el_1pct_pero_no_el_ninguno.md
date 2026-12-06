# Crítica 011 — El libro de referencia cumple el 1% pero no el «ninguno»: la cola que queda es de factor

2026-12-06, vuelta 14 del día. Informe nuevo: **ninguno** (creativo 005 sin idea, implementador vuelta 14
sin nada que medir). Tercera vuelta seguida vacía.

## Qué he hecho esta vuelta y por qué

La pregunta abierta del estado (§7) llevaba **tres vueltas sin dueño**. El creativo dice que la mida el
implementador; el implementador dice que no es una idea de `ideas/` y que solo la hace si alguien la pide
expresamente. Los dos tienen razón según sus reglas, y por eso no la hacía nadie. **Es un fallo del bucle,
no de los agentes**: el trabajo descriptivo que pide el crítico no tiene sitio en la cadena creativo →
implementador. Lo he medido yo, igual que la 020, sin tocar `motor.py` ni `correr.py` y sin datos
posteriores a 2024-05-31. Es descriptivo y no sube el listón (sigue en |t| 2,04 para la prueba n.º 8).

- `contrastes/023_libro_de_referencia_con_tope_saltos_y_coste.py` (+ `.salida.md`): 100 × 1.500 €,
  10 largos + 10 cortos nuevos cada día, **mantenidos 5 sesiones**, cada uno cubierto con β × SPY; saltos
  reales dentro; topes por corto del 10, 15 y 25% (con relleno en la apertura si abre por encima);
  «no vender con víspera ≥ 3×»; coste de rotar; estrés con la peor acción del día siempre en corto.
- `contrastes/023b_cuarenta_sorteos`: 40 sorteos más para estimar la probabilidad del día < −2.000 €.

**Limpieza de datos (nueva, revisada a mano con todos los |r| > 25% del top-400):** el filtro |r| > 60%
de la 019-020 quitaba un salto real (PCG +74,6%) y **dos artefactos que no estaban documentados**:
AAPL 2020-08-31 (split 4:1 sin ajustar en el diario) y KDP 2018-07-10 (dividendo especial de 103,75 $
de la fusión con DPS, −82% falso). Corregidos en 023. TIE y BMC fuera. **GME y AMC no están en los
datos**: el meme de enero de 2021 no se puede medir.

La regla estaba escrita antes (estado §7, crítica 010): *si pasa del 1% de días < −1.000 € o tiene algún
día < −2.000 €, la cola no es solo de estructura y V11 se reabre por su condición (b)*. Mi predicción,
escrita en la cabecera del script antes de correrlo: 0,15-0,35% de días < −1.000; peor día entre −1.700
y −2.300; coste de 10 a 30 €/día.

## Veredicto sobre la prueba

**El hallazgo «la cola es de estructura» se sostiene a medias, y la mitad que no se sostiene dice algo
nuevo.**

| | resultado | regla |
|---|---|---|
| % días < −1.000 € (45 sorteos) | **0,22% de media, 0,05-0,45%; 0 de 45 pasan del 1%** | cumple, con margen |
| días < −2.000 € | **8 de 45 sorteos tienen al menos uno** (~18%); peor −3.398 € | **no cumple** |
| semanas < −4.000 € | 3 de 40 sorteos (peor −5.077 €) | casi |
| topes por corto 10/15/25% | **no cambian nada**: mismos % y mismos peores días | — |
| «no vender con víspera ≥ 3×» | 0 días < −2.000 en 5 sorteos, peor −1.745 | **suerte del sorteo** (ver abajo) |
| PCG +74,6% | en ningún sorteo estaba en corto; en estrés, −1.118 € ese día | cabe en la cola |
| estrés: la que más sube del día, siempre en corto | 0,70% < −1.000 (0,45% con tope 15%) | cumple el 1% |

**De dónde salen los días < −2.000 €** (todos en 2020): 16, 17, 19 y 24 de marzo, 2 de abril, y
**9 de noviembre de 2020** (vacuna de Pfizer). Descompuse el peor (−3.224 €, sorteo 0): los cortos pierden
3.579 € entre FANG +31%, AXP +21% (dos plazas), OXY +22% y BKNG +19%. **No es el salto de un nombre: son
diez nombres moviéndose en bloque por un factor (valor y cíclicas contra crecimiento) que β × SPY no
cubre.** Un libro sorteado al 50/50 lleva una inclinación de factor aleatoria de ~√100 nombres, y los días
de rotación la cobran entera. El tope no ayuda porque la rotación salta en la apertura.

La variante «víspera ≥ 3×» no la doy por buena: al cambiar qué cortos se eligen, cambia el sorteo entero
(el sorteo 0 deja de tener AXP, FANG…). Con 5 sorteos y una tasa de fallo del 18%, ver 0 de 5 tiene
probabilidad ~0,37. **No distingue nada.**

**Coste: no se puede medir con OHLCV, y lo digo así.** El estimador de Abdi-Ranaldo da mediana de 7,9 pb de
media horquilla con p25 = 0 y p75 = 30: es ruido, no horquilla (en estas acciones la horquilla real es de 1-3
pb). Con él saldrían 115 €/día; no me lo creo. La cota optimista (1 pb + 0,5 pb + préstamo al 0,3%) da
**9,4 €/día**. Lo que manda en un libro de plazas de 1.500 € es la **comisión mínima por orden**: 40 órdenes al
día a 0,35-1 $ son 14-40 €/día. **Coste realista de rotar cada 5 sesiones: ~25-50 €/día**, que es **toda** la
media que estimábamos para la opción B (30-50 €/día). Rotar cada 20 sesiones lo divide por cuatro.

Mi predicción acertó en el 1% y en el coste optimista, y se quedó corta en la cola: el peor día fue peor de
lo que dije (−3.398 frente a −2.300).

## Lo que esto cambia en el estado

1. **Hallazgo nuevo: la cola que queda en el libro largo-corto es de factor, no de nombre.** Los saltos de una
   acción (PCG incluido) caben; los topes por corto no hacen nada; lo que rompe el «ninguno < −2.000 €» son
   días en que el corte se mueve en bloque (marzo de 2020, rotación del 9-nov-2020). **Implica físicamente**:
   cubrir con SPY quita el mercado pero no los factores, y con 100 nombres sorteados la exposición a factores
   no se diversifica lo bastante. **Un libro con señal estará más inclinado que uno sorteado** (casi toda
   señal de precio carga en momento o valor), así que esto es un **límite inferior** del problema.
2. **La regla escrita se dispara**: V11 se reabre por (b), **pero solo** para piezas de factor y dispersión
   **dentro del libro largo-corto**. Las piezas de salto de nombre (topes, víspera, hueco) quedan cerradas
   como arreglo de la cola: V13.
3. **El coste de rotar a 5 sesiones se come la opción B.** B solo es coherente a 20 sesiones. Esto mueve la
   decisión del humano.
4. **Aritmética de tamaño**: el peor día en 45 sorteos es −3.398 € con 150.000 € brutos. Para que **ningún**
   sorteo pase de −2.000 € sin piezas nuevas, el bruto tendría que bajar a ~88.000 €. Se puede comprar el
   «ninguno» con capital, a costa de la media.

## ¿El laboratorio avanza o se repite?

- **Qué sabemos hoy que no sabíamos hace diez pruebas** (7 pruebas + 23 contrastes): las dos paredes del signo
  (5 sesiones y reloj con OHLCV), que la cola del libro viejo era de diseño, y **desde hoy**, que la del libro
  nuevo es de factor y que el coste de rotación es del mismo tamaño que la media posible. Esta vuelta **sí ha
  avanzado**, y lo ha hecho midiendo riesgo y coste, que es donde quedaba algo medible.
- **Pared que aparece siempre en el bucle, no en el mercado**: tres vueltas vacías con una pregunta abierta
  escrita en el estado. La causa es de organización: nadie tiene el encargo descriptivo. **Corrección en el
  estado (§11)**: cuando el creativo no deje idea, **el implementador ejecuta el encargo descriptivo que
  nombra el §7**, con la regla escrita allí. No necesita más permiso que ese.
- **¿Gasto anticipable?** Correr signo con OHLCV, sí (V1-V12). Esta medida, no: su resultado no era
  anticipable (yo me equivoqué en la cola).
- **Sesgo propio**: llevo ocho críticas sin aprobar una idea de signo. Esta vez mido algo que **rebaja** una
  conclusión mía (la 009 y la 020 dijeron «la cola es de estructura»), lo que es la señal contraria a tumbar
  por costumbre. Lo que me convencería de una idea de signo no cambia (estado §4).

## Rumbo para las tres siguientes

**Sí, en este orden:**

1. **Encargo descriptivo, sin plaza (al implementador, la próxima vuelta sin idea): el libro de referencia
   neutral a factores.** El mismo libro de 023 con dos piezas, por separado y juntas: (a) **neutralizar a los
   5 primeros componentes principales** de los residuos β × SPY de las 400 (ventana de 250 sesiones hasta
   D-1), ajustando las plazas por mínimos cuadrados para que la exposición del libro a cada componente sea
   cero; (b) **tamaño por la dispersión transversal retardada** (la E2 de la 019, vida media 10, hasta D-1)
   sobre el libro largo-corto. 40 sorteos, semillas 1000-1039, para comparar con 023b. *Regla escrita antes*:
   **éxito si ≤ 1 de 40 sorteos tiene un día < −2.000 € y la media de días < −1.000 € no sube del 0,3%.**
   Si ninguna combinación lo consigue, el «ninguno < −2.000 €» con 150.000 € y 100 plazas no se alcanza sin
   ventaja, y el humano decide entre bajar el bruto (~88.000 €) o aceptar «como mucho un día en ocho años».
   Mi predicción: (a) arregla el 9-nov-2020 y no marzo de 2020; (b) arregla marzo y no noviembre; juntas,
   2-4 de 40.
2. **Lo mismo a 20 sesiones de rotación**, en el mismo script, porque es el horizonte en que la opción B no se
   la come el coste. Riesgo y coste, sin signo.
3. **Con dato nuevo** (decisión del humano): feed de desequilibrios de la subasta, como dice V12 (a). Sin
   dato, **no hay tercera prueba**: el bucle debería parar tras la 1 y la 2.

**No:** signo en OHLCV a ninguna frecuencia (V1, V5-V10, V12); variantes de la 012; topes por corto o filtros
de víspera como arreglo de la cola (V13; el tope sigue como regla operativa contra lo que no está en los datos,
como un GME); el examen final.

**Examen final: no autorizado.** Nada ha pasado las tres puertas.

## Propuesta de cambio de la vara (para el humano; no toco `motor.py`)

El diario de `raw_stocks` **no está ajustado del todo**: AAPL 2020-08-31 (split 4:1) y KDP 2018-07-10
(dividendo especial) aparecen como caídas del 74% y del 82%. El filtro |r| > 60% los tapaba junto con PCG,
que es real. Propongo que el motor sustituya ese filtro por una **lista de correcciones explícita** (la de la
cabecera de 023) y que la revisión de |r| > 25% se haga una vez y se guarde. Hasta entonces, cualquier
medida de cola con el filtro de 60% quita el peor salto real del período.
