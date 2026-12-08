# res_011 — Modelos transversales intradía a 60 minutos: Paso 0 + Pruebas n.º 9 (Ridge) y n.º 10 (LightGBM)

> **Este informe NO lo ha escrito el motor.** Sustituye al flujo de `criba/correr.py` siguiendo al pie de la
> letra `bitacora/ENCARGO_IMPLEMENTADOR.md` (crítico, 2026-12-08). La tabla congelada se construyó con
> `bitacora/contrastes/026_construir_tabla_intradia_v2.py` (importando `tabla_ticker` de
> `bitacora/muestreos_sin_medir/misma_ventana_dias_previos.py` sin tocarlo) y se guardó en
> `bitacora/contrastes/026_tabla_intradia_v2.parquet` (3.047.228 filas, 543 acciones, 1.936 sesiones,
> 761,9 MB). El Paso 0 y los dos modelos se ejecutaron con `bitacora/contrastes/026_paso0_y_modelos.py`,
> usando `ols_agrupado`, `TRAMOS_MALOS` y `listón` de `criba/motor.py` sin modificarlo. **No hay puertas 1,
> 2 ni 3 de la criba.**
>
> El Paso 0 no sube el contador. Las pruebas **n.º 9 (Ridge, listón |t| 2,09)** y **n.º 10 (LightGBM, listón
> |t| 2,13)** quedan apuntadas en `bitacora/registro_pruebas.csv`. Lo que sigue hasta «Lectura del
> implementador» es la salida literal de `bitacora/contrastes/026_paso0_y_modelos.salida.md`.

**Veredicto según la regla de muerte escrita antes de correr (§5 del encargo): AMBOS MODELOS MUEREN por
magnitud insuficiente (< +0,0300 σ_h por apuesta en 2022-2024).**

- **Calibración (Paso 0.1)**: **PASA** (`t = −0,55`, dentro de `|t| < 2,00`).
- **Prueba n.º 9 — Ridge(`alpha=1000.0`)**: **MUERE**. En `2022-2024` paga **+0,0097 σ_h** (**+0,45 pb**
  brutos cubiertos; **+33,7 €/día** sobre 150.000 €/hora, 0 comisiones) con `t = 2,81` (supera el listón de
  2,09) y positivo en ambas fuentes (AV `+0,0135`, Polygon `+0,0092`), pero queda a menos de un tercio del
  umbral de `+0,0300 σ_h`.
- **Prueba n.º 10 — LightGBM**: **MUERE**. En `2022-2024` paga **+0,0113 σ_h** (**+0,36 pb** brutos
  cubiertos; **+27,0 €/día** sobre 150.000 €/hora, 0 comisiones) con `t = 3,83` (supera el listón de 2,13)
  y positivo en ambas fuentes (AV `+0,0150`, Polygon `+0,0102`), pero también queda casi tres veces por
  debajo de `+0,0300 σ_h`.

---

# 026 — Paso 0 (calibración y descriptivos) + Pruebas n.º 9 (Ridge) y n.º 10 (LightGBM)

- Tabla cargada: `/opt/lab/bitacora/contrastes/026_tabla_intradia_v2.parquet`
- Filas elegibles: **3,047,228** | Acciones: **543** | Sesiones: **1936** (2016-2021: 1330, 2022-2024: 606)
- Rango de fechas: `2016-09-21` a `2024-05-31`
- Mediana `sig_h`: 0.408% (1 sigma_h ≈ 40.8 pb)
- Fuente en 2022-2024: Polygon (`1`) = 763,541, Alpha Vantage (`0`) = 172,503

## Paso 0 — Calibración y diagnósticos descriptivos (no suben el contador)

### 0.1 Puerta de calibración (semilla 0, umbral de aborto |t| >= 2,00)

| prueba de calibración | n | sesiones | pago (sigma_h) | t agrupado por sesión | estado |
|---|---|---|---|---|---|
| signo aleatorio {-1, +1} × A_y_s60 (puerta obligatoria) | 3,047,228 | 1936 | -0.00029 | -0.55 | **PASA** |
| cartera D10 − D1 con orden aleatorio (complementario) | 9,639 sh | 1936 | +0.00101 | 0.87 | descriptivo |

### 0.2 Descriptivo A — Regla de la idea 014 (`|z| > 1.5` y `vrel > 2.0`, pago `-sign(z)*y_s60` menos media de sesión-hora)

| corte | eventos | sesiones | pago (sigma_h) | t agrupado por sesión |
|---|---|---|---|---|
| todo 2016-2024 | 100977 | 1932 | +0.0150 | 2.31 |
| 2016-2021 (total) | 73654 | 1329 | +0.0233 | 3.20 |
| 2016-2021 · AV (fuente=0) | 72853 | 1329 | +0.0234 | 3.18 |
| 2016-2021 · Polygon (fuente=1) | 801 | 130 | +0.0156 | 0.30 |
| **2022-2024 (total)** | 27323 | 603 | -0.0075 | -0.55 |
| 2022-2024 · AV (fuente=0) | 4478 | 528 | +0.0316 | 1.12 |
| 2022-2024 · Polygon (fuente=1) | 22845 | 602 | -0.0152 | -1.06 |

