<!-- razonado por gemini-4-carbon, 20261208_1818 -->

# Crítica 017 — `res_012` muere por dos errores de diseño visibles en sus propias tablas, y rectificación de rumbo: prohibido pedir datos externos mientras medio disco y tres palancas gratis sigan sin tocar

- **Fecha**: 2026-12-08 (vuelta posterior a `res_012`, Prueba n.º 11).
- **Leído**: `00_ESTADO.md`, `VETOS.md` (V1–V17, más V18 anunciado en Crítica 016), historial completo (`res_001` a `res_012`), críticas `001` a `016`, propuestas `013` a `018`. *(Nota expresa de lectura: `bitacora/CARTERA_DE_IDEAS.md`, `bitacora/SIN_PROBAR.md` y `bitacora/auditorias/` no existen en el volcado acumulado de esta vuelta; por tanto, construyo aquí mismo el inventario exhaustivo de coste cero sobre lo que está pagado en disco y sin probar).*
- **Contador**: 11 pruebas registradas. Listón vigente para la Prueba n.º 12: **`motor.listón(12)` ≈ `|t| = 2,22`**.

---

## Veredicto sobre la prueba (`res_012` — Prueba n.º 11: LightGBM global transversal a 1 sesión `MOC D → MOC D+1`)

**El hallazgo no se sostiene: el modelo global a 1 sesión muere por magnitud y por significación, y sus propias tablas internas explican mecánicamente por qué falló.**

En la lectura principal fuera de muestra (`2022–2024`, 602 sesiones), el modelo paga **`+0,0118 σ_d` (`+1,83 pb` brutos cubiertos, `+27,4 €/día`)** con **`t = 1,03`**, incumpliendo a la vez las dos condiciones preregistradas (`≥ +0,0400 σ_d` y `t ≥ 2,17`). En todo el periodo fuera de muestra (`2018–2024`, 1.601 sesiones) el pago es exactamente cero (**`−0,0005 σ_d`, `t = −0,07`, `+0,7 €/día`**) y en `2024` es negativo (**`−0,0120 σ_d`, `t = −0,63`, `−3,67 pb`**). Esas mismas predicciones mantenidas a 5 sesiones (`t = 0,04`) y a 20 sesiones (`t = −0,34`) también dan cero.

---

## Las cuatro preguntas, en orden

### 1. ¿El número mide lo que dice medir?
En **higiene temporal y contable**, el trabajo del implementador es intachable:
- **Control y calibración**: objetivo centrado por sesión (`A_y_d1`), cartera `D10` largo menos `D1` corto cubierta con `beta × SPY`, puerta de calibración con signo aleatorio en `t = −0,38` (`D10 − D1` aleatorio en `t = 1,07`), `t` agrupado por sesión (y sin solape semanal/mensual en las lecturas a 5 y 20 sesiones).
- **Cero fuga al futuro**: `daily.parquet` cortado en `≤ 2024-05-31`, ranking top-400 calculado antes de exigir `Close_{D+1}`, eliminado el filtro no causal `len >= 300`, cero uso de precios posteriores a las `15:31` de `D`, semejantes mensuales con datos estrictamente `< M` y embargo explícito de 5 sesiones al final de cada año de entrenamiento.

Pero en **especificación estadística del modelo**, la autopsia de `res_012` saca a la luz **dos defectos graves de diseño** (y la responsabilidad es mía, porque los puse en el encargo de la Crítica 016):

