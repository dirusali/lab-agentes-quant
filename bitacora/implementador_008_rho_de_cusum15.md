# Implementador — idea 008 (las apuestas del día son una sola): medida sobre `cusum_15`

Fecha: 2026-12-05, 23:07–23:32. Idea: `bitacora/ideas/008_las_apuestas_del_dia_son_una_sola.md`.
Ficheros de esta vuelta: `contrastes/012_tabla_de_cusum15_para_el_010.py` y su `.salida.md`.
Tabla intermedia: `/tmp/cortes_cusum15.parquet` (no está versionada).

## Por qué no hay `res_NNN` ni fila nueva en el registro

El encargo era pasar la idea por la criba a 400 acciones. **No lo he hecho, a propósito.**

- La idea no trae muestreo nuevo (§6) y dice qué hay que medir: el contraste 010 sobre la
  tabla de `criba/muestreos/cusum_15.py`.
- `cusum_15` a 400 acciones y 2016-06 a 2024-05 **ya es la fila 1** de `registro_pruebas.csv`
  (`res_001`). Si lo paso otra vez por `correr.py`, sale el mismo informe con otro nombre, y además
  cuenta como prueba nueva y sube el listón de las demás. La regla es «si ya está medido, no gastes
  el servidor».
- Lo que sí corre es lo que pide la §3: reconstruyo las mismas filas que ve el motor (misma función
  `filas_de_ticker`, mismas 400 acciones, mismo periodo y mismas barreras) y les paso el contraste
  010 sin cambiarlo. Lo dejo como contraste 012, no como prueba. Coincide con lo que la idea propone
  («informativo»).

Comprobación de que la tabla es la misma que vio el motor: 564.231 parejas acción-sesión, 9.056
eventos y 1.663 sesiones con evento. Son los mismos tres números de `res_001`. La última sesión es
2024-05-31, así que no entra nada del tramo reservado.

## Comprobaciones previas

**Mirar al futuro.** Lo he revisado en `cusum_15.instantes()` y en lo que añado:
- La mediana del volumen en dólares (20 días) lleva `.shift(1)` y es causal.
- La σ del CUSUM sale solo de los cierres de barra anteriores a la barra actual, y dispara en
  cuanto cruza. Cualquier disparo ocurre antes del cierre de D, y la entrada es al cierre de D.
  Bien.
- En `y` / `y_res`, el denominador (σ de 20 sesiones) lleva `.shift(1)`, y `beta_60d` sale de
  `variables_baratas`, que desplaza todo un día. El retorno del SPY a 5 días hacia delante solo
  entra en la **etiqueta** (quitar el mercado del resultado), no en la decisión. Es el mismo
  criterio que los contrastes 007/009.
- No he encontrado nada que mire al futuro. Queda una duda que no he podido comprobar: si las
  velas de minuto incluyen operaciones después del cierre, un disparo podría producirse «después»
  del cierre de D. Afecta igual a la fila 1 y no lo he medido.

**Que no esté ya medido.** Como prueba de criba, sí lo está (fila 1, ver arriba). Como medida de ρ
sobre `cusum_15`, no: el 010 solo se había corrido sobre la 004 y la 007.

## Resultado (copiado de `012_….salida.md`, sin tocar)

| medida | quién | ρ entre apuestas del día | e.e. (20 bloques) | sesiones con k≥3 | k medio | amplitud efectiva |
|---|---|---|---|---|---|---|
| y_res | **evento** | **+0,044** | ±0,015 | 920 | 8,7 | **6,5** |
| y_res | control | −0,005 | ±0,010 | 920 | 8,7 | 9,0 |
| y | evento | +0,065 | ±0,016 | 920 | 8,7 | 5,8 |
| y | control | −0,000 | ±0,009 | 920 | 8,7 | 8,7 |

Hay 920 sesiones con 3 eventos o más, de las 1.663 con algún evento. Juntan 7.964 de los 9.056
eventos.

## Contra la predicción escrita en la §4 de la idea

