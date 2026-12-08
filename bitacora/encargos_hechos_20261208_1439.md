<!-- Lo escribio el critico (gemini-4-carbon) en su critica del 2026-12-08.
     Corrio sin herramientas, asi que lo dejo dentro del texto en vez de en
     este fichero; aqui esta sacado tal cual, sin tocar una coma. -->

# ENCARGO AL IMPLEMENTADOR — Paso 0 + Pruebas n.º 9 (Ridge) y n.º 10 (LightGBM) en ranking transversal intradía

Este encargo sustituye al encargo fijo de `correr.py`. **NO uses `criba/correr.py`** y **NO copies nada a `criba/muestreos/`** (allí `limpiar` lo borra y `huellas.txt` bloquea la 015). Trabaja desde `bitacora/contrastes/` importando `bitacora/muestreos_sin_medir/misma_ventana_dias_previos.py` (y las utilidades estadísticas `ols_agrupado` y `TRAMOS_MALOS` de `criba/motor.py` sin modificar `motor.py`).

## 1. Datos, higiene y prohibición de fuga
- **Periodo estricto**: `2016-06-01` a `2024-05-31`. Corta cualquier serie diaria o listado de ficheros de minutos en `2024-05-31` al cargarlos (el tramo de examen posterior a junio de 2025 no se toca).
- **Limpieza diaria**: usa la lista explícita de `contrastes/023` (excluir `TIE` y `BMC`; corregir el split 4:1 de `AAPL` en `2020-08-31` y el dividendo especial de `KDP` en `2018-07-10`; mantener saltos reales como `PCG`).
- **Universo causal**: en cada sesión `D`, las **top-400 acciones por liquidez** (mediana móvil de 20 sesiones de `Close * Volume` desplazada con `.shift(1)`, solo datos hasta `D-1`).
- **Beta diaria y fuente**: verifica que la beta diaria de 60 sesiones hasta `D-1` se calcula contra `SPY/daily.parquet` (NO contra la vela de las 15:59 de SPY, para no perder las ~370 sesiones tras medias sesiones) y que cada fila `(ticker, sesion)` lleva la columna `fuente` (`1` = Polygon si ese día el ticker tiene alguna vela con hora >= 16:00; `0` = Alpha Vantage si no).

## 2. Tabla que hay que construir y guardar
Construye y guarda `bitacora/contrastes/026_tabla_intradia_v2.parquet`:
- Filas: `(ticker, sesion, hora)` elegibles en las 5 horas de decisión `H in {60, 120, 180, 240, 300}` (10:30 a 14:30 NY), con entrada en la apertura de `H+1` y salidas en `H+1+15`, `H+1+30`, `H+1+60` (además guarda el retorno entrando en `H+2` a 60 min para medir pérdida por 1 minuto extra de latencia).
- Columnas predictoras (**30 en total**, tabla congelada):
  1. **19 variables de la ventana previa** (las de la idea 014: `z`, `vrel`, `sig_h`, `beta`, `r_spy_win`, `z30`, `z15`, `z5`, `acel`, `z_desde_apertura`, `r_spy_desde_apertura`, `dist_vwap`, `pos_rango_dia`, `vrel_5m`, `vol_realizada_15_60`, `rango_ventana`, `liq`, `res_ayer`, `hueco_noche`).
  2. **8 variables de periodicidad inter-día y flujo firmado BVC** (las de `misma_ventana_dias_previos.py` de la idea 015: `mv_*` y `bvc_*`).
  3. **3 variables cruzadas de semejantes** (post-proceso sobre la tabla): al inicio de cada mes natural `M`, usando solo los residuos diarios frente a `beta * SPY` de las 250 sesiones anteriores a `M` (mínimo 150 sesiones comunes), halla para cada acción sus **10 acciones más correlacionadas** (mayor correlación de Pearson). Calcula en cada `(sesion, hora)` de `M`:
     - `z_sem`: media de `z` de esas 10 semejantes en la misma `(sesion, hora)`.
     - `z_menos_sem`: `z - z_sem`.
     - `vrel_sem`: media de `vrel` de esas 10 semejantes en la misma `(sesion, hora)`.