### 0.3 Descriptivo B — Corte B de la 015 (`mv_1 + mv_2_5`) y corte de semejantes (`-z_menos_sem`)

### Corte B de la 015: `mv_1 + mv_2_5` tal cual (D10 largo − D1 corto)

| corte | sesiones-hora | sesiones | pago D10-D1 (sigma_h) | t | apuestas (D10+D1) | pago por apuesta A_y_s60 | t apuesta |
|---|---|---|---|---|---|---|---|
| todo 2016-2024 | 9593 | 1936 | +0.0082 | 3.66 | 580625 | +0.0079 | 3.52 |
| 2016-2021 | 6581 | 1330 | +0.0091 | 3.50 | 400571 | +0.0088 | 3.36 |
| 2016-2021 · AV (fuente=0) | 6581 | 1330 | +0.0091 | 3.47 | 395170 | +0.0087 | 3.33 |
| 2016-2021 · Polygon (fuente=1) | 665 | 146 | -0.0104 | -0.63 | 5401 | +0.0136 | 0.88 |
| **2022-2024** | 3012 | 606 | +0.0062 | 1.44 | 180054 | +0.0060 | 1.38 |
| 2022-2024 · AV (fuente=0) | 2455 | 556 | +0.0020 | 0.27 | 32144 | -0.0001 | -0.02 |
| 2022-2024 · Polygon (fuente=1) | 3011 | 606 | +0.0078 | 1.69 | 147910 | +0.0073 | 1.62 |

### Corte B de la 015: `mv_1 + mv_2_5` neutralizado vs `beta` en cada sesión-hora

| corte | sesiones-hora | sesiones | pago D10-D1 (sigma_h) | t | apuestas (D10+D1) | pago por apuesta A_y_s60 | t apuesta |
|---|---|---|---|---|---|---|---|
| todo 2016-2024 | 9593 | 1936 | +0.0082 | 4.27 | 580625 | +0.0080 | 4.16 |
| 2016-2021 | 6581 | 1330 | +0.0102 | 4.53 | 400571 | +0.0100 | 4.45 |
| 2016-2021 · AV (fuente=0) | 6581 | 1330 | +0.0103 | 4.53 | 395204 | +0.0100 | 4.45 |
| 2016-2021 · Polygon (fuente=1) | 668 | 146 | -0.0038 | -0.23 | 5367 | +0.0101 | 0.63 |
| **2022-2024** | 3012 | 606 | +0.0037 | 1.04 | 180054 | +0.0035 | 0.96 |
| 2022-2024 · AV (fuente=0) | 2458 | 556 | +0.0019 | 0.27 | 32538 | +0.0006 | 0.10 |
| 2022-2024 · Polygon (fuente=1) | 3011 | 606 | +0.0052 | 1.35 | 147516 | +0.0041 | 1.08 |

### Corte de semejantes: `-z_menos_sem` (comprar rezagada vs 10 semejantes, vender adelantada)

| corte | sesiones-hora | sesiones | pago D10-D1 (sigma_h) | t | apuestas (D10+D1) | pago por apuesta A_y_s60 | t apuesta |
|---|---|---|---|---|---|---|---|
| todo 2016-2024 | 8881 | 1784 | +0.0131 | 6.77 | 554779 | +0.0129 | 6.60 |
| 2016-2021 | 5860 | 1178 | +0.0146 | 5.88 | 369975 | +0.0143 | 5.73 |
| 2016-2021 · AV (fuente=0) | 5860 | 1178 | +0.0146 | 5.85 | 366686 | +0.0143 | 5.69 |
| 2016-2021 · Polygon (fuente=1) | 616 | 146 | +0.0124 | 0.54 | 3289 | +0.0152 | 0.80 |
| **2022-2024** | 3021 | 606 | +0.0103 | 3.37 | 184804 | +0.0100 | 3.29 |
| 2022-2024 · AV (fuente=0) | 2498 | 555 | +0.0226 | 2.92 | 33355 | +0.0257 | 4.18 |
| 2022-2024 · Polygon (fuente=1) | 3018 | 605 | +0.0074 | 2.20 | 151449 | +0.0065 | 1.98 |

---

## Entrenamiento walk-forward anual expansivo (30 variables en rango [-0,5, +0,5], embargo 5 sesiones)

| año prueba | inicio train | fin train (tras embargo) | 5 sesiones embargadas | filas train | filas test | tiempo Ridge | tiempo LGBM |
|---|---|---|---|---|---|---|---|
| 2018 | 2016-09-21 | 2017-12-21 | 2017-12-22..2017-12-29 | 490,196 | 402,086 | 0.14s | 6.2s |
| 2019 | 2016-09-21 | 2018-12-21 | 2018-12-24..2018-12-31 | 891,401 | 408,872 | 0.18s | 9.4s |
| 2020 | 2016-09-21 | 2019-12-23 | 2019-12-24..2019-12-31 | 1,301,781 | 416,273 | 0.27s | 11.8s |
| 2021 | 2016-09-21 | 2020-12-23 | 2020-12-24..2020-12-31 | 1,718,023 | 386,919 | 0.37s | 14.1s |
| 2022 | 2016-09-21 | 2021-12-23 | 2021-12-27..2021-12-31 | 2,104,036 | 372,583 | 0.44s | 15.9s |
| 2023 | 2016-09-21 | 2022-12-22 | 2022-12-23..2022-12-30 | 2,476,709 | 398,585 | 0.52s | 17.8s |
| 2024 | 2016-09-21 | 2023-12-21 | 2023-12-22..2023-12-29 | 2,874,816 | 164,876 | 0.55s | 19.4s |

