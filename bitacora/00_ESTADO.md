# Estado del laboratorio

Lo leen **todos los agentes antes de cada vuelta**. Lo mantiene el crítico: lo reescribe cada vuelta y borra lo obsoleto.

Puesto al día el **2026-12-08** (crítica 017): **12 informes** (`res_001`–`res_012`), **11 pruebas** en `registro_pruebas.csv`, **27 contrastes**, **17 críticas**. Listón vigente para la Prueba n.º 12: **`|t| = 2,22`** (`motor.listón(12)`). Líneas cerradas: `VETOS.md` (`V1–V19`).

> **RECTIFICACIÓN DE RUMBO (lo primero que se lee).** Prohibido pedir datos externos mientras medio disco y tres palancas gratis sigan sin tocar. En `raw_stocks` hay **~623 acciones válidas** y solo hemos medido `top-400`, justo cuando el pago se triplica al bajar en liquidez (`0,19 → 0,59 pb`). Además, matamos piezas con `t = 3,83` exigiéndoles que pagaran solas `+300 €/día` en 5 horas. **Regla vigente**: cada manga debe superar el listón estadístico (`|t| ≥ motor.listón(N)` en `2022–2024`, fuera de muestra y en ambas fuentes); el objetivo económico (`+300 €/día`, `≤ 150.000 €` simultáneos y cola controlada) juzga a la **cartera combinada de 24 horas** tras las Pruebas 12, 13 y 14.

---

## 0. Mandato del humano y aritmética

1. **Objetivo**: **+300 €/día** (o lo más cerca posible) con **≤ 150.000 € en riesgo simultáneo**, pendiente suave, muchas apuestas que se contrarresten y pocos días `< −2.000 €` (*«algunos, vale; muchos, no»*; pendiente confirmar si sigue aplicando `≤ 1%` de días `< −1.000 €`).
2. **Plazo y variables libres**. **Cero costes ni comisiones en la decisión**: se reportan solo hechos operativos (órdenes/día, euros/orden, tramo de liquidez, bruto en pb y sensibilidad a 1 minuto de margen).
3. **Honestidad de cierre**: solo se pide comprar dato externo cuando podamos afirmar con rigor qué hay y qué no hay en lo que ya está pagado en disco.
4. **Aritmética**: `+300 €/día` sobre `150.000 €` exige **+20 pb/día sobre el capital**. Un solo giro diario requiere `~20 pb`/apuesta; 6 giros intradía (`10:01→15:31`) + 1 giro nocturno (`16:00→09:30`) reciclan los mismos `150.000 €` sin solape y requieren **~2,8 pb brutos de media por giro**.

---

## 1. Qué está medido y con qué número

Periodo `2016-06` a `2024-05`, evento menos control de la misma sesión (y hora), `t` agrupado por sesión.

**A. Signo a 5 sesiones con precio y volumen propios (`top ~320 A–K`, Pruebas 1–5)**

| prueba | tamaño (recorrido extra) | signo (`ret` a 5 sesiones) | fuente |
|---|---|---|---|
| 1. CUSUM 1,5σ | `+9,1%` (`t = 9,6`) | `+0,001σ` (`t = 0,10`) | `res_001` |
| 2. Víspera de resultados (huecos) | `+20,7%` (`t = 21,4`) | `−0,008σ` (`t = −0,53`) | `res_002` |
| 3. Caída residual | `+5,8%` (`t = 12,0`) | `+0,003σ` (`t = 0,26`) | `res_003` |
| 4. Volumen anómalo, precio quieto | `+6,2%` (`t = 11,6`) | `+0,010σ` (log `+0,002`) | `res_004` |
| 5. Calma residual semanal | `+12,8%` (`t = 13,6`) | `+0,007σ` (`t = 0,35`) | `res_005` |

**B. Reloj intradía de un solo cauce (`top-400`, Pruebas 6–8)**

