"""Medida preregistrada de la idea 010 (el cierre obligado). Lo escribe el implementador.

La idea (§6) dice que `correr.py` no puede medirla: la apuesta va de las 15:30 al cierre de D
sobre SPY, una por sesion, y el motor solo ve cierre a cierre+5 en corte transversal. Se mide
aqui con `apuestas_spy()` del muestreo, sin tocar motor ni correr. Cuenta como prueba n.6
del registro (liston = motor.liston(6) = 1,89), como pide la idea.

Reporta las cinco filas de la tabla de §4 y nada mas (mas los conteos y la sigma de la ultima
media hora, que la idea pide comprobar):
  1. pago medio, todo. Muere si < +0,03 sigmas o t < 1,89.
  2. tramos malos frente a buenos. Muere si tramos malos < 0.
  3. dosis-respuesta: terciles de |senal|/sig_dia. Muere si tercio alto <= tercio bajo.
     (Prediccion: alto >= 2x bajo.)
  4. por anio y cuanto pone cada uno. Muere si un anio pone mas de la mitad.
  5. 2016-2020 frente a 2021-2024. Muere si 2021-2024 < 0.
Error estandar: por bloques de 5 sesiones consecutivas (filas 0-4, 5-9, ...).

    /opt/lopez_prado/venv/bin/python -u bitacora/contrastes/016_medida_de_la_010.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path("/opt/lab")
sys.path.insert(0, str(RAIZ))
from criba.motor import TRAMOS_MALOS, cargar_hipotesis, listón, ols_agrupado  # noqa: E402

hip = cargar_hipotesis(str(RAIZ / "criba/muestreos/cierre_obligado.py"))
LIS = listón(6)


def media_t(p: pd.Series):
    """Media y t con error por bloques de 5 sesiones consecutivas (dentro de la submuestra)."""
    y = p.to_numpy(float)
    if len(y) < 10:
        return np.nan, np.nan, len(y)
    g = np.arange(len(y)) // 5
    b, t = ols_agrupado(y, np.ones((len(y), 1)), g)
    return float(b[0]), float(t[0]), len(y)


def fila(nombre, p):
    m, t, n = media_t(p)
    return "| %s | %d | %+.4f | %+.2f |" % (nombre, n, m, t)


def main():
    D = hip.apuestas_spy().sort_index()
    assert D.index.max() <= pd.Timestamp("2024-05-31")
    out = []
    w = out.append
    w("# Medida de la idea 010: SPY, de las 15:30 al cierre, en el sentido del dia\n")
    w("Contraste del implementador, fuera de `correr.py` (idea 010 §6). Prueba n.6 del registro: "
      "liston |t| = %.2f.\n" % LIS)
    w("## Descriptivo (no decide)\n")
    w("| | valor |\n|---|---|")
    w("| sesiones con apuesta | %d (%s a %s) |" % (len(D), D.index.min().date(), D.index.max().date()))
    w("| de ellas, al alza (compra) | %.1f%% |" % (100 * (D.direccion > 0).mean()))
    w("| sigma de la ultima media hora (mediana de sig_ult) | %.3f%% |" % (100 * D.sig_ult.median()))
    w("| desv. tipica realizada de r_ult en todo el tramo | %.3f%% |" % (100 * D.r_ult.std()))
    w("| pago medio en pb de precio (direccion x r_ult) | %+.2f pb |" % (1e4 * (D.direccion * D.r_ult).mean()))
    w("| correlacion senal / r_ult (Pearson, todo el tramo) | %+.4f |" % D.senal.corr(D.r_ult))
    w("| R2 de r_ult sobre senal (MCO con constante) | %.2f%% |" % (100 * D.senal.corr(D.r_ult) ** 2))
    w("")

    w("## Fila 1 — pago medio por apuesta (sigmas de la ultima media hora)\n")
    w("| tramo | apuestas | pago medio | t (bloques de 5) |\n|---|---|---|---|")
    w(fila("todo", D.pago))
    m1, t1, _ = media_t(D.pago)
    w("\nMuere si < +0,03 o t < %.2f. Pago %+.4f, t %+.2f -> %s.\n"
      % (LIS, m1, t1, "VIVE" if (m1 >= 0.03 and t1 >= LIS) else "MUERE"))

    malo = pd.Series(False, index=D.index)
    for a, b in TRAMOS_MALOS:
        malo |= (D.index >= pd.Timestamp(a)) & (D.index <= pd.Timestamp(b))
    w("## Fila 2 — tramos malos (2018 T4, 2020-02-15 a 04-15, 2022) frente a buenos\n")
    w("| tramo | apuestas | pago medio | t |\n|---|---|---|---|")
    w(fila("tramos malos", D.pago[malo.to_numpy()]))
    w(fila("fuera de tramos malos", D.pago[~malo.to_numpy()]))
    w("")

    w("## Fila 3 — dosis-respuesta: terciles de |senal| / sigma diaria (hasta D-1)\n")
    w("Terciles calculados sobre todo el tramo: es un corte para describir, no decide ninguna apuesta.\n")
    Dd = D.dropna(subset=["dosis"]).copy()
    Dd["tercil"] = pd.qcut(Dd.dosis, 3, labels=["bajo", "medio", "alto"])
    w("| tercil | apuestas | dosis mediana | pago medio | t |\n|---|---|---|---|---|")
    for k in ["bajo", "medio", "alto"]:
        s = Dd[Dd.tercil == k]
        m, t, n = media_t(s.pago)
        w("| %s | %d | %.2f | %+.4f | %+.2f |" % (k, n, s.dosis.median(), m, t))
    # diferencia alto - bajo, error por bloques de 5 sesiones del calendario comun
    sub = Dd[Dd.tercil.isin(["bajo", "alto"])]
    y = sub.pago.to_numpy(float)
    X = np.column_stack([np.ones(len(sub)), (sub.tercil == "alto").to_numpy(float)])
    pos = pd.Series(np.arange(len(D)), index=D.index).reindex(sub.index).to_numpy()
    b, t = ols_agrupado(y, X, pos // 5)
    w("\nalto - bajo: %+.4f sigmas, t %+.2f (bloques de 5 sesiones)." % (b[1], t[1]))
    w("Pendiente (MCO de pago sobre dosis, todas): ")
    b2, t2 = ols_agrupado(Dd.pago.to_numpy(float),
                          np.column_stack([np.ones(len(Dd)), Dd.dosis.to_numpy(float)]),
                          pd.Series(np.arange(len(D)), index=D.index).reindex(Dd.index).to_numpy() // 5)
    out[-1] += "%+.4f sigmas por unidad de dosis, t %+.2f.\n" % (b2[1], t2[1])

    w("## Fila 4 — anio a anio y cuanto pone cada anio\n")
    w("Aporte del anio = suma de pagos del anio / suma de pagos de todo el tramo.\n")
    w("| anio | apuestas | pago medio | t | aporte al total |\n|---|---|---|---|---|")
    tot = D.pago.sum()
    for a, s in D.pago.groupby(D.index.year):
        m, t, n = media_t(s)
        w("| %d | %d | %+.4f | %+.2f | %s |" % (a, n, m, t, "%.0f%%" % (100 * s.sum() / tot) if tot else "-"))
    w("")

    w("## Fila 5 — antes y despues de 2020\n")
    w("| tramo | apuestas | pago medio | t |\n|---|---|---|---|")
    w(fila("2016-2020", D.pago[D.index.year <= 2020]))
    w(fila("2021-2024", D.pago[D.index.year >= 2021]))
    w("")
    texto = "\n".join(out)
    print(texto)
    (RAIZ / "bitacora/contrastes/016_medida_de_la_010.salida.md").write_text(texto + "\n")


if __name__ == "__main__":
    main()