---

## Prueba n.º 9 — Ridge(alpha=1000.0) (listón |t| = 2.09; motor.listón(9) = 2.10)

### 1. Pago D10 − D1 en sigmas y retorno bruto en pb por apuesta (ida y vuelta, sin comisiones)

| tramo | sesiones-hora | sesiones | pago (sigma_h) | t (sesión) | bruto cubierto (pb) | t pb cub. | bruto L/S sin SPY (pb) | t pb L/S |
|---|---|---|---|---|---|---|---|---|
| **2022-2024 (lectura principal)** | 3021 | 606 | +0.0097 | 2.81 | +0.45 | 2.88 | +0.46 | 2.49 |
| 2018-2021 | 5016 | 1008 | +0.0080 | 2.45 | +0.43 | 2.43 | +0.58 | 2.97 |
| 2018-2024 (todo OOS) | 8037 | 1614 | +0.0087 | 3.57 | +0.44 | 3.49 | +0.53 | 3.81 |
| tramos malos (2018-2024) | 1768 | 355 | +0.0103 | 1.71 | +0.95 | 2.61 | +1.54 | 3.64 |
| resto (2018-2024) | 6269 | 1259 | +0.0082 | 3.15 | +0.29 | 2.37 | +0.25 | 1.87 |
| año 2018 | 1248 | 251 | +0.0086 | 1.06 | +0.22 | 0.65 | +0.64 | 1.50 |
| año 2019 | 1252 | 252 | +0.0161 | 2.83 | +0.41 | 1.89 | +0.33 | 1.38 |
| año 2020 | 1261 | 253 | +0.0054 | 0.86 | +0.86 | 1.78 | +1.20 | 2.47 |
| año 2021 | 1255 | 252 | +0.0021 | 0.35 | +0.25 | 0.73 | +0.15 | 0.40 |
| año 2022 | 1252 | 251 | +0.0126 | 2.28 | +0.66 | 2.41 | +0.74 | 2.18 |
| año 2023 | 1244 | 250 | +0.0087 | 1.64 | +0.45 | 1.93 | +0.48 | 1.92 |
| año 2024 | 525 | 105 | +0.0051 | 0.65 | -0.03 | -0.12 | -0.27 | -0.83 |

### 2. Curva diaria en euros brutos (150.000 €/hora = 75.000 € largos D10 + 75.000 € cortos D1, 0 comisiones)

| tramo y cobertura | sesiones | media €/día | sd €/día | Sharpe anual | días < -1.000 € | días < -2.000 € | peor día (€ y fecha) |
|---|---|---|---|---|---|---|---|
| 2022-2024 · cubierto beta×SPY | 606 | +33.7 | 288.5 | +1.86 | 1 (0.17%) | 0 (0.00%) | -1094 € (2022-04-26) |
| 2022-2024 · sin SPY (L/S puro) | 606 | +34.3 | 339.5 | +1.60 | 1 (0.17%) | 0 (0.00%) | -1145 € (2022-04-28) |
| 2018-2021 · cubierto beta×SPY | 1008 | +32.3 | 422.8 | +1.21 | 12 (1.19%) | 0 (0.00%) | -1625 € (2018-12-21) |
| 2018-2021 · sin SPY (L/S puro) | 1008 | +43.3 | 463.3 | +1.48 | 10 (0.99%) | 1 (0.10%) | -2698 € (2020-03-25) |
| 2018-2024 · cubierto beta×SPY | 1614 | +32.9 | 377.9 | +1.38 | 13 (0.81%) | 0 (0.00%) | -1625 € (2018-12-21) |
| 2018-2024 · sin SPY (L/S puro) | 1614 | +39.9 | 421.0 | +1.51 | 11 (0.68%) | 1 (0.06%) | -2698 € (2020-03-25) |

### 3. Hechos de ejecución

| periodo | órdenes/día sin netear (media / mediana) | tamaño medio sin netear | órdenes/día neteadas (media / mediana) | reducción por neteo | tamaño medio neto |
|---|---|---|---|---|---|
| 2022-2024 | 617.8 / 622 | 2421 € | 530.6 / 533 | 14.1% | 2493 € |
| 2018-2024 | 632.0 / 636 | 2364 € | 534.8 / 540 | 15.4% | 2426 € |

#### Latencia (+1 min, entrada en H+2) y salidas a 15 y 30 min