| prueba | 2016–2021 | 2022–2024 | bruto / hecho operativo | fuente |
|---|---|---|---|---|
| 6. SPY 15:30 → cierre | vive en 2020 (`+0,045σ` total, `t = 1,61`) | `−0,24σ` en 2024 | — | `res_006` |
| 7. Subasta → noche | `+0,054σ_n` (`t = 4,93`) | `−0,002σ_n` (`t = −0,11`, 2 fuentes) | `~1–2 pb` antes de 2022; `0` hoy | `res_008`, `022` |
| 8. Hora → hora siguiente | `+0,026σ` (`t = 3,50`) | `−0,003σ` (`t = −0,20`) | `0,8 pb`; `~84` órd./día de `~19.000 €` | `res_010`, `025` |

**C. Modelos multivariantes y semejantes (`top-400`, fuera de muestra, Pruebas 9–11)**

- **Descriptivo base (`026`)**: la divergencia intradía frente a 10 semejantes (`-z_menos_sem`) da **`t = 6,77`** (`2016–2024`) y sobrevive en **`2022–2024` con `t = 3,37`**.

| prueba | OOS 2022–2024 | anatomía interna y hechos operativos | fuente |
|---|---|---|---|
| 9. Ridge global 60m (`10:31→15:31`) | **`t = 2,81`** | Correlación OOS con LightGBM de solo `+0,469` (*ensemble* sin explotar). | `res_011` |
| 10. LightGBM global 60m (`10:31→15:31`) | **`t = 3,83`** (ambas fuentes) | `0` días `< −2.000 €`. Pago ×3,1 al bajar en liquidez en `top-400`: puestos 1–133 **`+0,19 pb`** (`t = 2,03`), 134–266 **`+0,30 pb`** (`t = 1,21`), 267–400 **`+0,59 pb`** (`t = 3,86`). Cambia ×4 por hora. | `res_011` |
| 11. LightGBM global 1d (`MOC D → MOC D+1`) | `+0,0118σ_d`, **`+1,83 pb`**, `+27,4 €/día` (**`t = 1,03`**, muere) | `2018–2024`: `−0,0005σ_d` (`t = −0,07`); `2024`: `−3,67 pb` (`t = −0,63`). `121,7` órd./día neteadas (`1.983 €`). Cola rota: `sd = 740 €/día`, `14` días `< −2.000 €`, peor `−8.150 €`. **Noche (`Close→Open`)**: **`+0,0125σ_d` (`~+0,026σ_n`, `+1,67 pb`, `t = 2,37`)** vs **Día `D+1`**: `−0,0007σ_d` (`t = −0,08`). Reciclado a 5d (`t = 0,04`) y 20d (`t = −0,34`): cero. | `res_012` |

**D. Control de cola (Libro de referencia = «libro (b)»)**: 100 plazas (50 L / 50 S) cubiertas con `β × SPY` (`sd` base `267 €/día`) y escaladas por dispersión residual retardada: **`0/40` sorteos** con día `< −2.000 €`, peor día **`−1.628 €`**, capital medio **`127.700 €`** y **`39` órdenes/día** (`res_009`, `023b–024b`).

---

## 2. Qué está muerto y por qué (por familias enteras)

1. **Signo a 5 sesiones con precio y volumen del activo aislado (`V1–V9`)**: cinco disparadores ortogonales predicen volatilidad futura (`t` de 9,6 a 21,4) y dan cero en dirección. A una semana, el movimiento propio aislado ya está descontado.
2. **Reversión o continuación intradía de un solo cauce sobre el activo aislado (`V10, V12, V17`)**: restar solo `β × SPY` deja vivo el choque sectorial (que no revierte), y la provisión bruta de liquidez sobre velas de 1 minuto la arbitra desde 2022 quien ve el libro de órdenes.
3. **Modelos globales únicos sobre `top-400` que mezclan escalones de liquidez y horas (`V18`)**: meter en el mismo árbol o regresión a `AAPL` (`10.000 M$/día`) con el puesto 400 (`15 M$/día`) y las `10:30` con las `14:30` promedia regímenes cuyo pago difiere por factores de 3 y de 4.
4. **Etiquetas de 24h (`Close_D → Close_{D+1}`) para señales de tarde y variables escalares de régimen en árboles transversales (`V19`)**: comprobado en la autopsia de `res_012`. Las 5 variables constantes por sesión (Bloque D) acapararon el `33–40%` de la ganancia actuando como identificador de fechas y lanzando apuestas a factores puros (`sd` saltó de `267 €` a `740 €/día`); y el `78%` de varianza diurna de `D+1` enterró la señal nocturna (`t = 2,37`).
5. **Parches al sistema viejo solo-largo, sobrediseño de cola al azar y re-muestreos estériles (`V11, V13–V16`)**: el sistema viejo perdía por beta mal estimada y la arquitectura de cola ya quedó resuelta con el libro (b).