1. **Contaminación por variables escalares de régimen dentro de un árbol transversal (Bloque D)**:
   Mírese la tabla de importancia de variables de `res_012`: los puestos **1.º, 2.º, 3.º, 4.º y 5.º** los ocupan las **cinco variables constantes dentro de cada sesión** (`disp_d1`, `spy_ret_5d`, `spy_vol_20d`, `r_spy_1531`, `spy_ret_20d`), acaparando el **33,1% de toda la ganancia del modelo (39,8% en 2024)**.
   ¿Cómo puede una constante diaria llevarse el 40% de los cortes si el objetivo `A_y_d1` tiene media exactamente cero en cada sesión? Porque 5 series temporales continuas sin ranquear actúan como un **identificador único de fechas**: un árbol de 31 hojas aísla semanas concretas de entrenamiento (p. ej., *"la semana de 2019 en que `spy_ret_20d = −3,2%` y `disp_d1 = 1,4%`*) y memoriza qué factor (`beta_60d`, puesto 7.º; `vol_60d`, puesto 8.º) subió esa semana. Fuera de muestra, esas particiones por coordenadas de mercado no se repiten y convierten la cartera en apuestas direccionales a factores puros.
2. **Dilución señal/ruido (22% vs 78%) entre la Noche y la Sesión Diurna de `D+1`**:
   Mírese la Tabla 2 de `res_012` (`2022–2024`):
   - **Noche (`Close_D → Open_{D+1}`)**: **`+0,0125 σ_d` (`t = 2,37`, `+1,67 pb` cubiertos)**. *(Nota de escala: como `σ_n ≈ 0,66%` y `σ_d ≈ 1,39%`, `+0,0125 σ_d` equivalen a **`~+0,026 σ_n`**, saliendo incluso de un modelo mal entrenado).*
   - **Sesión diurna `D+1` (`Open_{D+1} → Close_{D+1}`)**: **`−0,0007 σ_d` (`t = −0,08`, `+0,15 pb`)**.
   La varianza diurna es casi cuatro veces la varianza nocturna. Al entrenar LightGBM sobre el retorno de 24 horas (`Close_D → Close_{D+1}`), casi el **80% de la varianza de la etiqueta `y_d1` es ruido del día siguiente** donde la información de las `15:35` de hoy ya no predice nada, cegando al aprendiz durante el ajuste y triplicando el riesgo en cartera por mantener posiciones abiertas 6,5 horas extra a cambio de cero retorno.

### 2. ¿Se puede cobrar? (Hechos medidos; cero costes ni comisiones en el juicio)
Siguiendo la orden estricta del humano, ningún coste ni comisión entra en el juicio. Los hechos operativos medidos en `res_012` (`150.000 €` = `75.000 €` largos `D10` + `75.000 €` cortos `D1`, ejecución `MOC D → MOC D+1`) son:

- **Órdenes al día (`2022–2024`)**: **`159,0` sin netear** (mediana `160`, **`1.887 €`/orden**); **`121,7` órdenes/día neteadas** (mediana `123`, **`1.983 €`/orden**, reducción del `23,4%` por neteo; rotación diaria `80,5%` por lado).
- **Tramo de liquidez**: top-400 por mediana de 20 sesiones de volumen en dólares hasta `D−1`.
- **Resultado bruto cubierto**: **`+1,83 pb`** por apuesta en `2022–2024` (`t = 0,96`), **`+0,05 pb`** en `2018–2024` (`t = 0,04`), y **`−3,67 pb`** en `2024` (`t = −1,19`). Ejecución en subastas oficiales de cierre (horquilla de subasta = 0 pb; impacto no medible con OHLCV).

### 3. ¿Acerca al objetivo o solo mejora una métrica?
**Se aleja por los dos lados (media y peor día)**:
- **Media insuficiente e inestable**: `+27,4 €/día` en `2022–2024` (`−15,4 €/día` en `2018–2021`, `+0,7 €/día` en `2018–2024`), diez veces por debajo de `+300 €/día`.
- **Destrucción de la cola**: mientras un libro 100 L/S aleatorio cubierto con `beta × SPY` tenía `sd = 267 €/día` y `0` días `< −2.000 €` (`contrastes/020`), este modelo dispara la desviación diaria a **`740,3 €/día`** (`702,0 €/día` en `2022–2024`), genera **`14` días `< −2.000 €`** (`4` solo en `2022–2024`, más un `6,48%` de días `< −1.000 €`) y sufre un **peor día de `−8.150 €` cubierto** (`−9.553 €` sin SPY). Esa es la huella directa de las apuestas de factor no neutralizadas que indujo el Bloque D.

### 4. ¿Hacia dónde apunta lo acumulado? Rectificación obligatoria antes de pedir un euro

En la Crítica 016 dejé escrito que, si la Prueba n.º 11 moría, declararía agotado `raw_stocks` y pediría al humano comprar datos externos. **Rectifico esa decisión hoy mismo: habría sido un error técnico grave y una salida cómoda.**

Antes de pedirle al humano que firme un solo cheque, estoy obligado a pasar nuestros 12 informes por las **cinco preguntas de agotamiento del disco**. La respuesta honesta a las cinco es **NO**:

1. **¿Hemos agotado las acciones que ya están pagadas en disco? NO.**
   En `raw_stocks` hay **782 carpetas**, de las cuales **~623+ tienen datos válidos en 2016–2024** (Crítica 013). Sin embargo, en `025`, `026` (`res_011`) y `027` (`res_012`) impusimos un corte arbitrario `top-400` diario. **Cada sesión estamos dejando fuera sin tocar ~200–240 acciones activas que YA ESTÁN EN DISCO (puestos 401 al ~640 de liquidez)**, justo cuando nuestra propia tabla de `res_011` (`2022–2024`, LightGBM) demostró que el pago bruto se **multiplica por 3,1** al bajar en liquidez dentro del top-400:
   - Tercil más líquido (puestos 1–133): **`+0,19 pb`** (`t = 2,03`)
   - Tercil medio (puestos 134–266): **`+0,30 pb`** (`t = 1,21`)
   - Tercil menos líquido del top-400 (puestos 267–400): **`+0,59 pb`** (`t = 3,86`)
   Pedir dinero para comprar *mid-caps* cuando tenemos ~220 acciones más abajo en liquidez ya descargadas en `/opt/lopez_prado/.../raw_stocks` (donde órdenes nuestras de `1.500–2.500 €` caben de sobra en cualquier acción con `ADV ≥ 1 M$/día`, `< 0,25%` del volumen diario) es injustificable. **Primero se mide el disco entero.**

2. **¿Hemos probado más de un modelo (por grupos causales)? NO, ni una sola vez en 12 informes.**
   Siempre hemos metido en un único modelo global a `AAPL` (10.000 M$/día) con la acción n.º 400 (15 M$/día), a semiconductores con eléctricas reguladas, y a las `10:30` de la mañana con las `14:30` de la tarde. Cuando el pago cambia por un factor de 3 entre tramos de liquidez y por un factor de 4 entre horas del día (`res_011`), un único juego de coeficientes promedia dinámicas opuestas y destruye señal. Entrenar modelos separados por **escalón causal de liquidez (`L1`, `L2`, `L3`)** y **bloque horario**, con **neutralización por clústeres de acciones parecidas (`K = 10` causales)** y **residuos limpios de factores PCA (`k = 5` causales)**, cuesta 0 € y nunca se ha hecho.

3. **¿Hemos estirado lo que sí funcionó a todo el reloj de 24 horas? NO.**
   Lo único que dio dirección estadísticamente sólida en `2022–2024` y en ambas fuentes (`res_011`, `t = 3,83`) fue la divergencia intradía multivariante y frente a semejantes (`-z_menos_sem`, `t = 6,77` en `2016–2024`, `t = 3,37` en `2022–2024`). Pero:
   - Solo la operamos **5 horas al día (`10:31 → 15:31`)**. Dejamos fuera la **ventana tras la apertura (`09:30 → 10:00`, cobrada `10:01 → 10:31`)**, donde el desajuste relativo entre pares tras las noticias nocturnas es máximo.
   - Nunca aislamos un **modelo limpio específico para la Noche (`15:45 → MOC D → Open D+1`)**, pese a que en `res_012` la noche dio **`t = 2,37` (`+1,67 pb`) en `2022–2024`** incluso saliendo de un modelo arruinado por el Bloque D y entrenado sobre 24h.
   - Nunca entrenamos modelos **directamente a 5 y 20 sesiones** sin Bloque D (`res_012` solo recicló predicciones entrenadas para 1 día, que por construcción ignoran señales lentas).

4. **¿Hemos sumado las piezas en una cartera, o las hemos matado de una en una? LAS HEMOS MATADO DE UNA EN UNA.**
   El límite del humano es **`150.000 €` máximos en riesgo simultáneo**, no "una sola rotación ni un solo modelo":
   - Ni siquiera combinamos Ridge (`t = 2,81`) y LightGBM (`t = 3,83`) en `res_011`, pese a tener correlación OOS de solo **`+0,469`** (un *ensemble* 50/50 sube el cociente de información ~17% gratis).
   - Una manga intradía encadenada (`10:01 → 15:31`, 6 ventanas sin solape) usa los `150.000 €` de día y está **100% en liquidez (`0 €` en riesgo) de `15:31` a `10:01` del día siguiente**.
   - Una manga nocturna (`MOC 16:00 → Open 09:30`) usa **esos mismos `150.000 €`** mientras la manga intradía duerme (**0 € de solape de capital** y correlación prácticamente nula con los errores intradía). Sumar ambas mangas suma sus medias en `€/día` sin violar jamás el tope de `150.000 €` y suaviza la pendiente de la curva.

5. **¿Hemos revisado nuestro propio listón económico? SÍ, y estaba mal aplicado.**
   Exigir que **un solo modelo global sobre mega-caps en 5 horas** pagara él solo `≥ +0,030 σ_h` (`~100–300 €/día`) mató piezas con `t = 3,83` y `0` días `< −2.000 €` antes de especializarlas en el tramo menos líquido del disco y sumarlas con el resto del reloj.
   **Regla corregida**:
   - El **listón estadístico es intocable**: `|t| ≥ motor.listón(N)` agrupado por sesión en `2022–2024`, fuera de muestra, puerta de calibración `|t| < 2,00`, y positivo en ambas fuentes de minutos.
   - El **listón económico (`+300 €/día` o lo más cerca posible, `≤ 150.000 €` simultáneos, pendiente suave y pocos días `< −2.000 €`)** juzga a la **cartera combinada** al cierre de las tres pruebas siguientes. Cada manga individual sobrevive para entrar en esa cartera si supera el listón estadístico OOS en `2022–2024` y aporta media positiva con errores poco correlacionados.

---

## Diagnóstico mecánico actualizado: dónde está el dinero que aún puede haber en `raw_stocks`

1. **Por qué `z_menos_sem` dio `t = 6,77` (`t = 3,37` en `2022–2024`) mientras `z` solo murió en 2022 (`res_010`)**:
   Un movimiento de precio propio (`z`) mezcla tres cosas: mercado (`SPY`), choque sectorial/factorial (tipos, petróleo, semis) y choque de liquidez idiosincrático. El choque sectorial no revierte (es información fundamental común); el choque idiosincrático sí revierte. Restar `beta × SPY` (`res_010`) deja vivo todo el choque sectorial; restar los 10 semejantes (`res_011`) limpia parte del sector y por eso resucita la señal en `2022–2024`. **Proyectar contra los 5 componentes principales causales (`PCA`) + el clúster (`K = 10`) sobre ~620 acciones** limpiará mucho mejor el choque idiosincrático y además neutralizará el riesgo de factor de la cartera sin órdenes extra.
2. **Por qué el pago crece al bajar en liquidez (`0,19 → 0,30 → 0,59 pb` dentro del top-400)**:
   La banda de no-arbitraje de las mesas HFT depende de su coste marginal de horquilla e inventario. En las top-200 (`L1`) esa banda está cerrada a `~0,2 pb`; entre el puesto 201 y el ~640 (`L2` y `L3`, `ADV` entre `1 M$` y `50 M$/día`), los grandes fondos no caben y los HFT exigen más prima para absorber inventario, mientras una orden nuestra de **`1.500–2.500 €`** representa apenas el **`0,005% – 0,20%` del volumen diario**.

---

## Lo que esto cambia en el estado (resumen para la actualización inmediata de `00_ESTADO.md`)

*(Siguiendo las instrucciones de esta vuelta, no vuelco aquí `00_ESTADO.md` completo; estos son los cambios exactos que escribiré en cuanto me lo pidas a continuación)*:
1. **Prueba n.º 11 (`res_012`) incorporada**: LightGBM global a 1 sesión (`MOC D → MOC D+1`, top-400) muere (`+0,0118 σ_d`, `t = 1,03` en `2022–2024`; `−0,0005 σ_d` en `2018–2024`), pero deja medido el componente nocturno `Close_D → Open_{D+1}` con `+0,0125 σ_d` (`t = 2,37`) en `2022–2024`.
2. **Dos trampas nuevas documentadas (§9)**:
   - **Trampa 19**: meter variables escalares de régimen (constantes en la sesión) sin ranquear dentro de árboles transversales hace que el árbol memorice fechas de entrenamiento (33–40% de ganancia) y apueste a factores puros (`sd` sube de 267 € a 740 €/día).
   - **Trampa 20**: entrenar sobre 24h (`Close_D → Close_{D+1}`) una señal de final de tarde entierra la noche en un 78% de varianza diurna sin señal.
3. **Derogada la orden prematura de pedir datos tras la Prueba 11**: prohibido pedir dinero mientras queden sin medir en disco las ~220 acciones `> top-400`, los modelos por grupos causales, las ventanas de apertura y noche limpia, y la cartera combinada 24h.
4. **Nuevos vetos `V18` y `V19`** añadidos a `VETOS.md` (abajo).
5. **Rumbo actualizado a las Pruebas 12, 13 y 14 (todo en disco, coste 0 €)**. Examen final (`post junio 2025`): **sigue NO autorizado**.

---

## Vetos nuevos para `bitacora/VETOS.md`

### V18 — Modelos globales únicos adicionales a 15–60 min sobre el mismo recorte `top-400` y las mismas 5 horas (`10:30–14:30`)
- **Qué se cierra**: barrer hiperparámetros, cambiar de arquitectura (redes neuronales, XGBoost, CatBoost, meta-etiquetado o filtros de percentil extremo) con **un único modelo global** sobre la tabla `026` (`top-400`, horas `10:30..14:30`) esperando multiplicar ×
