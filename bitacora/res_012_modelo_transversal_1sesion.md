# res_012 — Prueba n.º 11: Modelo transversal a 1 sesión (`MOC D → MOC D+1`) + lectura descriptiva a 5 y 20 sesiones

> **Este informe NO lo ha escrito el motor.** Sustituye al flujo de `criba/correr.py` siguiendo al pie de la
> letra `bitacora/ENCARGO_IMPLEMENTADOR.md` (Prueba n.º 11, listón `|t| = 2,17`; `motor.listón(11) = 2,19`).
> Se ejecutó con `bitacora/contrastes/027_modelo_1sesion.py` leyendo los `daily.parquet` cortados en
> `<= 2024-05-31` y la tabla congelada `bitacora/contrastes/026_tabla_intradia_v2.parquet` en `hora == 300`
> (sin abrir ningún fichero crudo de minutos), usando `ols_agrupado`, `TRAMOS_MALOS`, `listón` y
> `variables_baratas` de `criba/motor.py` sin modificarlo. **No hay puertas 1, 2 ni 3 de la criba.**
>
> El Paso 0 y las lecturas descriptivas a 5 y 20 sesiones no suben el contador. La **Prueba n.º 11 (LightGBM
> transversal a 1 sesión, listón `|t| = 2,17`)** queda apuntada en `bitacora/registro_pruebas.csv`. Lo que
> sigue hasta «Lectura del implementador» es la salida literal de
> `bitacora/contrastes/027_modelo_1sesion.salida.md`.

**Veredicto según la regla preregistrada antes de correr (§6 del encargo): MUERE por las dos condiciones de
muerte en `2022-2024` (`pago_sig = +0,0118 σ_d < +0,0400 σ_d` y `t = 1,03 < 2,17`).**

- **Calibración (Paso 0.1)**: **PASA** (`pago = −0,00049 σ_d`, `t = −0,38`, dentro de `|t| < 2,00`).
- **Prueba n.º 11 — LightGBM 1 sesión (`MOC D → MOC D+1`)**: **MUERE**. En `2022-2024` paga **+0,0118 σ_d**
  (**+1,83 pb** brutos cubiertos; **+27,4 €/día** sobre `150.000 €`, 0 comisiones) con **`t = 1,03`** (ni
  alcanza el listón `2,17` ni el umbral de `+0,0400 σ_d`). En `2018-2024` completo queda plano (**−0,0005 σ_d**,
  `t = −0,07`, **+0,7 €/día** brutos) y en `2024` es negativo (**−0,0120 σ_d**, `t = −0,63`).

---

# 027 — Prueba n.º 11: Modelo transversal a 1 sesión (MOC D → MOC D+1) + lectura descriptiva a 5 y 20 sesiones

## 0. Higiene y resumen del universo diario + LEFT JOIN intradía (`hora == 300`)

- Periodo efectivo con `Close_{D+1}` válido: **`2016-09-28` a `2024-05-30`** (corte estricto de todos los ficheros en `<= 2024-05-31`).
- Sesiones de SPY en `2016-09-21..2024-05-31`: **1936** | Sesiones válidas (`>= 200` en `hora == 300`): **1921** (excluidas **15** medias sesiones de NYSE) | Sesiones con `Close_{D+1}` válido: **1915** (2016-2021: **1313**, 2018-2024: **1601**, 2022-2024: **602**).
- Filas elegibles: **762,393** (top-400 bruto en sesiones válidas: 768,400; descartadas por `Close_{D-1} < 5`, `beta`/`sig_d` o `Close_D`/`Close_{D+1}` faltantes: 6,007).
- Acciones distintas: **572** | Mediana de acciones elegibles/sesión: **400**.
- Cobertura LEFT JOIN con `hora == 300`: **78.99%** total (**77.12%** en 2022-2024; ~84 acciones/día conservadas sin intradía).
- `sig_d`: mediana **0.01393** (139.3 pb), mínimo **0.00236**, p95 **0.03213**.
- `y_d1`: media `-0.0104`, sd `1.1312`, min `-68.56`, max `25.40` (sin recortar ni winsorizar).
- Semejantes causales mensuales: **86/93** meses con pares; cobertura en 2018-2024 de `res1d_menos_sem` **98.94%** (mediana **10** vecinos), de `y60_menos_sem` **78.38%**.
- Variables `X`: **65** (25 Bloque A + 27 Bloque B + 8 Bloque C ranqueadas en `[-0,5, +0,5]` + 5 Bloque D sin ranquear; cero `dropna` sobre `X`).

