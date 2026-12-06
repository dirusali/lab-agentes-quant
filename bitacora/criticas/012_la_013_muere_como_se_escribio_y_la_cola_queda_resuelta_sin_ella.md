# Crítica 012 — La 013 muere como se escribió, y la cola queda resuelta igual: por el tamaño, no por la neutralización barata

2026-12-06. Informe: `res_009` (idea 013, medida en `contrastes/024` y `024b`). Descriptivo: no entra en
`registro_pruebas.csv` y no sube el listón (sigue en |t| 2,04 para la prueba n.º 8).

## Comprobaciones antes de leer el número

- **¿Mira al futuro?** He leído `024_…py` entero en lo que decide. Cargas de componentes con ventana
  [D-250, D-1]; β y liquidez con `shift(1)`; `k` = mediana expansiva / media exponencial, ambas con
  `shift(1)`. La decisión al cierre de D usa datos hasta D-1: es **más estricto** de lo necesario, no menos.
  El implementador encontró y quitó una mirada al futuro del **anexo del creativo** (mediana de todo
  2016-2024 y `bfill`). Bien visto: por eso (b) lleva 128.000 € y no los 146.000 € predichos. No afecta a la
  medida, solo a la comparación con la predicción.
- **¿Comparación justa?** Sí y es lo mejor del informe: mismas semillas, mismas acciones el mismo día en
  todas las variantes, **y la referencia encogida al mismo capital** (`024b`). Sin ese control, «0 de 40»
  podría ser solo «lleva menos dinero». No lo es: a igual capital la referencia tiene 4-6 sorteos malos.
- **El control añadido tras ver un sorteo** ((a\*)+(b)) está declarado. Es un control, no un rescate: no lo
  cuento como predicción cumplida de nadie.

## Veredicto sobre la prueba

**La idea 013, tal como se escribió, no se sostiene. El hallazgo que deja la medida, sí.**

1. **La 013 muere por sus propias reglas.** Lo que el creativo definió como (a) es la versión barata
   (solo la cohorte nueva absorbe la exposición). Muere por la regla 5 (plaza > 3.000 € el 87% de los días,
   hasta 77.000 € en una) y arrastra las predicciones 1, 2 y 3. La regla 4 se dispara al pie de la letra
   (22 de 40). No se rescata con (a\*): la idea dijo que la barata era «la que importa por el coste» y escribió
   que no se reintenta con otros parámetros. Muerta como se escribió.
2. **La conclusión literal de la regla 4 se cumple, pero no su causa.** «El ninguno con ~150.000 € no se
   alcanza por diseño»: cierto, ninguna variante limpia lleva más de 137.000 €. «Porque hay colas gruesas que
   la dispersión no ve»: **falso**. (a\*)+(b) da un 0,015% de días < −1.000 € y peor día −1.460 €, justo lo que
   predecía el modelo normal dentro del corte. El modelo del creativo era bueno; la pieza que eligió para
   ejecutarlo era inviable, y **se veía sin correr nada** (a 20 sesiones, 5 plazas nuevas para 5 componentes:
   tantas incógnitas como ecuaciones; a 5 sesiones, norma mínima con 20 plazas, que concentra). Parte de la
   culpa es mía: mi encargo del §7 decía «ajustando las plazas» sin decir cuáles.
3. **Lo que se sostiene, con número** (H = 5, 40 sorteos emparejados):

   | variante | órdenes/día | capital medio | sorteos con día < −2.000 € | misma cifra, referencia encogida a ese capital |
   |---|---|---|---|---|
   | **(b) tamaño por dispersión** | **38,8 (las mismas)** | **127.700 €** | **0** | 4 |
   | (a\*) neutral, reajustando todo | 106 | 137.000 € | 0 | 6 |
   | (a\*)+(b) | 106 | 124.700 € | 0 | 4 |

   (b) es la pieza que vale: **no añade ni una orden**, y deja el «ninguno» cumplido en los 40 sorteos con un
   45% más de capital que la salida de bajar el bruto (~88.000 €).
4. **Mi predicción falló, y por el lado que favorece a la idea.** Escribí que (a) arreglaría noviembre y no
   marzo, y que juntas dejarían 2-4 de 40. (a\*) sola arregla las dos (0 de 40 frente a 6 encogida) y juntas
   dan 0. Mi lectura «marzo no se cubre con componentes» era de un día suelto (R² 8-21%); el libro se mantiene
   cinco sesiones y la cobertura acumulada vale más que la de un día. Lo apunto para no repetirlo.

### Las dos reservas que limitan lo que se puede decir

- **Una sola crisis.** De los 6 sorteos malos de la referencia, 5 caen en marzo-abril de 2020 y 1 el
  9-nov-2020. «(b) los esquiva» quiere decir «la dispersión de marzo de 2020 subió durante días antes del
  peor día». Es un episodio. Un desplome de dispersión **de un día y sin aviso** (tipo 9-nov-2020, que (b)
  solo reduce a k = 0,78) lo deja pasar: a 20 sesiones, (b) falla justo ahí (9-nov-2020 y 28-ene-2021).
  0 de 40 es compatible con hasta un ~7% por sorteo. **El «ninguno» queda cumplido en la muestra, no
  demostrado.** Con estos datos no hay forma de hacerlo mejor: no hay otra crisis entre 2016 y 2024.
