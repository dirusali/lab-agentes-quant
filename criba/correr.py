"""Ejecuta la criba sobre una hipótesis de muestreo. NO MODIFICAR.

    python criba/correr.py --muestreo criba/muestreos/cusum_15.py --nombre "CUSUM 1,5 sigmas"

Escribe el resultado en bitacora/ y añade una línea al registro de pruebas.
El registro importa: con cada prueba sube el listón que tiene que superar la
siguiente para ser creíble.
"""
from __future__ import annotations

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from criba.motor import (  # noqa: E402
    COLS_X, HORIZONTE_SOLAPE, MIN_SESIONES_EVENTO, RAIZ_DATOS, TRAMOS_MALOS,
    cargar_diario, cargar_hipotesis, dentro_de_sesion, filas_de_ticker, listón,
    ols_agrupado,
)

RAIZ = Path(__file__).resolve().parent.parent
BITACORA = RAIZ / "bitacora"
REGISTRO = BITACORA / "registro_pruebas.csv"

# Minimos de muestra para que la puerta 3 pueda correr un año. Calibrados a la
# muestra que existe de verdad: con 400 acciones el CUSUM de referencia deja
# unas 10.000 operaciones etiquetadas en 8 años, asi que un año de prueba y el
# acumulado previo caben. Pedir mas dejaba la puerta 3 sin correr NUNCA.
MIN_TRAIN_ANIO = 1200
MIN_TEST_ANIO = 80

_G: dict = {}


def _init(ruta_hip, spy_pkl, tp, sl, desde, hasta, horizonte):
    _G["hip"] = cargar_hipotesis(ruta_hip)
    _G["spy"] = pd.read_pickle(spy_pkl)
    _G["tp"], _G["sl"] = tp, sl
    _G["desde"], _G["hasta"] = pd.Timestamp(desde), pd.Timestamp(hasta)
    _G["horizonte"] = int(horizonte)
    # la hipotesis puede traer sus propias variables; si no define `variables`,
    # se mide con las 20 de la casa y ya esta.
    _G["extra"] = getattr(_G["hip"], "variables", None)


def _uno(t):
    return filas_de_ticker(t, _G["hip"].instantes, _G["spy"], _G["tp"], _G["sl"],
                           _G["desde"], _G["hasta"], _G["horizonte"], _G["extra"])


def es_tramo_malo(s: pd.Series) -> pd.Series:
    m = pd.Series(False, index=s.index)
    for a, b in TRAMOS_MALOS:
        m |= (s >= pd.Timestamp(a)) & (s <= pd.Timestamp(b))
    return m