| horizonte / entrada | 2022-2024 sigma_h (t) | 2022-2024 pb cub. | 2018-2024 sigma_h (t) | 2018-2024 pb cub. |
|---|---|---|---|---|
| entrada H+1, salida 60 min (base) | +0.0097 (2.81) | +0.45 pb | +0.0087 (3.57) | +0.44 pb |
| entrada H+2 (+1 min latencia), salida 60 min | +0.0088 (2.54) | +0.41 pb | +0.0078 (3.20) | +0.44 pb |
| entrada H+1, salida 15 min | +0.0005 (0.25) | +0.05 pb | +0.0027 (2.18) | +0.14 pb |
| entrada H+1, salida 30 min | +0.0044 (1.76) | +0.22 pb | +0.0052 (3.03) | +0.29 pb |

#### Desglose en 2022-2024 por fuente de minutos (AV vs Polygon)

| fuente (2022-2024) | apuestas D10+D1 | sesiones | pago apuesta A_y_s60 (t) | pb cubierto | sesiones-hora D10∩f−D1∩f | pago D10−D1 mismo sh (t) |
|---|---|---|---|---|---|---|
| Alpha Vantage (fuente=0) | 33732 | 598 | +0.0135 (2.42) | +0.37 pb | 2478 | +0.0175 (2.58) |
| Polygon (fuente=1) | 153472 | 605 | +0.0092 (2.47) | +0.48 pb | 3016 | +0.0093 (2.46) |

#### Desglose en 2022-2024 por tercil de liquidez `liq` (dentro de cada sesión-hora)

| tercil de liquidez (2022-2024) | apuestas D10+D1 | pago apuesta A_y_s60 (t) | pb cubierto | pago D10−D1 dentro tercil (t) |
|---|---|---|---|---|
| Bajo (tercil 1) | 62297 | +0.0087 (1.76) | +0.33 pb | +0.0066 (1.28) |
| Medio (tercil 2) | 60934 | +0.0083 (1.83) | +0.54 pb | +0.0081 (1.72) |
| Alto (tercil 3) | 63973 | +0.0128 (2.72) | +0.53 pb | +0.0135 (2.74) |

#### Desglose por hora de decisión (NY)

| hora | 2022-2024 sigma_h (t) | 2022-2024 pb cub. | 2018-2024 sigma_h (t) | 2018-2024 pb cub. |
|---|---|---|---|---|
| 10:30 | +0.0144 (2.67) | +1.20 pb | +0.0115 (3.07) | +1.08 pb |
| 11:30 | +0.0061 (0.85) | +0.23 pb | +0.0013 (0.25) | -0.18 pb |
| 12:30 | +0.0041 (0.53) | +0.09 pb | -0.0013 (-0.25) | +0.15 pb |
| 13:30 | +0.0107 (1.16) | +0.20 pb | +0.0133 (2.04) | +0.34 pb |
| 14:30 | +0.0131 (1.43) | +0.53 pb | +0.0185 (3.14) | +0.81 pb |

#### Tabla de los 10 deciles (media de A_y_s60 en sigmas y pb residual centrado, t agrupado por sesión)

| decil | 2022-2024 A_y_s60 (t) | 2022-2024 pb | 2018-2024 A_y_s60 (t) | 2018-2024 pb |
|---|---|---|---|---|
| D1 | -0.0074 (-1.83) | -0.41 pb | -0.0070 (-2.48) | -0.46 pb |
| D2 | -0.0108 (-3.19) | -0.50 pb | -0.0067 (-3.02) | -0.24 pb |
| D3 | -0.0035 (-1.20) | -0.21 pb | -0.0048 (-2.45) | -0.24 pb |
| D4 | -0.0016 (-0.56) | -0.04 pb | -0.0017 (-0.92) | -0.03 pb |
| D5 | +0.0037 (1.40) | +0.13 pb | +0.0005 (0.30) | +0.00 pb |
| D6 | -0.0018 (-0.64) | +0.02 pb | +0.0005 (0.29) | +0.00 pb |
| D7 | +0.0021 (0.75) | +0.19 pb | +0.0032 (1.87) | +0.21 pb |
| D8 | +0.0016 (0.55) | +0.11 pb | +0.0014 (0.73) | +0.12 pb |
| D9 | +0.0063 (1.91) | +0.23 pb | +0.0046 (2.07) | +0.22 pb |
| D10 | +0.0120 (2.90) | +0.49 pb | +0.0103 (3.64) | +0.42 pb |

#### Importancia top-10 de variables (media walk-forward 2018-2024)

| # | variable | coef. medio | coef. |medio| | sd entre años | coef. 2024 |
|---|---|---|---|---|---|
| 1 | `z_sem` | +0.02104 | 0.02104 | 0.00563 | +0.01732 |
| 2 | `pos_rango_dia` | +0.01677 | 0.01677 | 0.00422 | +0.01769 |
| 3 | `rango_ventana` | -0.01426 | 0.01426 | 0.01060 | -0.00175 |
| 4 | `dist_vwap` | -0.01422 | 0.01422 | 0.00847 | -0.02473 |
| 5 | `mv_1` | +0.01359 | 0.01359 | 0.00369 | +0.01208 |
| 6 | `vol_realizada_15_60` | -0.01340 | 0.01340 | 0.00321 | -0.01008 |
| 7 | `acel` | +0.01272 | 0.01272 | 0.00464 | +0.00624 |
| 8 | `z30` | -0.01132 | 0.01132 | 0.00314 | -0.00821 |
| 9 | `sig_h` | -0.01121 | 0.01121 | 0.00743 | -0.00185 |
| 10 | `mv_2_5` | +0.01094 | 0.01094 | 0.00243 | +0.00748 |