## Paso 0 — Calibración obligatoria y valor relativo puro a 1 sesión (0 plazas)

### 0.1 Puerta de calibración (umbral de aborto `|t| >= 2,00`)

| prueba de calibración | n | sesiones | pago (`sigma_d`) | t agrupado por sesión | estado |
|---|---|---|---|---|---|
| signo aleatorio `{-1, +1}` (`rng(0)`) × `A_y_d1` (puerta obligatoria) | 762,393 | 1915 | -0.00049 | -0.38 | **PASA** |
| cartera `D10 − D1` con orden aleatorio (`rng(1)`) | 1915 días | 1915 | +0.00299 | 1.07 | descriptivo |

### 0.2 Descriptivo de valor relativo puro a 1 sesión (`D10 − D1`, 0 modelos, 0 plazas)

| señal pura (`D10` largo − `D1` corto) | periodo | sesiones | pago (`sigma_d`) | t (sesión) | bruto cubierto (pb) | t pb cub. |
|---|---|---|---|---|---|---|
| `-res1d_menos_sem` (1 sesión previa vs 10 semejantes) | 2016-2021 | 1186 | -0.0037 | -0.68 | +0.05 | 0.05 |
| `-res1d_menos_sem` (1 sesión previa vs 10 semejantes) | **2022-2024** | 602 | +0.0093 | 1.32 | +0.70 | 0.61 |
| `-res1d_menos_sem` (1 sesión previa vs 10 semejantes) | 2016-2024 | 1788 | +0.0007 | 0.15 | +0.27 | 0.35 |
| `-dia1531_menos_sem` (día D hasta 15:31 vs 10 semejantes) | 2016-2021 | 1185 | +0.0002 | 0.03 | +0.92 | 0.83 |
| `-dia1531_menos_sem` (día D hasta 15:31 vs 10 semejantes) | **2022-2024** | 602 | +0.0016 | 0.18 | +0.33 | 0.25 |
| `-dia1531_menos_sem` (día D hasta 15:31 vs 10 semejantes) | 2016-2024 | 1787 | +0.0007 | 0.12 | +0.72 | 0.84 |
| `-res5d_menos_sem` (5 sesiones previas vs 10 semejantes) | 2016-2021 | 1186 | +0.0040 | 0.65 | +1.47 | 1.27 |
| `-res5d_menos_sem` (5 sesiones previas vs 10 semejantes) | **2022-2024** | 602 | +0.0073 | 0.92 | +1.21 | 0.92 |
| `-res5d_menos_sem` (5 sesiones previas vs 10 semejantes) | 2016-2024 | 1788 | +0.0051 | 1.05 | +1.38 | 1.56 |

---

## Prueba n.º 11 — LightGBM transversal a 1 sesión (listón `|t| = 2.17`; `motor.listón(11) = 2.19`)

### Entrenamiento walk-forward anual expansivo (embargo 5 sesiones)

| año prueba | inicio train | fin train (tras embargo) | 5 sesiones embargadas | filas train | filas test | tiempo |
|---|---|---|---|---|---|---|
| 2018 | 2016-09-28 | 2017-12-21 | 2017-12-22..2017-12-29 | 123,447 | 99,193 | 2.7s |
| 2019 | 2016-09-28 | 2018-12-20 | 2018-12-21..2018-12-31 | 222,641 | 99,255 | 3.5s |
| 2020 | 2016-09-28 | 2019-12-20 | 2019-12-23..2019-12-31 | 321,900 | 100,178 | 4.3s |
| 2021 | 2016-09-28 | 2020-12-22 | 2020-12-23..2020-12-31 | 422,078 | 97,875 | 5.3s |
| 2022 | 2016-09-28 | 2021-12-23 | 2021-12-27..2021-12-31 | 519,948 | 99,880 | 5.9s |
| 2023 | 2016-09-28 | 2022-12-22 | 2022-12-23..2022-12-30 | 619,828 | 99,000 | 6.6s |
| 2024 | 2016-09-28 | 2023-12-21 | 2023-12-22..2023-12-29 | 718,833 | 41,565 | 7.3s |