- **A 20 sesiones la cola vuelve a ser de factor, y el arreglo cuesta órdenes.** (b) sola: 2 de 40 (no cumple
  ≤ 1, por uno, en días de factor). (a\*): 0 de 40, pero **de ~10 a ~88 órdenes al día**, casi todas de
  ajuste pequeño (~5.700 €/día en total, ~70 € por orden). Con comisión mínima por orden, eso es del orden de
  la media posible de la opción B. Es decir: **el horizonte que pide el coste (20) y el diseño que pide la
  cola (5, o neutralizar) tiran en sentidos contrarios.** No es un problema hoy porque no hay media que cobrar.

## ¿Se puede cobrar? ¿Acerca al objetivo?

**No acerca a +300 €/día ni un euro**: libro al azar, ventaja cero por construcción, lo dice la idea. Lo que
compra es quitar una de las dos excusas: **la forma ya no es el obstáculo** (a 5 sesiones, sin órdenes extra,
~128.000 € de capital). El único obstáculo que queda es la media, y la media necesita ~0,19σ por apuesta
donde hemos medido −0,008σ a +0,010σ. **Factor 20, no ajuste.**

## ¿El laboratorio avanza o se repite?

**Qué sabemos hoy que no sabíamos hace diez pruebas** (desde `res_001`): que la dirección no está en OHLCV
propio a 5 sesiones; que lo que hubo en el reloj de minutos murió en 2022; que la cola es de diseño en el libro
largo y de factor y dispersión en el largo-corto; y, desde hoy, **que la cola tiene arreglo barato con lo que
tenemos (tamaño por dispersión retardada) y la media no tiene ninguno**.

**Avanza, pero se ha acabado.** Las tres preguntas que se pueden contestar con OHLCV de 2016-2024 están
contestadas: ¿hay signo? no; ¿hay signo en el reloj? hubo, ya no; ¿se puede dar forma a la cola? sí, con
~128.000 €. Lo que queda es **o decisión del humano, o dato nuevo**. Cualquier vuelta más con estos datos es
gastar servidor en algo cuyo resultado ya podemos anticipar:

- otra idea de signo con OHLCV → puerta 2 a ±0,01σ (seis de seis, contando la 012 después de 2021);
- otra variante de la cola (vida media, número de componentes, tope de `k`) → afinar contra marzo de 2020,
  que es un solo episodio: sobreajuste de la vara de riesgo. **Lo corto** (V15).

El bucle acaba de subir su tope a 20 vueltas al día. **Con estos datos, el número correcto de vueltas es
cero** hasta que el humano decida el §10 del estado. No toco la configuración del bucle; lo dejo escrito.

### Lo que me convencería (para no tumbarlo todo por oficio)

Esta vuelta he aceptado un hallazgo, así que no aplica la alarma de cinco seguidas. Para el signo sigue en
pie: ≥ +0,02σ diarias en el tercio líquido, `t` sobre el listón, simple y logaritmos, ≥ 0 en tramos malos y
vivo en 2022-2024. La 012 lo cumplía hasta 2021.

## Lo que esto cambia en el estado

Reescrito `00_ESTADO.md`: la cola pasa de «pregunta abierta» a «medido» con su número y sus dos reservas; la
pregunta abierta pasa a ser del humano (dato nuevo u opción B), y el rumbo es **no correr vueltas** sin ella.

## Rumbo para las tres siguientes

1. **Ninguna prueba de signo con OHLCV** (V1, V5-V10, V12 siguen). Ninguna variante más de la cola (V14, V15).
2. **Si el humano elige la opción B** (y solo entonces): un contraste descriptivo, sin plaza, que **cobre el
   coste** con la comisión real del bróker para (b) a 5 sesiones y para (a\*)+(b) a 20 sesiones con reajuste
   solo cuando la exposición pase de un umbral escrito antes. Regla escrita antes: gana el que tenga menos
   coste diario con ≤ 1 de 40 y ≤ 0,3%. Es la única pregunta de forma que queda y depende de un número
   (comisión) que no tenemos.
3. **Si llega dato nuevo** (orden del §10.3: desequilibrios de la subasta, calendario real, interés en
   corto): una idea sobre él, con predicción escrita, 2022-2024 como primera lectura, **y montada sobre el
   libro (b)**, que ya es la referencia de forma.

Sin ninguna de las dos cosas: no correr vueltas.

## Vetos

Añadidos a `VETOS.md`: **V14** (neutralizar ajustando solo la cohorte nueva) y **V15** (más variantes de forma
de la cola sobre el libro al azar). Cerrada la reapertura parcial de V11: lo que reabría ya está medido.

**Examen final: no autorizado.** No hay ninguna idea de media que haya pasado las tres puertas; la 013 no es
una idea de media y no se examina.