### Veredicto de Prueba n.º 9 — Ridge(alpha=1000.0) (regla de muerte §5)

| condición de muerte (2022-2024) | resultado | ¿muere por esta? |
|---|---|---|
| pago D10 − D1 < +0,0300 sigma_h | +0.0097 sigma_h (+0.45 pb) | **SÍ** |
| t agrupado por sesión < 2.09 | t = 2.81 | no |
| pago <= 0 en AV o en Polygon | AV +0.0135 (t 2.42); Polygon +0.0092 (t 2.47) | no |

**Veredicto final Prueba n.º 9 — Ridge(alpha=1000.0):** **MUERE**

---

## Prueba n.º 10 — LightGBM (listón |t| = 2.13; motor.listón(10) = 2.15)

### 1. Pago D10 − D1 en sigmas y retorno bruto en pb por apuesta (ida y vuelta, sin comisiones)

| tramo | sesiones-hora | sesiones | pago (sigma_h) | t (sesión) | bruto cubierto (pb) | t pb cub. | bruto L/S sin SPY (pb) | t pb L/S |
|---|---|---|---|---|---|---|---|---|
| **2022-2024 (lectura principal)** | 3021 | 606 | +0.0113 | 3.83 | +0.36 | 2.77 | +0.36 | 2.63 |
| 2018-2021 | 5016 | 1008 | +0.0154 | 6.48 | +0.66 | 5.78 | +0.72 | 5.99 |
| 2018-2024 (todo OOS) | 8037 | 1614 | +0.0138 | 7.48 | +0.55 | 6.34 | +0.58 | 6.41 |
| tramos malos (2018-2024) | 1768 | 355 | +0.0212 | 5.07 | +1.06 | 4.55 | +1.25 | 4.94 |
| resto (2018-2024) | 6269 | 1259 | +0.0118 | 5.72 | +0.41 | 4.54 | +0.40 | 4.31 |
| año 2018 | 1248 | 251 | +0.0194 | 3.79 | +0.65 | 3.30 | +0.71 | 3.07 |
| año 2019 | 1252 | 252 | +0.0194 | 4.06 | +0.56 | 3.29 | +0.58 | 3.27 |
| año 2020 | 1261 | 253 | +0.0196 | 4.16 | +1.28 | 4.09 | +1.32 | 4.26 |
| año 2021 | 1255 | 252 | +0.0032 | 0.73 | +0.16 | 0.80 | +0.25 | 1.16 |
| año 2022 | 1252 | 251 | +0.0161 | 3.51 | +0.55 | 2.64 | +0.65 | 2.85 |
| año 2023 | 1244 | 250 | +0.0099 | 2.06 | +0.42 | 2.00 | +0.46 | 2.14 |
| año 2024 | 525 | 105 | +0.0032 | 0.51 | -0.24 | -0.97 | -0.56 | -2.17 |

### 2. Curva diaria en euros brutos (150.000 €/hora = 75.000 € largos D10 + 75.000 € cortos D1, 0 comisiones)

| tramo y cobertura | sesiones | media €/día | sd €/día | Sharpe anual | días < -1.000 € | días < -2.000 € | peor día (€ y fecha) |
|---|---|---|---|---|---|---|---|
| 2022-2024 · cubierto beta×SPY | 606 | +27.0 | 239.4 | +1.79 | 0 (0.00%) | 0 (0.00%) | -833 € (2022-04-26) |
| 2022-2024 · sin SPY (L/S puro) | 606 | +27.1 | 254.0 | +1.69 | 0 (0.00%) | 0 (0.00%) | -717 € (2022-04-26) |
| 2018-2021 · cubierto beta×SPY | 1008 | +49.4 | 271.4 | +2.89 | 1 (0.10%) | 0 (0.00%) | -1162 € (2020-03-10) |
| 2018-2021 · sin SPY (L/S puro) | 1008 | +53.5 | 283.8 | +2.99 | 0 (0.00%) | 0 (0.00%) | -968 € (2020-03-25) |
| 2018-2024 · cubierto beta×SPY | 1614 | +41.0 | 260.0 | +2.50 | 1 (0.06%) | 0 (0.00%) | -1162 € (2020-03-10) |
| 2018-2024 · sin SPY (L/S puro) | 1614 | +43.6 | 273.2 | +2.53 | 0 (0.00%) | 0 (0.00%) | -968 € (2020-03-25) |

### 3. Hechos de ejecución