### 1. Tabla principal — 1 sesión (`MOC D → MOC D+1`, `D10 − D1`, pago por apuesta)

| tramo | sesiones | pago (`sigma_d`) | t (sesión) | bruto cubierto (pb) | t pb cub. | bruto L/S sin SPY (pb) | t pb L/S |
|---|---|---|---|---|---|---|---|
| **2022-2024 (lectura principal)** | 602 | +0.0118 | 1.03 | +1.83 | 0.96 | +3.17 | 1.37 |
| 2018-2021 | 999 | -0.0079 | -0.85 | -1.02 | -0.64 | -1.42 | -0.75 |
| 2018-2024 (todo OOS) | 1601 | -0.0005 | -0.07 | +0.05 | 0.04 | +0.31 | 0.21 |
| TRAMOS_MALOS (2018-2024) | 352 | -0.0093 | -0.40 | -0.86 | -0.21 | -0.11 | -0.02 |
| resto (2018-2024) | 1249 | +0.0020 | 0.30 | +0.30 | 0.28 | +0.43 | 0.36 |
| año 2018 | 248 | -0.0151 | -1.06 | -2.30 | -1.25 | -1.10 | -0.54 |
| año 2019 | 249 | +0.0023 | 0.16 | +1.14 | 0.65 | +0.41 | 0.21 |
| año 2020 | 251 | -0.0007 | -0.03 | +1.37 | 0.26 | -1.89 | -0.30 |
| año 2021 | 251 | -0.0181 | -1.16 | -4.30 | -1.70 | -3.06 | -1.10 |
| año 2022 | 250 | +0.0186 | 0.90 | +3.62 | 0.98 | +6.30 | 1.35 |
| año 2023 | 248 | +0.0148 | 0.90 | +2.33 | 0.96 | +2.14 | 0.79 |
| año 2024 | 104 | -0.0120 | -0.63 | -3.67 | -1.19 | -1.90 | -0.55 |

*Verificación a nivel de apuesta (`D10 ∪ D1`, `ols_agrupado` por sesión)*: 2022-2024 (`n=47,865`): `+0.0118 σ_d (t = 1.03)`; 2018-2024 (`n=126,940`): `-0.0005 σ_d (t = -0.07)`.

### 2. Descomposición Noche (`Close_D → Open_{D+1}`) vs Sesión de `D+1` (`Open_{D+1} → Close_{D+1}`)

| tramo | componente | sesiones | pago (`sigma_d`) | t (sesión) | bruto cubierto (pb) | t pb cub. |
|---|---|---|---|---|---|---|
| 2022-2024 | Noche (`Close_D → Open_{D+1}`) | 602 | +0.0125 | 2.37 | +1.67 | 1.95 |
| 2022-2024 | Sesión `D+1` (`Open_{D+1} → Close_{D+1}`) | 602 | -0.0007 | -0.08 | +0.15 | 0.09 |
| 2022-2024 | Total 1 sesión (`Close_D → Close_{D+1}`) | 602 | +0.0118 | 1.03 | +1.83 | 0.96 |
| 2018-2024 | Noche (`Close_D → Open_{D+1}`) | 1601 | +0.0059 | 1.92 | +0.79 | 1.45 |
| 2018-2024 | Sesión `D+1` (`Open_{D+1} → Close_{D+1}`) | 1601 | -0.0064 | -1.02 | -0.90 | -0.81 |
| 2018-2024 | Total 1 sesión (`Close_D → Close_{D+1}`) | 1601 | -0.0005 | -0.07 | +0.05 | 0.04 |