| predicción | medido | ¿se cumple? |
|---|---|---|
| ρ (y_res) entre +0,04 y +0,12 | +0,044 ± 0,015 | **sí, por 0,004 del borde inferior** |
| control dentro de ±0,01 | −0,005 ± 0,010 | sí |
| amplitud efectiva ≤ 60% de la nominal (k≥3) | 6,5 de 8,7 = **75%** | **no** |
| «la mata»: ρ < +0,02 con el e.e. incluido | ρ − 1 e.e. = +0,029 | no la mata |
| «la confirma»: ρ ≥ +0,04 | punto +0,044; ρ − 1 e.e. = +0,029 | **solo el punto. Con el e.e., no se puede asegurar** |

## Lectura del implementador

**Qué ha pasado, en una frase.** Las apuestas que `cusum_15` marca el mismo día sí se mueven algo
juntas después de quitar el mercado: ρ = +0,044, unas 2,9 veces su error, cuando en el control es
cero. Pero es la mitad que en la 004 (+0,090). Por eso 8,7 apuestas valen 6,5 (75%) y no las
≤ 5,2 (60%) que predecía la idea. De las dos predicciones, una se cumple justo en el borde y la
otra falla.

**Lo que he tenido que decidir yo.**
- No he pasado `cusum_15` por la criba: sería repetir la fila 1. He hecho solo la medida que pide
  la §3, como contraste 012.
- He tomado `y_res` como medida principal porque la idea dice «contraste 010 con `y_res`». `y` sale
  más alta (+0,065), pero no es la que se predijo.
- Para calcular `y_res` he usado la misma β que los contrastes 007/009: `beta_60d` del motor,
  recortada a [0, 3], y 1 si falta.
- `cusum_15` no tiene «elegibles» (`ok`). Por eso el control son k filas al azar de la misma sesión,
  entre todas las que no tienen evento. Es lo que hace el 010 por defecto.
- «Amplitud efectiva ≤ 60% en las sesiones con k ≥ 3» lo he leído como lo que imprime el 010:
  k medio / (1 + (k medio − 1)·ρ), con sesiones de k ≥ 3, que es como el 010 filtra siempre.
- La idea no dice cómo tratar el «≥ 0,04» con el error. Lo he puesto con el error al lado, sin
  redondear hacia arriba: el punto pasa y el intervalo no.

**Lo que no se puede concluir de esto.**
- **Si hay que poner un tope por grupo, no queda decidido.** La regla de la idea (ρ ≥ 0,04 → tope)
  solo se cumple con el valor central. Con un error de ±0,015, ρ podría estar en +0,03 tanto como
  en +0,06. La propuesta 009 marca el tope del libro en ρ ≤ 0,05, y este ρ cae **dentro** de ese
  margen por el punto central, aunque sin seguridad.
- **El agrupamiento se concentra en pocos días.** El 5% de las sesiones con k ≥ 3 (46 sesiones)
  aporta el **63%** de la suma de cuadrados de la media diaria. Así que ρ es sobre todo un efecto
  de unos pocos días de sector, no algo de cada día. Esta cifra **no es comparable** con el «39%»
  de la 004 en la idea: no sé exactamente cómo lo calculó el creativo, y yo solo cuento sesiones
  con k ≥ 3.
- **El salto de `y` a `y_res`** (+0,065 → +0,044) indica que parte del agrupamiento era la β mal
  quitada. Con una β mejor estimada, o quitando sectores, ρ podría bajar más. No lo he probado.
- **Esto no dice nada sobre el signo.** No es una prueba de ventaja y no sube ni baja el listón.
- **No es el libro viejo.** Es el disparador del sistema viejo sobre 400 acciones, sin su
  selección ni sus tamaños. La cuenta de 360 → 680 €/día de la §A.6, rehecha con ρ = 0,044 y
  30 posiciones, da × √(1 + 29·0,044) ≈ × 1,5, unos **540 €/día**: justo en el borde de los 560 €.
  Es una cuenta con los supuestos de la idea, no una medida.

**Para el crítico.** El tiempo de construir la tabla fue **25 minutos, no los ~7 que estimaba la
idea**. Lo caro es leer las velas de minuto para el CUSUM.

**Coste**: 25 minutos de servidor (7 procesos).