| periodo | órdenes/día sin netear (media / mediana) | tamaño medio sin netear | órdenes/día neteadas (media / mediana) | reducción por neteo | tamaño medio neto |
|---|---|---|---|---|---|
| 2022-2024 | 617.8 / 622 | 2421 € | 507.5 / 510 | 17.9% | 2530 € |
| 2018-2024 | 632.0 / 636 | 2364 € | 522.7 / 525 | 17.3% | 2454 € |

#### Latencia (+1 min, entrada en H+2) y salidas a 15 y 30 min

| horizonte / entrada | 2022-2024 sigma_h (t) | 2022-2024 pb cub. | 2018-2024 sigma_h (t) | 2018-2024 pb cub. |
|---|---|---|---|---|
| entrada H+1, salida 60 min (base) | +0.0113 (3.83) | +0.36 pb | +0.0138 (7.48) | +0.55 pb |
| entrada H+2 (+1 min latencia), salida 60 min | +0.0096 (3.23) | +0.29 pb | +0.0124 (6.66) | +0.49 pb |
| entrada H+1, salida 15 min | +0.0034 (2.03) | +0.18 pb | +0.0057 (5.51) | +0.24 pb |
| entrada H+1, salida 30 min | +0.0066 (3.01) | +0.30 pb | +0.0086 (6.16) | +0.37 pb |

#### Desglose en 2022-2024 por fuente de minutos (AV vs Polygon)

| fuente (2022-2024) | apuestas D10+D1 | sesiones | pago apuesta A_y_s60 (t) | pb cubierto | sesiones-hora D10∩f−D1∩f | pago D10−D1 mismo sh (t) |
|---|---|---|---|---|---|---|
| Alpha Vantage (fuente=0) | 33302 | 601 | +0.0150 (2.45) | +0.40 pb | 2516 | +0.0071 (0.98) |
| Polygon (fuente=1) | 153902 | 606 | +0.0102 (3.17) | +0.35 pb | 3018 | +0.0108 (3.33) |

#### Desglose en 2022-2024 por tercil de liquidez `liq` (dentro de cada sesión-hora)

| tercil de liquidez (2022-2024) | apuestas D10+D1 | pago apuesta A_y_s60 (t) | pb cubierto | pago D10−D1 dentro tercil (t) |
|---|---|---|---|---|
| Bajo (tercil 1) | 60400 | +0.0183 (3.86) | +0.59 pb | +0.0190 (3.87) |
| Medio (tercil 2) | 59504 | +0.0056 (1.21) | +0.30 pb | +0.0067 (1.36) |
| Alto (tercil 3) | 67300 | +0.0092 (2.03) | +0.19 pb | +0.0097 (2.12) |

#### Desglose por hora de decisión (NY)

| hora | 2022-2024 sigma_h (t) | 2022-2024 pb cub. | 2018-2024 sigma_h (t) | 2018-2024 pb cub. |
|---|---|---|---|---|
| 10:30 | +0.0111 (2.47) | +0.83 pb | +0.0086 (2.84) | +0.68 pb |
| 11:30 | +0.0026 (0.41) | -0.00 pb | +0.0104 (2.69) | +0.45 pb |
| 12:30 | +0.0091 (1.39) | +0.32 pb | +0.0085 (2.07) | +0.36 pb |
| 13:30 | +0.0262 (3.30) | +0.70 pb | +0.0189 (3.72) | +0.49 pb |
| 14:30 | +0.0074 (0.93) | -0.04 pb | +0.0228 (4.66) | +0.76 pb |

#### Tabla de los 10 deciles (media de A_y_s60 en sigmas y pb residual centrado, t agrupado por sesión)

| decil | 2022-2024 A_y_s60 (t) | 2022-2024 pb | 2018-2024 A_y_s60 (t) | 2018-2024 pb |
|---|---|---|---|---|
| D1 | -0.0117 (-3.00) | -0.33 pb | -0.0111 (-4.38) | -0.37 pb |
| D2 | -0.0084 (-2.67) | -0.34 pb | -0.0056 (-2.93) | -0.26 pb |
| D3 | +0.0001 (0.03) | -0.02 pb | -0.0038 (-2.13) | -0.22 pb |
| D4 | -0.0018 (-0.67) | -0.21 pb | -0.0040 (-2.40) | -0.28 pb |
| D5 | -0.0045 (-1.68) | -0.16 pb | -0.0039 (-2.26) | -0.10 pb |
| D6 | +0.0025 (0.94) | -0.04 pb | -0.0002 (-0.13) | -0.12 pb |
| D7 | +0.0071 (2.77) | +0.28 pb | +0.0044 (2.66) | +0.17 pb |
| D8 | +0.0013 (0.46) | +0.10 pb | +0.0019 (1.10) | +0.14 pb |
| D9 | +0.0047 (1.51) | +0.33 pb | +0.0062 (3.25) | +0.31 pb |
| D10 | +0.0109 (2.87) | +0.40 pb | +0.0166 (7.07) | +0.73 pb |

#### Importancia top-10 de variables (media walk-forward 2018-2024)