### 3. Curva diaria en euros brutos (`150.000 €` = `75.000 €` largos D10 + `75.000 €` cortos D1, 0 comisiones)

| tramo y cobertura | sesiones | media €/día | sd €/día | Sharpe anual | días < -1.000 € | días < -2.000 € | semanas < -4.000 € | peor día (€ y fecha) |
|---|---|---|---|---|---|---|---|---|
| 2022-2024 · cubierto beta×SPY | 602 | +27.4 | 702.0 | +0.62 | 39 (6.48%) | 4 (0.66%) | 0/126 (0.00%) | -2567 € (2022-05-11) |
| 2022-2024 · sin SPY (L/S puro) | 602 | +47.5 | 853.7 | +0.88 | 53 (8.80%) | 9 (1.50%) | 0/126 (0.00%) | -2824 € (2022-05-25) |
| 2018-2021 · cubierto beta×SPY | 999 | -15.4 | 762.3 | -0.32 | 62 (6.21%) | 10 (1.00%) | 1/209 (0.48%) | -8150 € (2020-03-06) |
| 2018-2021 · sin SPY (L/S puro) | 999 | -21.2 | 892.6 | -0.38 | 62 (6.21%) | 14 (1.40%) | 2/209 (0.96%) | -9553 € (2020-03-06) |
| 2018-2024 · cubierto beta×SPY | 1601 | +0.7 | 740.3 | +0.02 | 101 (6.31%) | 14 (0.87%) | 1/335 (0.30%) | -8150 € (2020-03-06) |
| 2018-2024 · sin SPY (L/S puro) | 1601 | +4.6 | 878.5 | +0.08 | 115 (7.18%) | 23 (1.44%) | 2/335 (0.60%) | -9553 € (2020-03-06) |

### 4. Hechos de ejecución (cero comisiones ni horquilla restadas)

| periodo | órdenes/día sin netear (media / mediana) | tamaño medio sin netear | órdenes/día neteadas (media / mediana) | reducción por neteo | tamaño medio neto | rotación diaria (un lado / bruto % capital) |
|---|---|---|---|---|---|---|
| 2022-2024 | 159.0 / 160 | 1887 € | 121.7 / 123 | 23.4% | 1983 € | 80.5% / 161.0% |
| 2018-2024 | 158.6 / 160 | 1892 € | 122.8 / 124 | 22.6% | 1978 € | 80.9% / 161.9% |

### 5. Cortes diagnósticos en `2022-2024`

#### 5.1 Por tercil de liquidez (`liquidez` en `D-1`, dentro de cada sesión)

| tercil de liquidez (2022-2024) | apuestas D10+D1 | pago apuesta `A_y_d1` (`t`) | pb cub. apuesta (`t`) | pago `D10 − D1` intra-tercil `sigma_d` (`t`) | pb cub. intra-tercil (`t`) |
|---|---|---|---|---|---|
| Bajo (T1) | 13,900 | +0.0039 (0.28) | +0.28 pb (0.13) | +0.0066 (0.48) | +0.54 pb (0.25) |
| Medio (T2) | 15,696 | +0.0167 (1.13) | +2.91 pb (1.19) | +0.0183 (1.26) | +3.49 pb (1.46) |
| Alto (T3) | 18,269 | +0.0136 (1.02) | +2.09 pb (0.89) | +0.0134 (0.99) | +1.99 pb (0.84) |

#### 5.2 Por presencia de intradía (`hora == 300`) y por fuente (`AV` vs `Polygon`) en `2022-2024`

| grupo (2022-2024) | filas totales | apuestas D10+D1 | pago apuesta `A_y_d1` (`t`) | pb cub. apuesta (`t`) | sesiones con D10 y D1 | `D10 − D1` intra-grupo `sigma_d` (`t`) |
|---|---|---|---|---|---|---|
| Intradía presente (`hora == 300`) | 185,441 | 42,983 | +0.0118 (1.04) | +1.65 pb (0.91) | 602 | +0.0141 (1.21) |
| Intradía ausente (solo diario) | 55,004 | 4,882 | +0.0116 (0.49) | +3.43 pb (0.69) | 492 | +0.0135 (0.54) |
|   ↳ Fuente Alpha Vantage (`fuente=0`) | 34,681 | 7,652 | +0.0254 (1.42) | +3.45 pb (1.30) | 502 | +0.0192 (0.98) |
|   ↳ Fuente Polygon (`fuente=1`) | 150,760 | 35,331 | +0.0089 (0.76) | +1.26 pb (0.68) | 602 | +0.0102 (0.84) |

