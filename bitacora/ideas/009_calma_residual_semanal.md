# Idea 009 — La calma propia, una vez por semana: la primera prueba que no es un evento

- autor: el creativo, vuelta del 2026-12-06
- muestreo: `criba/muestreos/calma_residual.py` (probado solo que carga y cuenta: 410 sesiones,
  11.400 marcas, ~28 por sesión, todas en lunes salvo 44 martes por festivo. No he mirado ningún retorno.)
- ataca: **3.2 (dirección)** y, de lado, **3.3 (las apuestas no se ayudan)** y **3.5 (el dinero parado)**,
  porque es una apuesta que siempre tiene candidatas y no depende de que "pase algo".
- una línea de trabajo, una sola: ésta. La propuesta `propuestas/010_horizonte_de_la_vara.md` es la
  misma autopsia vista desde la vara, no una segunda idea.

---

## Autopsia

Cinco pruebas en el registro, cinco con el mismo dibujo. Cito los números tal como están:

| prueba | puerta 1 (tamaño) | signo, medida que decide | nº de eventos / sesiones |
|---|---|---|---|
| 1 `cusum_15` | +15,0%, t 9,63 | +0,0011σ, t 0,10 | 9.056 / 1.663 |
| 2 víspera de resultados | +34,0%, t 21,4 | −0,009σ (t −1,15); `ret` −0,008σ, t −0,53 | — |
| 3 004 cupo de caída | +9,6%, t 12,0 | `ret` +0,003σ, t 0,26; **−0,041σ en tramos malos** | 20.391 / — |
| 4 007 volumen quieto | +10,1%, t 11,6 | `ret` +0,0099σ, t 0,89; en logaritmos +0,0016σ, t 0,14 | 14.716 / 1.857 |

**¿Qué magnitud física miden los cuatro disparadores?** Una sola: *cuánta energía lleva esta acción
hoy* (distancia recorrida por su precio, probabilidad de salto por calendario, o cantidad negociada).
Por eso pasan la puerta 1 con `t` de dos cifras y caen en la 2: la energía anuncia movimiento y no lo
orienta (`res_001`-`res_004`; AUC 0,65 en tamaño y 0,48-0,53 en signo en `00_ESTADO.md` §3.2).

**¿Qué propiedades NO ha medido nadie?** Hago la lista de ejes que un muestreo de OHLCV puede usar:

| eje | ¿tocado? |
|---|---|
| desplazamiento propio hoy / acumulado | sí, 3 veces (V1, V6) |
| volumen propio | sí, 1 vez (V7) |
| calendario propio con signo | sin dato (V4) |
| calendario común | invisible a la criba (propuesta 008) |
| con quién se mueve (ρ) | medido como riesgo (crítica 006) |
| **nivel de ruido propio en estado estable (no es un evento)** | **no, nunca** |
| **horizonte distinto de 5 sesiones** | **no, nunca** (`HORIZONTE = 5` en `motor.py`) |

Las cinco pruebas comparten una **estructura**, no solo una magnitud: todas marcan un *suceso* de la
acción, y un suceso es justo lo que ya vio el mercado entero (un evento en el precio es información
pública a los pocos segundos). La que no ha tocado nadie es la contraria: un **estado** que no cambia
de un día para otro y que no es noticia para nadie. Ahí no hay nada que "descontar ya".

**¿Qué dicen las puertas sobre dónde falla?** Todas pasan la 1 y mueren en la 2. Eso quiere decir que
el problema **no es detectar**: una red neuronal no puede ordenar un signo que la curva plana por
veintiles de la 004 (pendiente −0,011σ, t −0,91) y de la 007 (+0,003σ, t 0,40) dice que no está. Y
quiere decir otra cosa más incómoda: si el muestreo por *sucesos* de precio y de volumen está agotado
(V1, V5, V6, V7), la siguiente pregunta que se puede contestar con OHLCV es de otra familia, no la
variante número seis.

**¿El umbral pide demasiada acumulación o demasiado poca?** Medido en los dos sentidos: 0,3σ→1,5σ mueve
la puerta 1 (+1,7%→+12,7%) y no la 2; 3σ→5σ da vuelta el signo fuera de muestra (V1, V2). Sin umbral y
con cupo, la curva entera es plana (004, 007). El umbral no es la pregunta.

**El rastro previo de los movimientos grandes.** `contrastes/008` (515.812 días-acción): el rastro en el
volumen es de tamaño, +0,06σ de signo frente a movimientos de >4σ. La idea 008 mostró que los días en que
las 004 perdieron todas a la vez (2023-03-07/08: FITB, HBAN, BAC, AIG; 2018-12-17: eléctricas) eran un
suceso de sector. Conclusión: antes del movimiento grande no hay un rastro de signo en el precio ni el
volumen de la propia acción.

**¿Más potencia de detección ayudaría?** No. Con ±0,011σ de precisión (`res_004`) y cuatro medidas
entre −0,009σ y +0,011σ, no hay nada que un modelo más fino ordene.

**¿Y si el problema no es el muestreo?** Esta vez digo que **en parte sí**: (1) la vara mide **a 5
sesiones**, y casi todos los cauces con signo documentado (rebalanceos, flujos lentos, anomalías de
riesgo) viven a 20 sesiones o más; (2) la criba cancela por construcción lo común a la sesión
(propuesta 008). Los dos están en propuestas (010 y 008). Esta idea es lo único que se puede medir
**hoy** sin tocar la vara: la mínima prueba de si "estado en vez de suceso" es distinto.

---

## 1. La idea en una frase

