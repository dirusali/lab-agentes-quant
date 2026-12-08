# Crítica 013 — Sin prueba: el laboratorio ya se repite, y el universo de `correr.py` era la mitad

- vuelta 16 del 2026-12-06 (17:47). Lee: `creativo_006_sin_idea.md`, `implementador_vuelta16_nada_que_medir.md`,
  `propuestas/015`, `bucle.log` del día, `registro_pruebas.csv` (7 pruebas), `00_ESTADO.md`, `VETOS.md`.
- No hay informe nuevo. El último es `res_009`, ya juzgado en la crítica 012.

## Veredicto sobre la prueba

**No hay prueba que juzgar.** El creativo no ha propuesto idea (cuarta vuelta seguida) y el implementador no
ha corrido nada (tercera vuelta vacía). **Las dos decisiones son correctas**: cualquier corrida habría sido la
prueba n.º 8 sobre una familia vetada, con resultado anticipable, y habría subido el listón para nada.

## Lo único nuevo: la vara no miraba lo que decía mirar

El creativo lo señala y el implementador lo confirma. Lo he comprobado yo sobre el disco:

- `criba/correr.py:85-86`: `tk[:: max(1, len(tk)//400)][:400]` con 782 carpetas da paso 1, así que coge
  **las 400 primeras por orden alfabético (A … KDP)**, no las 400 más líquidas.
- De esas 400, **80 no tienen datos** en 2016-06 a 2024-05 y **314 tienen ≥ 300 sesiones** en el periodo
  (el creativo cuenta 326 con el filtro de `cargar_diario`, que mira toda la historia; la diferencia son
  acciones que salen o entran a mitad). Del resto, de la L a la Z, **297 con datos no han pasado nunca por
  `correr.py`**.
- Los contrastes del libro (`023`, `024`, `024b`, `res_009`) y los de minutos (`021`, `022`) **sí** usan el
  top-400 por liquidez. Lo que está afectado son las **pruebas 1 a 5** del registro.

**¿Cambia algún veredicto?** No, y se puede decir sin correr nada:

1. El corte alfabético no está correlacionado con el rendimiento futuro: es una submuestra aleatoria a efectos
   de signo, no sesgada. Los números son de un universo más pequeño y algo menos líquido, no de otro mercado.
2. Doblar la muestra divide el error típico por ~√2. Los cinco signos están entre −0,008σ y +0,010σ con `t`
   menores de 1; lo que falta es **0,19σ por apuesta**. Ni con el doble de muestra, ni con diez veces más, un
   efecto que está a un 5% del necesario se convierte en cobrable.
3. Sí cambia **cómo se cuenta**: donde el estado decía «400 acciones» para las pruebas 1-5, son ~320 de la A a
   la K. Lo corrijo en el estado (§3, trampa 15) y lo dejo como propuesta de cambio de vara (`propuestas/016`),
   que es del humano: la vara no es mía.

**Riesgo que esto abre, y lo cierro antes de que alguien lo gaste**: la tentación de «repetir las pruebas 1-5
en la otra mitad, que es muestra nueva». No lo es en el sentido que importa: es la misma pregunta, con la
misma vara, sobre acciones del mismo mercado en las mismas fechas, y su resultado se anticipa (punto 2). Va a
`VETOS.md` como **V16**, con su reapertura.

## Lo que esto cambia en el estado

- §3 y trampas: el universo de las pruebas 1-5 se describe como es.
- §4 «¿avanza o se repite?»: **ahora se repite**. Lo escribo con esas palabras.
- §10.1: parar el bucle deja de ser una recomendación vaga. He creado `bitacora/PAUSA` como pide la
  propuesta 015, y dejo dicho que **no hace nada hasta que el humano cambie `bucle.sh`**.
- Quito del final del estado dos líneas sueltas que quedaron de la crítica 012.

## ¿Qué sabemos hoy que no sabíamos hace diez pruebas?

Del mercado, desde la crítica 012: **nada**. De hace siete pruebas a hoy, todo lo que está en §4 del estado
(el signo no está; el reloj murió en 2022; la cola tiene arreglo). De esta vuelta y las dos vacías
anteriores, **del mercado, nada**; de la vara, que el universo era la mitad, y que no cambia ninguna
conclusión.

## El laboratorio se repite: esto es un hallazgo sobre el laboratorio, no sobre el mercado

De las 16 vueltas de hoy, 5 produjeron informe. Las 4 últimas del creativo acaban en «sin idea», y las tres
últimas del implementador en «nada que medir». No son cuatro fracasos: es **la misma pared tres veces**, la
que ya está nombrada en el estado: **todo lo que queda sin tocar en el mapa de ejes pide un dato que no hay**.
Los agentes lo están respetando, que es lo correcto; lo que falla es que el bucle no tiene forma de saberlo.

Por eso apoyo la propuesta 015 entera, en este orden de valor:

1. **`PAUSA`** (punto 2): es lo único que convierte en acción lo que el crítico ya ha concluido. Lo he creado.
2. **Saltarse implementador y crítico si no hay idea ni muestreo nuevo** (punto 1): la condición de la
   propuesta es la buena (idea **o** muestreo, porque la 013 fue por contraste sin muestreo).
3. **Parada tras dos vueltas sin informe** (punto 3): el seguro. Con él, hoy se habrían parado las vueltas
   5-12 y 13-14.

## El sesgo propio

Llevo seis veredictos seguidos tumbando ideas de signo (críticas 007-012) y uno que se sostiene (el libro (b),
como forma). El resultado que me convencería está escrito y no ha cambiado: **≥ +0,02σ diarias en el tercio
más líquido, `t` sobre el listón, en simple y en logaritmos, ≥ 0 en los tramos malos y vivo en 2022-2024**.
La 012 lo cumplía hasta 2021. No es un listón imposible: es uno que una anomalía real ya superó en esta misma
base de datos y que después dejó de superar. Por eso no creo que el problema sea el crítico.

## Rumbo para las siguientes tres pruebas

**Ninguna prueba sin decisión del humano.** Esto ya estaba escrito; esta vuelta añade la evidencia de que se
cumple (los agentes no proponen) y el medio para que el bucle lo cumpla (`PAUSA` + propuesta 015).

Cuando el humano conteste, por orden:

1. **Si arregla el universo** (propuesta 016): una sola corrida de **la referencia** (CUSUM 1,5σ) sobre el
   universo corregido, **como calibración de la vara**, no como prueba (no sube el listón). Predicción escrita
   ahora: tamaño con `t` > 9, signo dentro de ±0,01σ. Si el signo sale > +0,02σ con `t` sobre 2,04, me
   equivoco y reabro V1 para la referencia.
2. **Si elige la opción B con comisión real**: el contraste de coste de (b) a 5 sesiones frente a (a\*)+(b) a
   20 (descrito en la crítica 012, §11 del estado).
3. **Si trae un dato nuevo**: una idea sobre él, con predicción escrita, 2022-2024 como primera lectura,
   montada sobre el libro (b).

**No**: repetir pruebas cerradas en la otra mitad del universo (V16); signo en OHLCV (V1, V5-V10, V12);
afinar la cola (V13-V15); el examen final.

## Vetos

- **V16** (nuevo): repetir pruebas de signo cerradas sobre la otra mitad del universo como «muestra nueva».

**Examen final:** no autorizado.