#### 5.3 Tabla de los 10 deciles (`D1..D10`) y correlación de Spearman

| decil | 2022-2024 `A_y_d1` (`t`) | 2022-2024 pb cub. centrado | 2018-2024 `A_y_d1` (`t`) | 2018-2024 pb cub. centrado |
|---|---|---|---|---|
| D1 | -0.0143 (-1.08) | -2.12 pb | -0.0016 (-0.20) | -0.33 pb |
| D2 | -0.0102 (-1.12) | -2.36 pb | +0.0016 (0.28) | +0.01 pb |
| D3 | -0.0036 (-0.44) | +0.01 pb | +0.0034 (0.70) | +0.80 pb |
| D4 | -0.0026 (-0.35) | -0.71 pb | +0.0013 (0.29) | -0.02 pb |
| D5 | +0.0017 (0.26) | -0.64 pb | +0.0057 (1.35) | +0.42 pb |
| D6 | -0.0021 (-0.33) | +0.37 pb | -0.0048 (-1.18) | -0.39 pb |
| D7 | +0.0139 (1.80) | +1.95 pb | +0.0019 (0.44) | +0.36 pb |
| D8 | +0.0075 (0.94) | +2.05 pb | -0.0009 (-0.18) | +0.41 pb |
| D9 | +0.0007 (0.08) | -0.07 pb | -0.0039 (-0.66) | -0.98 pb |
| D10 | +0.0092 (0.70) | +1.53 pb | -0.0026 (-0.31) | -0.24 pb |

- Correlación de Spearman de los 10 deciles (`D1..D10`): **2022-2024: `+0.855`** (`D10 = +0.0092` vs `D1 = -0.0143`); **2018-2024: `-0.406`** (`D10 = -0.0026` vs `D1 = -0.0016`).

#### 5.4 Importancia top-15 de variables (ganancia % y splits % medios 2018-2024 y en 2024)

| # | variable | bloque | ganancia media 18-24 (%) | splits medios 18-24 (%) | ganancia 2024 (%) | splits 2024 (%) |
|---|---|---|---|---|---|---|
| 1 | `disp_d1` | D (régimen) | 8.95% | 7.41% | 11.67% | 9.14% |
| 2 | `spy_ret_5d` | D (régimen) | 6.43% | 5.37% | 7.74% | 6.21% |
| 3 | `spy_vol_20d` | D (régimen) | 6.19% | 4.89% | 6.84% | 5.40% |
| 4 | `r_spy_1531` | D (régimen) | 5.92% | 5.29% | 6.79% | 5.98% |
| 5 | `spy_ret_20d` | D (régimen) | 5.62% | 4.95% | 6.75% | 5.73% |
| 6 | `vrel` | B (intradía) | 2.51% | 2.61% | 1.96% | 2.19% |
| 7 | `beta_60d` | A (diaria) | 2.15% | 2.05% | 2.24% | 1.96% |
| 8 | `vol_60d` | A (diaria) | 2.11% | 2.04% | 1.83% | 1.70% |
| 9 | `dia1531_sem` | C (semejantes) | 2.01% | 1.93% | 2.14% | 2.08% |
| 10 | `gap_d` | A (diaria) | 1.79% | 1.65% | 1.95% | 1.67% |
| 11 | `y60_sem` | C (semejantes) | 1.74% | 1.80% | 1.64% | 1.79% |
| 12 | `hl_ratio_prev` | A (diaria) | 1.62% | 1.74% | 1.34% | 1.50% |
| 13 | `gap_res_d` | A (diaria) | 1.60% | 1.73% | 1.54% | 1.63% |
| 14 | `ret_5d` | A (diaria) | 1.49% | 1.17% | 1.32% | 1.01% |
| 15 | `z_cierre_a_1531` | B (intradía) | 1.40% | 1.56% | 1.32% | 1.49% |