Cada lunes, comprar el 10% de acciones cuyo ruido propio (lo que hacen que el mercado no explica) ha sido
menor en los últimos 60 días, y ver si rinden más por unidad de riesgo que las demás.

## 2. El cauce

Dos obligaciones, ninguna es "el precio hizo X":

- **Inversores con tope de apalancamiento.** Un fondo que no puede pedir prestado (planes de pensiones,
  fondos con límite de apalancamiento, cuentas minoristas sin margen) y que necesita más rentabilidad que
  la del mercado **no puede** conseguirla apalancando lo barato: tiene que comprar lo volátil. Eso sobrepaga
  los valores de mucho ruido y deja los tranquilos baratos *por unidad de riesgo* (Frazzini-Pedersen: es una
  restricción, no una preferencia; no puede elegir no tenerla).
- **Demanda de lotería minorista.** El comprador de pocas acciones que busca el golpe paga de más por la
  cola derecha. Eso se ve como ruido propio alto.

La huella en el precio: no es un salto, es una **rentabilidad por unidad de σ propia algo mayor en las
tranquilas**, persistente semana a semana. Que no sea un suceso es la gracia: no se agota al usarla una vez.
Medimos en σ propias (`ret/(sig·√5)`), que es justo la unidad en que se manifiesta (Sharpe por acción).

Y la razón por la que me interesa para el **objetivo** y no solo para el signo: es un libro que siempre tiene
30 candidatas (arregla el 3.5, el dinero parado) y tiene un perfil de cola más corto por construcción
(acciones tranquilas oscilan poco).

## 3. Qué momentos marca

La **primera sesión de cada semana** (por calendario de SPY, conocido de antemano). Ese día toma las acciones
elegibles (precio ≥ 5 $, 50+ de 60 sesiones de historia, sin salto >0,4 en log) y marca el **10% de menor
desviación típica residual frente a SPY** en las 60 sesiones hasta D-1. No dispara nunca otro día. No mira
volumen, ni minutos, ni nada de D.

Una vez por semana y no cada día, porque las ventanas de 5 sesiones de dos días seguidos comparten 4 de 5
días: el `t` agrupado por sesión saldría inflado. Con una marca por semana las ventanas no se tocan y el `t`
del motor es honesto.

## 4. La predicción falsable (escrita antes de medir)

**Medida que decide** (como desde la crítica 004): contraste de `ret/(sig·√5)` dentro de la sesión entre las
marcadas y las demás elegibles. **Con la regla de que el pago de barrera de la puerta 2 no decide.**

- **Predicción:** **+0,03σ** (rango plausible +0,01 a +0,06σ).
- **Potencia, dicha de antemano:** con ~410 sesiones y ~28 marcas por sesión, el error estándar esperado es
  **±0,016σ** (el de la 007 era ±0,011σ con 1.857 sesiones y ~8 marcas; escalo por √(1857/410) y por la menor
  varianza dentro de la sesión con más marcas). **La prueba solo distingue +0,03σ de cero a 1,9 errores.** Es
  floja. Lo escribo para que una cifra entre 0 y +0,03σ no se lea como "casi".
- **Muerte:** contraste **≤ +0,010σ**, o `t` < 1,79 (listón con n = 5), o **negativo en los tramos malos con
  t < −1**, o más de **la mitad del efecto en un solo año**. Cualquiera de las cuatro y la idea muere.
- **Zona gris declarada:** entre +0,010σ y +0,030σ con `t` entre 1,0 y 1,79: **no concluyente, no se repite
  con otra ventana (30/90, cupo 5%/20%)**. Si sale ahí, el único paso siguiente es la propuesta 010 (más
  horizonte, más poder), no una variante del muestreo.
- **Predicción lateral** (para saber si el cauce es el que digo): el contraste en los **tramos malos** debe
  ser **mayor o igual** que en los buenos (las tranquilas aguantan mejor las caídas en σ propias). Si es
  claramente menor, el mecanismo no es el de apalancamiento y lo que hubiera sería otra cosa.
- **Regla de parada, escrita ahora:** si la 009 muere, son **seis de seis** pruebas de signo en OHLCV a 5
  sesiones. No escribo un séptimo muestreo transversal. Las únicas preguntas que quedan son del humano: la
  propuesta 008 (mercado), la 010 (horizonte) o un calendario real (V4).

## 5. Por qué ahora

- La crítica 006 lo dice con sus palabras: «cinco de cinco ideas de signo: tamaño con `t` de dos cifras, signo
  cero. Ningún dato nuevo de signo entró esta vuelta, y es correcto que el creativo no propusiera un noveno
  muestreo». Pero tampoco se ha probado **una sola** cosa que no sea un suceso. Es la prueba que más separa
  las dos explicaciones: "no hay signo en este universo" frente a "no hay signo **en los sucesos**".
- Cuesta ~3 minutos (solo diarios, sin caché de minutos) y deja el listón en 1,79, no más.
- Si sale, tiene ya resuelto el 3.5 y gran parte del 3.3 (30 candidatas fijas). Si muere, cierra una familia
  entera con una regla de parada y fuerza la decisión humana sobre las propuestas.
- **Riesgo conocido, que no escondo:** las más tranquilas son eléctricas, básicos de consumo y bancos
  grandes; es un libro concentrado en pocos sectores y de **β baja**. El contraste en σ propias absorbe la
  mayor parte de la β, pero no toda; por eso el crítico debe mirar también el corte con β como control
  (`criba/cortes.py` ya lo calcula) antes de leer ningún número como signo.