---

## 3. El recorrido: qué sabemos hoy que no sabíamos hace diez pruebas

Hace diez pruebas buscábamos una regla mágica a 5 días sobre el precio aislado de 320 grandes acciones (`A–K`). Hoy sabemos cuatro cosas que cambian toda la ingeniería:

1. **El precio propio aislado predice tamaño; la divergencia frente a pares predice dirección.** Restar `β × SPY` murió en 2022 (`res_010`) porque los choques sectoriales son fundamentales y continúan. Restar los semejantes (`z_menos_sem`, `res_011`) aísla el choque idiosincrático de inventario y vive en `2022–2024` (`t = 3,37` solo; `t = 3,83` en modelo).
2. **El borde crece donde los grandes no caben y los HFT cobran más prima.** Dentro de `top-400`, el bruto salta de `+0,19 pb` (puestos 1–133) a `+0,59 pb` (puestos 267–400). Nuestras órdenes (`1.500–2.500 €`) son `< 0,25%` del volumen diario en cualquier acción con `ADV ≥ 1 M$/día`, y teníamos **~220 acciones medianas (`puestos 401 a ~623`) dormidas en disco** por un recorte arbitrario.
3. **Dónde se gana y dónde se arruina la relación señal/ruido.** Una señal medida a última hora de la tarde cobra en la **Noche (`Close → Open`, `t = 2,37`)** y entrega **cero en la sesión diurna siguiente (`t = −0,08`)** a cambio de multiplicar casi por cuatro la varianza. Y un árbol transversal jamás debe ver constantes diarias sin ranquear.
4. **El tope de `150.000 €` es simultáneo, no diario.** Matar mangas individuales contra `+300 €/día` fue un error: el capital que opera de día (`10:01→15:31`) está 100% líquido de noche (`16:00→09:30`), permitiendo sumar medias independientes sin violar el límite de riesgo.

---

## 4. Mapa de ejes (y el eje que nadie había nombrado)

| eje | tocado y resultado | sin tocar en disco (coste 0 €) |
|---|---|---|
| **Universo y liquidez** | `A–K` (~320) y `top-400`: el pago sube ×3,1 hacia el puesto 400 (`res_011`). | **Puestos 401 a ~623 (`ADV ≥ 1 M$`)** ya descargados en `raw_stocks`. |
| **Semejantes y factores** | Media de 10 pares (`t = 3,37` en 22–24); cobertura simple `β × SPY`. | **Residuos limpios con `PCA (k = 5)` + clústeres causales (`K = 10`)** sobre ~623 acciones. |
| **Reloj (24 horas)** | 5h intradía (`10:31→15:31`, `t = 3,83`); 24h mezcladas (`t = 1,03`). | **Ventana tras apertura (`09:30–10:00` → cobro `10:01–10:31`)**, **Noche limpia (`MOC→Open`)** y **5d/20d entrenados directo**. |
| **Dinero y acumulación** | Volumen anómalo, BVC y periodicidad de 20 días integrados en tabla `026`. | Interacción de presión de volumen por escalón de liquidez (`L2`/`L3`). |
| **Arquitectura de modelos** | Un único modelo global para todo el universo y todas las horas. | **Modelos separados por escalón de liquidez (`L1, L2, L3`) y bloque horario**, más *ensemble* Ridge + LGBM. |
| **Combinación de cartera** | Cero: cada pieza se juzgó y mató aislada. | **Reciclaje 24h del mismo capital (`150.000 €`)** entre manga diurna, nocturna y lenta sobre el libro (b). |
| **Dato externo** | Ninguno. | **Bloqueado** hasta cerrar las Pruebas 12–14 sobre el disco entero. |
| **Propagación líder → rezagado** *(el eje que falta y nadie ha nombrado)* | **Nunca.** Tratamos a los 10 semejantes como un promedio plano y simétrico, como si el puesto 30 y el 520 movieran el precio a la vez. | **Jerarquía direccional entre escalones**: los choques fundamentales reprician primero en los líderes líquidos (`L1`) y se transmiten con retraso a sus pares medianos (`L2/L3`, continuación), mientras un salto en `L3` con su líder `L1` quieto es puro inventario y revierte. |