Ganancia acumulada por bloque (media 18-24 / 2024): **A (diaria)**: 30.3% / 27.9% · **B (intradía)**: 27.8% / 23.8% · **C (semejantes)**: 8.7% / 8.5% · **D (régimen)**: 33.1% / 39.8%.

### 6. Lectura descriptiva a 5 y 20 sesiones (mismas predicciones OOS de LightGBM, 0 modelos nuevos, 0 plazas)

#### 6.1 Pago `D10 − D1` sobre `A_y_d5` y `A_y_d20` con `t` agrupado sin solape (semanal para 5d, mensual para 20d)

| horizonte y agrupación | periodo | sesiones válidas | grupos (sem/mes) | pago (`sigma_h`) | t (sin solape) | bruto cubierto (pb) | t pb cub. (sin solape) |
|---|---|---|---|---|---|---|---|
| 5 sesiones (`MOC D → MOC D+5`, agrupado por semana natural) | 2022-2024 | 598 | 125 | +0.0006 | 0.04 | -1.51 | -0.30 |
| 5 sesiones (`MOC D → MOC D+5`, agrupado por semana natural) | 2018-2024 | 1597 | 334 | -0.0027 | -0.27 | +0.41 | 0.10 |
| 20 sesiones (`MOC D → MOC D+20`, agrupado por mes natural) | 2022-2024 | 583 | 29 | -0.0075 | -0.34 | -8.31 | -0.57 |
| 20 sesiones (`MOC D → MOC D+20`, agrupado por mes natural) | 2018-2024 | 1582 | 77 | +0.0070 | 0.55 | +1.93 | 0.24 |

#### 6.2 Libro escalonado real sin solape (`150.000 €` totales, cubierto `beta × SPY`, 0 comisiones)

| libro escalonado | periodo | sesiones | media €/día | sd €/día | Sharpe anual | t diario (sin solape) | días < -2.000 € | peor día (€ y fecha) | órdenes/día neteadas |
|---|---|---|---|---|---|---|---|---|---|
| 1/5 diario mantenido 5 sesiones | 2022-2024 | 606 | -4.8 | 406.2 | -0.19 | -0.29 | 0 (0.00%) | -1759 € (2022-07-05) | 128.5 |
| 1/5 diario mantenido 5 sesiones | 2018-2024 (tras arranque) | 1609 | +1.8 | 485.6 | +0.06 | 0.15 | 6 (0.37%) | -4252 € (2020-03-17) | 128.5 |
| 1/20 diario mantenido 20 sesiones | 2022-2024 | 606 | -4.9 | 264.3 | -0.29 | -0.46 | 0 (0.00%) | -1005 € (2022-03-04) | 133.4 |
| 1/20 diario mantenido 20 sesiones | 2018-2024 (tras arranque) | 1594 | +1.9 | 346.1 | +0.09 | 0.22 | 2 (0.13%) | -2611 € (2020-03-30) | 133.0 |

---

## Veredicto de la Prueba n.º 11 (regla preregistrada §6; listón `|t| = 2.17`, `motor.listón(11) = 2.19`)

| condición (lectura principal 2022-2024, 1 sesión) | resultado | estado |
|---|---|---|
| Muerte 1: `pago_sig < +0,0400 σ_d` | `+0.0118 σ_d` (`+1.83 pb` cub.) | **MUERE** |
| Muerte 2: `t < 2.17` | `t = 1.03` | **MUERE** |
| Pase 1: `pago_sig >= +0,0750 σ_d` | `+0.0118 σ_d` | no |
| Pase 2: `t >= 2.17` | `t = 1.03` | no |
| Pase 3: positivo en `2023` y `2024` por separado | `2023: +0.0148 σ_d`; `2024: -0.0120 σ_d` | no |
| Pase 4: perfil monótono (`D10 > D1` y Spearman `> 0`) | `D10=+0.0092`, `D1=-0.0143`, Spearman=`+0.855` | sí |