def main() -> int:
    ap = argparse.ArgumentParser(description="Criba barata de una hipotesis de muestreo")
    ap.add_argument("--muestreo", required=True)
    ap.add_argument("--nombre", required=True)
    ap.add_argument("--tickers", type=int, default=400)
    ap.add_argument("--workers", type=int, default=7)
    ap.add_argument("--desde", default="2016-06-01")
    ap.add_argument("--hasta", default="2024-05-31")
    ap.add_argument("--tp", type=float, default=0.8)
    ap.add_argument("--sl", type=float, default=1.2)
    ap.add_argument("--horizonte", type=int, default=5,
                    help="sesiones que se aguanta la apuesta. Era 5 fijo y nadie lo "
                         "habia pedido. Corre la misma hipotesis a 1, 5 y 20 para ver "
                         "si la senal crece con el plazo o se queda plana.")
    a = ap.parse_args()

    # El horizonte deja de ser un decreto de 5 sesiones. Cada corrida mide uno;
    # correr la misma hipotesis a 1, 5 y 20 dice si la senal crece con el plazo
    # (forma de flujo lento) o se queda plana (forma de ruido).
    HORIZ = int(a.horizonte)

    t0 = time.time()
    import lightgbm as lgb
    from sklearn.metrics import roc_auc_score

    spy = cargar_diario("SPY")
    if spy is None:
        print("falta SPY en los datos")
        return 1
    spy = spy["Close"].astype(float)
    spy_pkl = "/tmp/spy_criba.pkl"
    spy.to_pickle(spy_pkl)

    import os
    tk = sorted(x for x in os.listdir(RAIZ_DATOS) if (Path(RAIZ_DATOS) / x).is_dir())
    tk = tk[:: max(1, len(tk) // a.tickers)][: a.tickers]

    L = []
    L.append("# %s" % a.nombre)
    L.append("")
    L.append("- muestreo: `%s`" % a.muestreo)
    L.append("- periodo: %s a %s | %d acciones | barreras tp %.1f / sl %.1f"
             % (a.desde, a.hasta, len(tk), a.tp, a.sl))
    L.append("- horizonte: **%d sesiones**%s" %
             (HORIZ, "" if HORIZ <= HORIZONTE_SOLAPE else
              "; como se solapan las ventanas, el error se agrupa por SEMANA, no por sesion"))
    L.append("")

    trozos = []
    with ProcessPoolExecutor(max_workers=a.workers, initializer=_init,
                             initargs=(a.muestreo, spy_pkl, a.tp, a.sl, a.desde, a.hasta,
                                       HORIZ)) as pool:
        futs = [pool.submit(_uno, t) for t in tk]
        for i, f in enumerate(as_completed(futs), 1):
            try:
                x = f.result()
                if len(x):
                    trozos.append(x)
            except Exception as exc:
                print("  error: %s" % exc, flush=True)
            if i % 10 == 0:
                print("  [%d/%d] %.1f min" % (i, len(tk), (time.time() - t0) / 60), flush=True)

    if not trozos:
        print("sin datos")
        return 1
    D = pd.concat(trozos, ignore_index=True)
    ev, ctrl = D[D.evento == 1], D[D.evento == 0]
    n_ses_ev = ev.sesion.nunique()
    L.append("## Muestra")
    L.append("")
    L.append("| | |")
    L.append("|---|---|")
    L.append("| parejas accion-sesion | %s |" % format(len(D), ","))
    L.append("| eventos | %s (%.2f%% de los dias) |" % (format(len(ev), ","), 100 * len(ev) / len(D)))
    L.append("| sesiones distintas con evento | %s |" % format(n_ses_ev, ","))
    L.append("")

    if n_ses_ev < MIN_SESIONES_EVENTO:
        L.append("**PARA: solo %d sesiones con evento.** Con tan pocos grupos el "
                 "estadistico no significa nada." % n_ses_ev)
        veredicto, p1 = "MUESTRA INSUFICIENTE", np.nan
        _escribir(L, a, veredicto, {}, t0)
        return 0

    # ---------------------------------------------------- PUERTA 1 --------
    # Con horizontes largos dos dias seguidos comparten casi toda la ventana, y
    # agrupar por sesion deja el `t` inflado hasta la raiz del horizonte. A
    # partir del solape se agrupa por semana.
    if HORIZ <= HORIZONTE_SOLAPE:
        g = D.sesion.to_numpy().astype("datetime64[D]").astype(np.int64)
    else:
        g = D.sesion.to_numpy().astype("datetime64[W]").astype(np.int64)
    ev_d = D.evento.to_numpy(float)
    X1 = np.column_stack([np.ones(len(D)), ev_d])
    b1_mez, t1_mez = ols_agrupado(D.rango.to_numpy(float), X1, g)
    b1d, t1d, n_ses_utiles = dentro_de_sesion(D.rango.to_numpy(float), ev_d, g)
    base_rango = float(ctrl.rango.mean())
    L.append("## Puerta 1 — ¿encuentra movimiento?")
    L.append("")
    L.append("Recorrido total (de maximo a minimo) en las 5 sesiones siguientes, en sigmas.")
    L.append("Lo que decide es la comparacion **dentro de cada sesion**: evento contra")
    L.append("control el mismo dia, con el mercado ya descontado. La fila mezclada esta")
    L.append("solo para ver cuanto del resultado venia de en que dias dispara el filtro.")
    L.append("")
    L.append("| | |")
    L.append("|---|---|")
    L.append("| control (dias sin evento) | %.4f |" % base_rango)
    L.append("| **recorrido extra, dentro del dia** | **%+.4f** (%+.1f%%) |"
             % (b1d, 100 * b1d / base_rango))
    L.append("| t agrupado por sesion | %+.2f |" % t1d)
    L.append("| sesiones que comparan de verdad | %d |" % n_ses_utiles)
    L.append("| _mezclando fechas (no decide)_ | _%+.4f, t %+.2f_ |" % (b1_mez[1], t1_mez[1]))
    L.append("")
    b1, t1 = [np.nan, b1d], [np.nan, t1d]
    p1 = bool(np.isfinite(t1d) and t1d > 2.0 and b1d > 0)
    L.append("**%s**" % ("PASA" if p1 else "NO PASA: el muestreo no encuentra momentos especiales"))
    L.append("")
    if not p1:
        _escribir(L, a, "FALLA EN LA PUERTA 1", {"rango_extra": b1[1], "t1": t1[1]}, t0)
        return 0

    # ---------------------------------------------------- PUERTA 2 --------
    def esperanza(s):
        v = s.etiqueta.value_counts(normalize=True)
        return float(v.get(1, 0)) * a.tp - float(v.get(-1, 0)) * a.sl
    e_ev, e_ct = esperanza(ev), esperanza(ctrl)
    aporte_mez = e_ev - e_ct
    # El pago de cada fila: +tp si toco el objetivo, -sl si toco el stop, 0 si no
    # toco ninguno. Asi el aporte es el efecto del evento sobre el pago, y puede
    # medirse dentro de la sesion igual que el recorrido -y con su t, que antes
    # no tenia: la puerta 2 decidia sobre una diferencia de medias sin ninguna
    # prueba de significacion.
    pago = np.where(D.etiqueta.to_numpy() == 1, a.tp,
                    np.where(D.etiqueta.to_numpy() == -1, -a.sl, 0.0))
    aporte, t2, n_ses2 = dentro_de_sesion(pago, ev_d, g)
    L.append("## Puerta 2 — ¿hay asimetria?")
    L.append("")
    L.append("| | esperanza (sigmas) |")
    L.append("|---|---|")
    L.append("| comprando tras el evento | %+.4f |" % e_ev)
    L.append("| comprando un dia cualquiera | %+.4f |" % e_ct)
    L.append("| **aporte dentro del dia** | **%+.4f** (t %+.2f, %d sesiones) |"
             % (aporte, t2, n_ses2))
    L.append("| _aporte mezclando fechas (no decide)_ | _%+.4f_ |" % aporte_mez)
    L.append("")
    rep = ev.etiqueta.value_counts(normalize=True)
    L.append("Reparto de clases del evento: objetivo %.1f%% · en medio %.1f%% · stop %.1f%%"
             % (100 * rep.get(1, 0), 100 * rep.get(0, 0), 100 * rep.get(-1, 0)))
    L.append("")
    # El aporte tiene SIGNO y el signo manda. Un aporte negativo significa que
    # comprar tras el evento sale PEOR que comprar un dia cualquiera: solo seria
    # explotable yendo corto, y los cortos ya estan medidos y descartados (v15).
    # Aprobarlo por valor absoluto seria dar por buena una idea inservible.
    clase_flaca = min(rep.get(1, 0), rep.get(-1, 0))
    if aporte < 0:
        motivo = ("NO PASA: el aporte es NEGATIVO; comprar tras el evento sale peor que "
                  "comprar un dia cualquiera. Solo valdria en corto, y los cortos estan "
                  "descartados")
    elif aporte <= 0.005:
        motivo = "NO PASA: el aporte es practicamente cero"
    elif not (np.isfinite(t2) and t2 > 2.0):
        motivo = ("NO PASA: el aporte no se distingue del azar (t %+.2f). Una diferencia "
                  "de medias sin prueba de significacion no es un hallazgo" % t2)
    elif clase_flaca <= 0.08:
        motivo = ("NO PASA: una de las dos clases esta casi vacia (%.1f%%), asi que la "
                  "pregunta direccional no tiene sustancia" % (100 * clase_flaca))
    else:
        motivo = None
    p2 = motivo is None
    L.append("**%s**" % ("PASA" if p2 else motivo))
    L.append("")
    if not p2:
        _escribir(L, a, "FALLA EN LA PUERTA 2",
                  {"rango_extra": b1[1], "t1": t1[1], "aporte": aporte}, t0)
        return 0

    # ---------------------------------------------------- PUERTA 3 --------
    L.append("## Puerta 3 — ¿la hay con modelo? (walk-forward año a año)")
    L.append("")
    E = ev[ev.etiqueta != 0].copy()          # pregunta direccional: cual toco antes
    E["anio"] = E.sesion.dt.year
    E["malo"] = es_tramo_malo(E.sesion)
    # Las 20 de la casa MAS las que haya traido la hipotesis. Hasta ahora el
    # modelo veia solo las 20 que escribi yo en septiembre: ninguna hipotesis
    # podia construirse las suyas, por buena que fuera la razon.
    _fijas = {"ticker", "sesion", "evento", "rango", "sube", "baja", "etiqueta",
              "ret", "anio", "malo"}
    COLS = list(COLS_X) + [c for c in E.columns
                           if c not in _fijas and c not in COLS_X]
    L.append("Variables: las %d de la casa%s." %
             (len(COLS_X), "" if len(COLS) == len(COLS_X)
              else " mas %d que trae la hipotesis" % (len(COLS) - len(COLS_X))))
    L.append("")

    filas, aucs = [], []
    for y in sorted(E.anio.unique()):
        tr = E[E.sesion < pd.Timestamp("%d-01-01" % y) - pd.Timedelta(days=7)]
        te = E[E.anio == y]
        if len(tr) < MIN_TRAIN_ANIO or len(te) < MIN_TEST_ANIO:
            continue
        ytr, yte = (tr.etiqueta == 1).astype(int), (te.etiqueta == 1).astype(int)
        if ytr.nunique() < 2 or yte.nunique() < 2:
            continue
        m = lgb.LGBMClassifier(n_estimators=400, learning_rate=0.04, num_leaves=15,
                               min_child_samples=100, subsample=0.8, subsample_freq=1,
                               colsample_bytree=0.7, reg_lambda=5.0, n_jobs=-1,
                               verbose=-1, random_state=42)
        m.fit(tr[COLS], ytr)
        p = m.predict_proba(te[COLS])[:, 1]
        auc = roc_auc_score(yte, p)
        d9 = te[p >= np.quantile(p, 0.8)]
        filas.append((y, len(te), auc, float((d9.etiqueta == 1).mean()),
                      float(yte.mean()), float(d9.ret.mean()), bool(te.malo.any())))
        aucs.append(auc)
    if not filas:
        L.append("Sin años suficientes para el walk-forward: hacen falta %d operaciones "
                 "etiquetadas para entrenar y %d en el año que se predice, y la muestra "
                 "entera da %d. Sube --tickers." % (MIN_TRAIN_ANIO, MIN_TEST_ANIO, len(E)))
        _escribir(L, a, "SIN WALK-FORWARD", {"aporte": aporte}, t0)
        return 0

    L.append("| año | ops | AUC | acierto top 20% | base | ret medio top | tramo malo |")
    L.append("|---|---|---|---|---|---|---|")
    for y, n, auc, top, base, ret, malo in filas:
        L.append("| %d | %d | %.4f | %.1f%% | %.1f%% | %+.4f | %s |"
                 % (y, n, auc, 100 * top, 100 * base, ret, "si" if malo else ""))
    L.append("")
    auc_m = float(np.mean(aucs))
    malos = [f for f in filas if f[6]]
    auc_malos = float(np.mean([f[2] for f in malos])) if malos else np.nan
    anios_ok = sum(1 for f in filas if f[2] > 0.5)
    L.append("- AUC media: **%.4f** sobre %d años" % (auc_m, len(filas)))
    L.append("- años por encima de 0,50: **%d de %d**" % (anios_ok, len(filas)))
    L.append("- AUC media en los tramos malos: **%s**"
             % ("%.4f" % auc_malos if np.isfinite(auc_malos) else "sin datos"))
    L.append("")
    p3 = (auc_m > 0.52 and anios_ok >= 0.7 * len(filas)
          and (not np.isfinite(auc_malos) or auc_malos > 0.50))
    L.append("**%s**" % ("PASA LAS TRES PUERTAS" if p3 else
                         "NO PASA: sin direccion estable, o se derrumba en los tramos malos"))
    L.append("")
    _escribir(L, a, "PASA" if p3 else "FALLA EN LA PUERTA 3",
              {"rango_extra": b1[1], "t1": t1[1], "aporte": aporte,
               "auc": auc_m, "auc_malos": auc_malos, "anios_ok": anios_ok}, t0)
    return 0


def _escribir(L, a, veredicto, met, t0):
    BITACORA.mkdir(exist_ok=True)
    n = len(list(BITACORA.glob("res_*.md"))) + 1
    prev = len(pd.read_csv(REGISTRO)) if REGISTRO.exists() else 0
    lis = listón(prev + 1)
    L.append("---")
    L.append("")
    L.append("## Veredicto: %s" % veredicto)
    L.append("")
    L.append("Es la prueba numero **%d** del registro. Con ese numero de pruebas, el |t| "
             "maximo esperado por azar es **%.2f**: cualquier cosa por debajo no es un "
             "hallazgo." % (prev + 1, lis))
    L.append("")
    L.append("_%.1f minutos_" % ((time.time() - t0) / 60))
    out = BITACORA / ("res_%03d_%s.md" % (n, a.nombre.lower().replace(" ", "_")[:40]))
    out.write_text("\n".join(L), encoding="utf-8")

    fila = {"n": prev + 1, "fecha": pd.Timestamp.utcnow().strftime("%Y-%m-%d %H:%M"),
            "nombre": a.nombre, "muestreo": a.muestreo, "veredicto": veredicto,
            "liston_azar": round(lis, 2)}
    fila.update({k: (round(v, 5) if isinstance(v, float) and np.isfinite(v) else v)
                 for k, v in met.items()})
    df = pd.DataFrame([fila])
    if REGISTRO.exists():
        df = pd.concat([pd.read_csv(REGISTRO), df], ignore_index=True)
    df.to_csv(REGISTRO, index=False)
    print("\n".join(L[-12:]))
    print()
    print("-> %s" % out)


if __name__ == "__main__":
    sys.exit(main())
