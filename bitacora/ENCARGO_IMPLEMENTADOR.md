<!-- Este encargo lo pone el humano, por encima del que dejo el critico.
     Motivo: el critico mando comprar datos teniendo cuatro cosas gratis sin
     medir, y tres de ellas las senalan sus propios numeros. -->

# ENCARGO — Lo que hay que agotar ANTES de pedir un euro

El critico ha concluido que el OHLCV del top-400 esta agotado y ha pedido
comprar datos. Puede que acabe teniendo razon, pero hay cuatro medidas que
cuestan cero euros y que sus propios numeros estan senalando. **Ninguna se ha
hecho.** Se hacen antes.

Reutiliza `bitacora/contrastes/026_tabla_intradia_v2.parquet`, que ya esta en
disco, y el mismo modelo LightGBM y el mismo walk-forward anual con embargo de
`res_011`. No cambies el motor, no cambies la forma de medir, no toques
`criba/motor.py`. Agrupa el `t` por sesion como siempre.

## 1. Las acciones que nadie ha mirado (la escalera de liquidez, estirada)

El reparto de `res_011` en 2022-2024 fue: tercil mas liquido `+0,19 pb`, medio
`+0,30 pb`, **menos liquido `+0,59 pb`**. La senal se triplica al bajar. Y hay
~300 acciones en `raw_stocks` (puestos #401 a #782 por liquidez) que el
laboratorio nunca ha tocado por quedarse en el top-400.

Extiende la tabla a esas acciones y mide el mismo modelo por **quintiles de
liquidez sobre el universo ampliado**, no solo dentro del top-400. Da el pago en
pb, el `t`, las ordenes al dia y el tamano por orden en cada quintil.

Antes de nada, limpia: el creativo dejo aviso de series corruptas en ese tramo
(`CBE`, `CFC` y otras). Documenta cuales excluyes y por que, y comprueba que no
hay sesgo de supervivencia en el listado.

**Lo que mata esta pieza**: que el quintil mas bajo del universo ampliado no
pague mas que el tercil bajo del top-400.

## 2. Un modelo por grupo, en vez de uno para todas

Once informes con un solo modelo para todo el universo. Que el pago varie por un
factor de tres entre tramos es la prueba de que agrupar destruye senal.

Entrena **el mismo LightGBM por separado** en al menos estos cortes, y compara
cada uno contra el modelo unico sobre las mismas filas:
- por **quintil de liquidez**
- por **sector** (o, si no hay sector en disco, por grupos de acciones
  correlacionadas formados con los residuos de los 250 dias anteriores a cada
  mes, igual que ya se hace para los 10 semejantes)

Los grupos se forman **solo con informacion anterior** a cada periodo de prueba.
Cada grupo tiene que conservar muestra suficiente para que el `t` signifique
algo: di cuantas filas quedan en el mas pequeno y descarta los que no lleguen.

**Lo que mata esta pieza**: que ningun corte supere al modelo unico en 2022-2024.

## 3. La cartera que suma, no las piezas sueltas

Esto es lo que no se ha hecho nunca y es lo que pide el humano: **muchas
apuestas que se contrarresten entre ellas**.

Coge todo lo que ha sobrevivido con signo positivo en 2022-2024, por poco que
sea cada cosa: la prediccion del modelo a 60 min, el valor relativo frente a
semejantes (`-z_menos_sem`), la periodicidad inter-dia (`mv_1 + mv_2_5`), y lo
que salga de los puntos 1 y 2. Monta **una sola cartera** que las combine
(ponderacion igual, y tambien inversa a su volatilidad) y mide:
- la **correlacion entre las senales** dia a dia, que es lo que decide si suman
- media en euros al dia, desviacion tipica, Sharpe anualizado
- dias por debajo de -1.000 EUR, dias por debajo de -2.000 EUR, peor dia
- ordenes al dia y tamano por orden de la cartera conjunta

No apliques el liston de `+0,03 sigma` a las piezas: ese liston se escribio para
una sola senal y una sola rotacion. **El liston de la cartera son los euros al
dia con 150.000 EUR y la forma de la cola.**

## 4. El mismo pronostico, aguantado mas tiempo

La prediccion a 60 minutos, ¿cuanto paga si la apuesta se mantiene **1 sesion,
5 sesiones y 20 sesiones**? Es la misma columna ya calculada contra otro
horizonte de salida: cuesta minutos. Da el pago y el `t` de cada plazo y las
ordenes al dia que implica cada uno.

## Lo que escribes

Un `res_012_*.md` con las cuatro secciones, cada una con su veredicto segun la
regla que lleva escrita arriba. Y al final, una tabla de una linea por pieza:
que paga, que `t`, cuantas ordenes al dia, cuantos euros al dia.