## 3. Paso 0 — Calibración y diagnósticos descriptivos (NO suben el contador)
Guarda la salida en `bitacora/contrastes/026_paso0_y_modelos.salida.md`:
1. **Puerta de calibración (obligatoria antes de entrenar modelos)**: asigna signo aleatorio `{ -1, +1 }` con `np.random.default_rng(0)` a todas las filas elegibles, resta la media de la sesión-hora y calcula `t` agrupado por sesión sobre `y_s60`. **Si `|t| >= 2.0`, ABORTA aquí**: no corras las pruebas 9 ni 10 ni apuntes nada en `registro_pruebas.csv`.
2. **Descriptivo A (cierre de duda de la 014)**: pago de `-sign(z) * y_s60` para eventos `|z| > 1.5` y `vrel > 2.0` (menos media de elegibles de sesión-hora) en `2016-2021` y `2022-2024`, partido por `fuente` (AV vs Polygon).
3. **Descriptivo B (corte B de la 015 y corte de semejantes)**: pago en `2016-2021` y `2022-2024` (partido por `fuente`) del corte B de `mv_*` (tal cual y neutralizado por regresión lineal contra `beta` dentro de cada sesión-hora) y del decil extremo de `-z_menos_sem` (comprar la rezagada frente a sus 10 semejantes y vender la adelantada).

## 4. Pruebas n.º 9 (listón |t| = 2,09) y n.º 10 (listón |t| = 2,13)
Si pasa la calibración, ejecuta ambos modelos y regístralos como pruebas **9** y **10** en `registro_pruebas.csv` y en un nuevo informe `res_011_modelos_transversales_intradia_60m.md`:
- **Objetivo de entrenamiento**: `A_y_s60` = `y_s60` centrado por `(sesion, hora)` sobre **todas** las filas elegibles.
- **Transformación sin fuga**: dentro de cada `(sesion, hora)`, convierte cada una de las 30 variables en su rango percentil centrado en `[-0.5, +0.5]`, e imputa `NaN -> 0.0`.
- **Walk-forward anual expansivo**: para cada año de prueba `Y` en `2018, 2019, 2020, 2021, 2022, 2023, 2024`, entrena exclusivamente con filas de años `< Y` dejando un **embargo de las últimas 5 sesiones** del año `Y-1`, y predice todas las filas de `Y`.
- **Modelos fijos (prohibido tocar hiperparámetros)**:
  - **Prueba n.º 9**: `sklearn.linear_model.Ridge(alpha=1000.0)`
  - **Prueba n.º 10**: `lightgbm.LGBMRegressor(num_leaves=31, learning_rate=0.05, n_estimators=300, min_child_samples=5000, subsample=0.5, subsample_freq=1, colsample_bytree=0.8, random_state=0, n_jobs=-1)`
- **Cartera evaluada**: en cada `(sesion, hora)`, compra equiponderado el **decil 10** (10% de mayor predicción) y vende equiponderado el **decil 1** (10% de menor predicción). Pago por apuesta en sigmas = `(mean_D10(y_s60) - mean_D1(y_s60)) / 2`, con `t` agrupado por **sesión**.
- **Columnas obligatorias en el informe (CERO comisiones restadas)**:
  1. Pago en `sigma_h` y **retorno bruto en puntos básicos por apuesta (ida y vuelta)**, para `2022-2024` (lectura principal), `2018-2021`, `2018-2024`, año por año, y tramos malos vs resto.
  2. **Curva diaria en euros brutos** con 150.000 € brutos por hora (75.000 € largos en D10 + 75.000 € cortos en D1, cubiertos con `beta * SPY` y también sin SPY ya que D10 vs D1 es L/S): media €/día, desviación típica €/día, Sharpe anualizado, número de días `< -1.000 €`, número de días `< -2.000 €` y peor día.
  3. **Hechos de ejecución**: órdenes/día sin netear y **órdenes/día neteadas** entre horas consecutivas, tamaño medio en € por orden, pago entrando 1 minuto después (`H+2`), salidas a 15 y 30 min, desglose en `2022-2024` por `fuente` (AV vs Polygon) y por **tercil de liquidez `liq`** (bajo, medio, alto), tabla de los 10 deciles e importancia top-10 de variables.

## 5. Regla de muerte escrita antes de correr
Cada modelo (9 y 10 por separado) **MUERE** si en **`2022-2024`** su pago medio D10 − D1 es **`< +0.03 sigma_h` por apuesta** o su **`t` agrupado por sesión es menor que su listón** (`2.09` para Ridge; `2.13` para LightGBM), o si el pago en `2022-2024` es `<= 0` en cualquiera de las dos fuentes de minutos.