| # | variable | ganancia media (%) | splits medios (%) | ganancia 2024 (%) |
|---|---|---|---|---|
| 1 | `rango_ventana` | 5.85% | 5.48% | 5.65% |
| 2 | `vrel` | 5.29% | 4.93% | 5.45% |
| 3 | `z_desde_apertura` | 5.02% | 4.92% | 4.74% |
| 4 | `dist_vwap` | 4.86% | 4.67% | 4.91% |
| 5 | `sig_h` | 4.71% | 4.68% | 4.31% |
| 6 | `z5` | 3.94% | 4.03% | 4.09% |
| 7 | `acel` | 3.89% | 3.90% | 3.72% |
| 8 | `z` | 3.84% | 3.69% | 3.62% |
| 9 | `z30` | 3.81% | 3.81% | 3.68% |
| 10 | `vrel_5m` | 3.64% | 3.68% | 3.93% |

### Veredicto de Prueba n.º 10 — LightGBM (regla de muerte §5)

| condición de muerte (2022-2024) | resultado | ¿muere por esta? |
|---|---|---|
| pago D10 − D1 < +0,0300 sigma_h | +0.0113 sigma_h (+0.36 pb) | **SÍ** |
| t agrupado por sesión < 2.13 | t = 3.83 | no |
| pago <= 0 en AV o en Polygon | AV +0.0150 (t 2.45); Polygon +0.0102 (t 3.17) | no |

**Veredicto final Prueba n.º 10 — LightGBM:** **MUERE**

---

Correlación OOS (2018-2024) entre predicciones Ridge y LightGBM: **+0.469**
Tiempo total de Paso 0 + Pruebas 9 y 10: **165.2 s**

---

## Lectura del implementador

**Qué ha pasado, en una frase.**
Los dos modelos multivariantes encuentran dirección real y estadísticamente significativa incluso en 2022-2024 y en las dos fuentes de minutos (Ridge `t = 2,81`, LightGBM `t = 3,83`, con el cruce de 10 semejantes y la periodicidad inter-día ayudando de verdad), pero el pago bruto por ida y vuelta es tan pequeño (+0,36 a +0,45 pb, ~27 a 34 €/día brutos con más de 500 órdenes neteadas al día) que **ambos mueren** por quedar casi tres veces por debajo del mínimo de +0,030 σ_h fijado antes de correr.

**Lo que he tenido que decidir yo.**
- **Escala intradía en los dos ajustes de `contrastes/023`**: al ajustar los cierres diarios de `AAPL` (< 2020-08-31, precios / 4 y volumen × 4) y `KDP` (< 2018-07-10, precios × (1 − 103,75/123,66)), he aplicado el mismo factor a sus ficheros de minutos anteriores a esas fechas dentro del cargador `minutos_seguros`. Así `hueco_noche` y `vrel` no saltan un +139% en `AAPL` ni un +183% en `KDP`, mientras cualquier retorno intradía (`z`, `y_*`, `yb_*`, `mv_*`, `bvc_*`) permanece idéntico bit a bit porque son cocientes dentro del mismo día.
- **Saltos reales intradía**: siguiendo la limpieza explícita de `contrastes/023` (excluir `TIE` y `BMC`, mantener saltos reales como `PCG`), no he descartado filas con `|r_ventana| > 25%` (como sí hacía la idea 014). He auditado los 10 mayores retornos de 60 minutos de la tabla: todos corresponden a hechos reales (ofertas de compra sobre `NXPI`/`QCOM`, desplome COVID de marzo de 2020, `FITB` en marzo de 2023, informe corto sobre `GL` en abril de 2024).
- **Conjunto candidato de los 10 semejantes mensuales**: al inicio de cada mes natural `M`, se exige ≥ 150 sesiones válidas de residuo diario en las 250 sesiones anteriores a `M` (todas estrictamente `< M`) y se buscan los 10 vecinos de mayor correlación de Pearson entre las acciones que estaban en el top-400 en la última sesión de `M−1`. Eso garantiza una mediana de 9 vecinos presentes en cada sesión-hora de 2018-2024 (cobertura del 98,70%). En los primeros 8 meses del histórico (septiembre 2016 a abril 2017) no hay aún 150 sesiones previas y las tres columnas de semejantes quedan `NaN` (imputadas a `0,0` al normalizar).
- **Normalización de las 30 variables en `[-0,5, +0,5]`**: dentro de cada `(sesion, hora)`, he usado `(rank_medio - 0,5) / n - 0,5` y luego `NaN -> 0,0`. Está acotada estrictamente en `[-0,5, +0,5]`, tiene media exacta `0,0` en cada sesión-hora y no usa nada de otras sesiones ni etiquetas.
- **Puerta de calibración**: he aplicado el signo aleatorio `{-1, +1}` con `default_rng(0)` multiplicado por `A_y_s60` (`y_s60` menos su media de sesión-hora), porque restar la media de sesión-hora *después* de multiplicar sobre todas las filas anularía la suma a cero por identidad. Como contraste adicional he medido también D10 − D1 con orden aleatorio (`t = 0,87`).
- **Retornos brutos en pb y curva en euros**: para las salidas de 60 minutos uso retornos simples exactos `expm1(yb_s60 * sig_h)` para el L/S sin SPY y `expm1(yb_s60 * sig_h) - beta * expm1(rs_s60)` para el cubierto (guardando `rs_s60` de SPY en la tabla para no dividir por `beta`). Para 15 min, 30 min y entrada en `H+2` uso `y * sig_h * 1e4`. Cero comisiones restadas.
- **Neteo de órdenes entre horas consecutivas**: como la salida de la hora `H` (`H+61`) coincide exactamente con la apertura de la hora `H+60` (`(H+60)+1`), cuando una acción sigue en el mismo extremo (D10→D10 o D1→D1) cuenta como **0 órdenes** (se mantiene la posición); si invierte signo (D10↔D1) cuenta como **1 orden neta** de doble tamaño; si entra o sale, 1 orden.
- **Desglose por fuente y por tercil de liquidez**: se muestran las dos lecturas: (a) las apuestas de los deciles globales D10 y D1 partidas por `fuente` (o por tercil de `liq`) usando `lado × A_y_s60` —que no pierde los días de 2024 con pocas acciones AV—, y (b) el D10 − D1 restringido a los miembros de esa fuente dentro de cada sesión-hora. En la regla de muerte se comprueba la fuente sobre el pago por apuesta, y en ambos modelos tanto AV como Polygon salen positivos bajo ambas definiciones.
- **Mirar al futuro**: he revisado línea a línea `misma_ventana_dias_previos.py`, `026_construir_tabla_intradia_v2.py` y `026_paso0_y_modelos.py`. No he encontrado fuga: todos los ficheros diarios y de minutos se cortan en `2024-05-31` antes de leerse; beta, liquidez, sigmas, volúmenes normales, `mv_*`, `bvc_*` y correlaciones de semejantes usan únicamente datos anteriores a `D` (o al mes `M`); el rango transversal solo usa las variables conocidas antes de `H`; el walk-forward entrena en años `< Y` con embargo explícito de las últimas 5 sesiones de `Y−1`.
- **Registro**: pruebas 9 y 10 nuevas en `registro_pruebas.csv` (ninguna fila previa medía un modelo multivariante transversal intradía de 30 variables).

