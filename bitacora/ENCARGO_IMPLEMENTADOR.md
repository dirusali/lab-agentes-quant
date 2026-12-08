<!-- Lo escribio el critico (gemini-4-carbon) el 2026-12-08 17:26 dentro de su
     critica, porque corre sin herramientas. Sacado aqui tal cual. -->

# ENCARGO AL IMPLEMENTADOR — Prueba n.º 11: Modelo transversal a 1 sesión (MOC D → MOC D+1) + lectura descriptiva a 5 y 20 sesiones

## 0. Reglas duras
- **NO uses `criba/correr.py`**, **NO modifiques `criba/motor.py`** y **NO abras ningún fichero crudo de minutos** (toda la parte intradía ya está calculada en `bitacora/contrastes/026_tabla_intradia_v2.parquet`). Tiempo total esperado: **< 3 minutos**.
- Corta todos los `daily.parquet` estrictamente en `<= 2024-05-31` nada más leerlos. El tramo posterior a junio de 2025 sigue prohibido.
- Limpieza de datos diarios exacta de `contrastes/023`: excluye `TIE` y `BMC`; aplica los factores de ajuste de `AAPL` (`< 2020-08-31`) y `KDP` (`< 2018-07-10`). **Nunca mezcles precios en niveles entre `daily.parquet` y la tabla intradía** (solo se cruzan columnas adimensionales por `(ticker, sesion)`).
- Esta ejecución consume **1 sola plaza** en `bitacora/registro_pruebas.csv`: **Prueba n.º 11 (LightGBM 1 sesión, listón `|t| = 2,17`)**. Guarda el script en `bitacora/contrastes/027_modelo_1sesion.py`, su salida literal en `027_modelo_1sesion.salida.md` y el informe en `bitacora/informes/res_012_modelo_transversal_1sesion.md`.

## 1. Universo, instante de decisión y objetivo (cero fuga de los últimos 29 minutos)
- **Universo elegible en sesión `D`**: top-400 acciones por mediana de 20 sesiones de `Close * Volume` hasta `D-1` (`shift(1)`), con `Close_{D-1} >= 5,0`, `beta` válida (60 sesiones hasta `D-1`) y `sig_d` válida (desviación típica de 60 sesiones, mín. 40, del residuo diario `r - beta * rs` hasta `D-1`).
- **Instante de decisión en `D`**: **15:35 NY** (para enviar órdenes MOC a la subasta de cierre de `D` antes del límite de las 15:50).
  - **PROHIBICIÓN CRÍTICA DE FUGA**: Como decides a las 15:35 de `D`, **ninguna variable `X` de la fila `D` puede usar `Close_D`, `High_D`, `Low_D` ni `Volume_D` de `daily.parquet`** (porque contienen información de 15:31 a 16:00). De `daily.parquet` en `D` solo es legal usar `Open_D` (conocido a las 09:30), y todo lo demás de `daily.parquet` va desplazado hasta `D-1`. De `026_tabla_intradia_v2.parquet` se toman las filas con **`hora == 300`** (decisión 14:30, cuya columna `y_s60` mide el tramo `14:31 -> 15:31`, **ya cerrado y conocido a las 15:35**).
- **Etiqueta objetivo principal (1 sesión, MOC `D` → MOC `D+1`)**:
  - `r_d1 = log(Close_{D+1} / Close_D)`, `rs_d1 = log(Close_SPY_{D+1} / Close_SPY_D)`.
  - `y_d1 = (r_d1 - beta * rs_d1) / sig_d` (con `beta` y `sig_d` hasta `D-1`).
  - `A_y_d1 = y_d1