**Veredicto final Prueba n.º 11: MUERE (magnitud +0.0118 < +0.0400 sigma_d; t 1.03 < 2.17)**

Tiempo total de ejecución: **108.0 s**

---

## Lectura del implementador

**Qué ha pasado, en una frase.**
El modelo transversal LightGBM a 1 sesión (`MOC D → MOC D+1`) **muere con claridad** por las dos reglas de muerte a la vez: en `2022-2024` paga **+0,0118 σ_d** (**+1,83 pb** brutos cubiertos, **+27,4 €/día** sobre `150.000 €` antes de costes) con **`t = 1,03`** (muy lejos del listón `2,17` y del mínimo de `+0,0400 σ_d`), en `2018-2024` completo es prácticamente cero (**−0,0005 σ_d**, `t = −0,07`) y sus mismas predicciones no arrastran nada a 5 ni a 20 sesiones.

**Lo que he tenido que decidir yo.**
- **Sin corte artificial por longitud total del fichero diario (`len >= 300`)**: no he descartado acciones por tener menos de 300 filas hasta `2024-05-31` (eso usaría información futura en salidas a bolsa recientes como `KVUE`, `VLTO`, `GEV` o `SOLV`); el propio requisito causal de `min_periods=40` en `beta` y `sig_d` excluye automáticamente cualquier acción hasta tener 40 sesiones válidas previas.
- **Orden causal del filtro top-400**: el ranking top-400 por mediana móvil de 20 sesiones de `Close × Volume` (`.shift(1)`) se calcula sobre todos los `daily.parquet` limpios **antes** de exigir `Close_{D+1}` válido, para que no se condicione la entrada en el universo de `D` con precios de `D+1`. Tras cruzar con `Close_{D-1} >= 5`, `beta`, `sig_d` y `Close_D`/`Close_{D+1}` válidos se pierden 6.007 filas de 768.400 (0,78%, incluida la última sesión `2024-05-31`, que no tiene `Close_{D+1}` por el corte estricto).
- **Semejantes causales mensuales en 2016–2017**: al igual que en `026`, en los primeros 7 meses naturales (septiembre 2016 a marzo 2017) no existen aún 150 sesiones previas en `SPY_CAL`, por lo que las 6 columnas nuevas del Bloque C quedan `NaN` en esos meses y pasan a `0,0` tras el rango transversal (sin tirar ninguna fila). En `2018-2024` la cobertura de `res1d_menos_sem` es del **98,94%** con mediana de 10 vecinos.
- **Libro escalonado real a 5 y 20 sesiones (`§5.6`)**: cada sesión válida OOS abre una manga nueva de `150.000 / H` euros (`75.000 / H` largos D10 + `75.000 / H` cortos D1) que expira exactamente tras `H` sesiones del calendario de `SPY`; el P&L diario se calcula en todas las sesiones de `SPY` (incluidas las medias sesiones intermedias, donde no se abre manga nueva pero sí se valoran las mangas vivas) con la `beta` causal del día anterior, y las órdenes neteadas cuentan cada acción cuya posición neta en euros cambia al cierre de la sesión. La evaluación de `2018-2024` empieza tras los `H` días iniciales de arranque en enero de 2018; en `2022-2024` el libro ya entra 100% cargado desde diciembre de 2021.
- **Cortes por tercil de liquidez e intradía/fuente (`§5.5`)**: al igual que en `res_011`, se muestran tanto el pago por apuesta (`lado × A_y_d1` sobre los deciles globales D10/D1 partidos por subgrupo) como el `D10 − D1` intra-subgrupo dentro de cada sesión.
- **Comprobación de mirar al futuro**: he revisado línea a línea `bitacora/contrastes/027_modelo_1sesion.py`. No hay fuga: todos los `daily.parquet` se cortan en `<= 2024-05-31` al leerse y se reindexan a `SPY` antes de cualquier `shift`, `rolling` o retorno futuro; ninguna variable `X` usa `Close_D`, `High_D`, `Low_D` ni `Volume_D` (solo `Open_D` en `gap_d`/`gap_res_d`); de `hora == 300` se excluyen `hueco_noche`, `y2_s60`, `yb_*`, `res_ayer` y `liq`; las 5 sesiones previas al año de prueba se embargan explícitamente con `assert`; y la puerta de calibración pasa con `t = −0,38`.
- **Registro**: añadida exactamente una fila nueva (n.º 11) en `bitacora/registro_pruebas.csv` (ninguna prueba anterior medía un modelo transversal a 1 sesión `MOC D → MOC D+1`).