**Lo que no se puede concluir de esto.**
- **Que el efecto baste para operar o acercarse a +300 €/día.** Con 150.000 €/hora y **cero comisiones**, Ridge hace +33,7 €/día (+0,45 pb por ida y vuelta) y LightGBM +27,0 €/día (+0,36 pb), a cambio de **531 y 508 órdenes neteadas al día** de ~2.500 € cada una. Incluso en bruto (antes de horquilla, deslizamiento o comisiones), falta casi un factor de 10 para llegar al objetivo.
- **Que el poco bruto que queda en 2022-2024 siga vivo en 2024.** En las 105 sesiones de 2024 (enero a mayo), ambos modelos se aplanan en sigmas (Ridge `+0,0051 σ_h, t 0,65`; LightGBM `+0,0032 σ_h, t 0,51`) y pasan a **negativo en puntos básicos brutos** (Ridge `−0,03 pb` cubierto / `−0,27 pb` L/S; LightGBM `−0,24 pb` cubierto / `−0,56 pb` L/S, `t −2,17`). En LightGBM la caída por años es casi monótona: `+0,0194` (2018), `+0,0194` (2019), `+0,0196` (2020), `+0,0032` (2021), `+0,0161` (2022), `+0,0099` (2023), `+0,0032` (2024).
- **Que la ventaja de LightGBM viva en las acciones más líquidas.** En 2022-2024, el tercil menos líquido (tercil 1 de los 400) paga `+0,0183 σ_h` (+0,59 pb, `t 3,86`), mientras el más líquido (tercil 3) paga solo `+0,0092 σ_h` (+0,19 pb, `t 2,03`). Ridge reparte de forma más uniforme (`+0,33` / `+0,54` / `+0,53 pb`), aunque con mucha menos potencia estadística.
- **Que el corte B de la idea 015 (`mv_1 + mv_2_5`) funcione solo en 2022-2024.** Aunque `mv_1` y `mv_2_5` sí entran en el top-10 de Ridge, como señal aislada en 2022-2024 no alcanza significación (`+0,0062 σ_h, t 1,44`; neutralizada frente a beta `+0,0037 σ_h, t 1,04`). En cambio, la reversión relativa frente a los 10 semejantes (`-z_menos_sem`) sí explica por sí sola casi todo el pago de Ridge (`+0,0103 σ_h, t 3,37` en 2022-2024, positiva en AV y Polygon), y es una señal de **~0,4 pb brutos** que ya está muy cerca del ruido de ejecución.
- **Que el tramo posterior a junio de 2025 diga otra cosa.** No se ha tocado en absoluto; queda intacto.

**Coste**: ~24,8 minutos de servidor (~22,0 minutos para construir y guardar `026_tabla_intradia_v2.parquet` con 7 procesos sobre 574 acciones, + 2,8 minutos para el Paso 0 y el entrenamiento/evaluación walk-forward de Ridge y LightGBM; más ~1,3 minutos de la prueba de humo previa con 15 acciones). No se ha usado `correr.py`.
