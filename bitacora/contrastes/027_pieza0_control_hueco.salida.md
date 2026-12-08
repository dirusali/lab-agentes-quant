# 027 — Sección 0: Auditoría y corrección del bug de `hueco_noche` + control de `res_011`

## 1. Diagnóstico del bug de `hueco_noche` en `026_tabla_intradia_v2.parquet`

- Filas totales: **3,047,228** (543 tickers)
- ANTES de corregir: `|hueco_noche| > 0,25` en **251,674** filas (**8.26%** del total; **53,684** filas = **5.74%** en 2022-2024), afectando a **113** tickers; rango `[-3.978, +4.046]`.
- DESPUÉS de corregir con `log(Open_daily / Close_daily.shift(1))` (3.6s): `|hueco_noche| > 0,25` en **222** filas (**0.0073%** del total; **89** filas = **0.0095%** en 2022-2024); rango `[-0.647, +0.358]`, NaN = 0.
- Sobreescrito `hueco_noche` limpio en `/opt/lab/bitacora/contrastes/026_tabla_intradia_v2.parquet`.

## 2. Control sobre top-400 (`026_tabla_intradia_v2.parquet`) tras corregir `hueco_noche`

| modelo (top-400) | 2022-2024 σ_h (t) | 2022-2024 pb cub. (t) | 2022-2024 €/día | 2018-2024 σ_h (t) | 2018-2024 pb cub. | 2022 / 2023 / 2024 (pb) |
|---|---|---|---|---|---|---|
| `res_011` original (CON fuga `hueco_noche`, LGBM n=300) | +0.0113 (3.83) | +0.36 (2.77) | +27.0 | +0.0138 (7.48) | +0.55 | +0.55 / +0.42 / -0.24 |
| LGBM `res_011` limpio (n=300, sub=0.5, λ=0, seed=0) | +0.0095 (3.00) | +0.27 (1.95) | +20.4 | +0.0118 (6.07) | +0.45 | +0.50 / +0.21 / -0.12 |
| LGBM encargo §0 limpio (n=200, sub=0.8, λ=10, seed=42) | +0.0127 (4.18) | +0.36 (2.62) | +27.1 | +0.0140 (7.15) | +0.52 | +0.62 / +0.24 / +0.03 |
| Ridge(α=1000) limpio (referencia vs +0.0097 / +0.45 pb) | +0.0109 (3.10) | +0.47 (2.97) | +35.4 | +0.0097 (4.01) | +0.43 | +0.62 / +0.44 / +0.20 |

### Terciles de liquidez en top-400 limpio (2022-2024)

| modelo | tercil | pago apuesta σ_h (t) | pb apuesta | D10−D1 intra-tercil σ_h (t) | D10−D1 intra-tercil pb (t) |
|---|---|---|---|---|---|
| LGBM `res_011` limpio | T1 Bajo | +0.0150 (2.91) | +0.48 pb | +0.0172 (3.47) | +0.57 pb (2.61) |
| LGBM `res_011` limpio | T2 Medio | +0.0068 (1.38) | +0.34 pb | +0.0056 (1.16) | +0.30 pb (1.30) |
| LGBM `res_011` limpio | T3 Alto | +0.0061 (1.26) | -0.01 pb | +0.0088 (1.78) | +0.14 pb (0.65) |
| LGBM encargo §0 limpio | T1 Bajo | +0.0139 (2.71) | +0.27 pb | +0.0153 (3.14) | +0.34 pb (1.57) |
| LGBM encargo §0 limpio | T2 Medio | +0.0131 (2.67) | +0.58 pb | +0.0131 (2.74) | +0.60 pb (2.60) |
| LGBM encargo §0 limpio | T3 Alto | +0.0104 (2.23) | +0.21 pb | +0.0099 (2.10) | +0.25 pb (1.22) |

Tiempo total Sección 0: **210.7 s**