**Lo que no se puede concluir de esto.**
- **Que haya una señal operable a 1 sesión ni a 5 ni a 20 sesiones con este modelo.** En `2022-2024` el bruto cubierto es de **+27,4 €/día** (`+1,83 pb`, `t = 0,96`, 0 comisiones) a cambio de **121,7 órdenes neteadas al día** (~80,5% de rotación diaria por lado) y una cola diaria muy por encima de la tolerancia del proyecto (`6,48%` de días `< −1.000 €`, `4` días `< −2.000 €`, peor día `−2.567 €`; en `2018-2021` el peor día llega a `−8.150 €` el `2020-03-06`). Además, `2024` (104 sesiones) sale **negativo** (`−0,0120 σ_d`, `−3,67 pb`, `t = −0,63`).
- **Que el efecto nocturno de `2022-2024` (`+0,0125 σ_d`, `t = 2,37`) salve el modelo o sea estable.** Aunque casi todo el pequeño positivo de `2022-2024` ocurre en la noche `Close_D → Open_{D+1}` (`+1,67 pb`, `t = 1,95`) y la sesión diurna `Open_{D+1} → Close_{D+1}` es ruido puro (`−0,0007 σ_d`, `t = −0,08`), sobre todo el OOS `2018-2024` incluso la noche cae a `+0,0059 σ_d` (`+0,79 pb`, `t = 1,92`) y la sesión diurna lo anula por completo (`−0,0064 σ_d`, `t = −1,02`). Además, es una lectura descriptiva *post-hoc* (no es el objetivo entrenado ni la medida preregistrada).
- **Que la caída de señal en `2018-2021` (`−0,0079 σ_d`, `t = −0,85`) sea independiente de cómo entraron las 5 variables de régimen.** En la importancia de LightGBM, las 5 variables escalares del Bloque D (`disp_d1`, `spy_ret_5d`, `spy_vol_20d`, `r_spy_1531`, `spy_ret_20d`) ocupan los puestos **1.º a 5.º** y concentran **33,1%** de la ganancia media (**39,8%** en 2024). Al ser constantes dentro de cada sesión y haber menos de 1.900 sesiones de entrenamiento, pueden facilitar particiones ruidosas por fechas concretas en interacción con las variables de acción; no obstante, las tres señales puras de valor relativo sin modelo del Paso 0 tampoco despegan a 1 sesión (`−res1d_menos_sem`: `+0,0093 σ_d, t 1,32` en `2022-2024`, `+0,0007 σ_d, t 0,15` en `2016-2024`), de modo que no se puede asumir que quitar el Bloque D produciría una ventaja de `+0,075 σ_d`.
- **Que los horizontes de 5 o 20 sesiones estén descartados para un modelo entrenado directamente a esos plazos.** La tabla 6 solo demuestra que las predicciones entrenadas para **1 sesión** no predicen nada a 5 (`+0,0006 σ_5`, `t = 0,04`; libro 1/5 `−4,8 €/día`) ni a 20 sesiones (`−0,0075 σ_20`, `t = −0,34`; libro 1/20 `−4,9 €/día`).
- **Que el tramo posterior a junio de 2025 diga otra cosa.** No se ha abierto ni consultado en ningún momento; sigue intacto.

**Coste**: **1,8 minutos** de servidor (`108,0 s` en una sola corrida completa de `027_modelo_1sesion.py`; sin usar `correr.py` ni abrir ficheros crudos de minutos).