---

## 5. La única pregunta abierta

**¿Cuánto paga en `2022–2024` fuera de muestra (en `€/día`, pendiente y días `< −2.000 €`), con un máximo de `150.000 €` simultáneos y `0 €` en datos nuevos, una cartera de 24 horas que recicle el capital entre mangas intradía (incluida la apertura), nocturna limpia (`MOC → Open`) y lenta, entrenadas por escalón de liquidez sobre las ~623 acciones del disco con neutralización causal `PCA (k = 5)` + clústeres (`K = 10`) y señales líder → rezagado?**

---

## 6. Reglas vivas, trampas que no se repiten y rumbo (Pruebas 12–14)

**Higiene innegociable y trampas aprendidas**:
- **Primera lectura siempre en `2022–2024`** fuera de muestra, `t` agrupado por sesión, puerta de calibración con signo aleatorio (`|t| < 2,00`), partido por fuente de minutos (`AV` vs `Polygon`), sin usar la vela de las `16:00` de Polygon como cierre causal y con `β` diaria sacada de `SPY/daily.parquet`.
- **Prohibidas las constantes de sesión sin ranquear en árboles transversales** (memorizan fechas y apuestan a factores, `res_012`) y **prohibido mezclar noche y día siguiente en una misma etiqueta** cuando la señal es de tarde (`res_012`).
- Toda normalización, ranking de liquidez (`ADV ≥ 1 M$`), `PCA (k = 5)` y clúster (`K = 10`) se calcula **estrictamente hasta `D−1` (o mes `< M`)**, con embargo al final de cada ventana anual *walk-forward*.

**Secuencia cerrada en disco (coste 0 €; examen post-junio 2025 NO autorizado)**:
1. **Prueba n.º 12 (listón `|t| ≥ 2,22`) — Manga intradía completa (`10:01 → 15:31`, 6 ventanas sin solape incluyendo post-apertura `09:30–10:00`) sobre las ~623 acciones (`ADV ≥ 1 M$`)**: residuos limpios `PCA (k = 5)` + clúster `K = 10`, variables de propagación líder `L1` → rezagado `L2/L3`, modelos separados por escalón de liquidez (`L1`, `L2`, `L3`) y bloque horario, *ensemble* 50/50 Ridge + LightGBM, cero variables escalares constantes.
2. **Prueba n.º 13 (listón `|t| ≥ 2,26`) — Manga nocturna limpia (`15:45 → MOC D → Open D+1`) sobre las ~623 acciones**: etiqueta exclusivamente nocturna, sin Bloque D escalar, modelos por escalón `L1/L2/L3`, neutralizada por `PCA (k = 5)` + clúster `K = 10` y divergencia de cierre frente a líderes `L1`.
3. **Prueba n.º 14 (listón `|t| ≥ 2,30`) — Manga lenta entrenada directamente a 5/20 sesiones (sin Bloque D) y Cartera combinada 24h**: integración sobre el libro (b) de todas las mangas que hayan superado su listón estadístico en `2022–2024`, reciclando los `150.000 €` entre día y noche. Solo al leer esa cartera combinada se juzga el objetivo de `+300 €/día` y se decide si el disco da para operar o si se firma el cierre y se pide dato externo.
