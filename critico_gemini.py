#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
El critico, pero razonado por un modelo de Google en vez de por Claude.

Por que un script y no el CLI de un agente: el critico es el unico de los cuatro
que no necesita herramientas. No lanza cribas ni toca datos. Su trabajo es leer
todo lo acumulado y escribir su juicio. Eso es una llamada, no un bucle de
agente, y asi no hay que darle permisos de bash a un modelo nuevo.

Por defecto escribe en bitacora/criticas_gemini/ y NO toca 00_ESTADO.md. Eso es
deliberado: la primera vez esto es una prueba con grupo de control, no un
relevo. Para que mande de verdad hay que pasarle --manda, y eso lo decide el
humano despues de leer las dos criticas en paralelo.

  python3 critico_gemini.py --modelo gemini-4-carbon
  python3 critico_gemini.py --modelo gemini-4-carbon --solo-prompt   (no llama, solo mide)

La clave sale de GEMINI_API_KEY, que vive en /opt/lab/.env y no va a git.
"""

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
BITACORA = RAIZ / "bitacora"
URL = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent"

# Cuanto de la bitacora se le da. El critico tiene que ver el conjunto, pero
# 1,5 MB de registro es casi todo ruido repetido: el log del bucle y los
# contrastes en bruto no le dicen nada que no este ya en los informes.
TOPE_TOTAL = 600_000      # caracteres, con margen de sobra para la ventana
TOPE_FICHERO = 40_000     # ninguna pieza suelta se come el presupuesto


def leer(p: Path, tope: int = TOPE_FICHERO) -> str:
    try:
        t = p.read_text(encoding="utf-8", errors="replace")
    except Exception as exc:
        return "[no se pudo leer %s: %s]" % (p.name, exc)
    if len(t) > tope:
        # Se corta por el medio, no por el final: el final de un informe suele
        # llevar el veredicto, que es justo lo que no se puede perder.
        mitad = tope // 2
        t = t[:mitad] + "\n\n[...recortado por tamano...]\n\n" + t[-mitad:]
    return t


def recientes(carpeta: Path, cuantos: int):
    if not carpeta.is_dir():
        return []
    fs = sorted([p for p in carpeta.glob("*.md") if p.is_file()])
    return fs[-cuantos:]


def montar_prompt(encargo: str = "", papel: str = "3_critico.md") -> str:
    piezas = []

    def bloque(titulo, ruta, tope=TOPE_FICHERO):
        if ruta.exists():
            piezas.append("\n\n===== %s =====\n%s" % (titulo, leer(ruta, tope)))

    bloque("ESTADO ACTUAL DEL LABORATORIO (bitacora/00_ESTADO.md)",
           BITACORA / "00_ESTADO.md", 60_000)
    bloque("LINEAS CERRADAS (bitacora/VETOS.md)", BITACORA / "VETOS.md", 40_000)
    bloque("HISTORIAL (bitacora/00_HISTORIAL.md)",
           BITACORA / "00_HISTORIAL.md", 80_000)

    for p in sorted(BITACORA.glob("res_*.md")):
        piezas.append("\n\n===== INFORME %s =====\n%s" % (p.name, leer(p, 20_000)))

    for p in recientes(BITACORA / "criticas", 6):
        piezas.append("\n\n===== CRITICA ANTERIOR %s =====\n%s" % (p.name, leer(p, 20_000)))

    for p in recientes(BITACORA / "falsaciones", 4):
        piezas.append("\n\n===== FALSACION %s =====\n%s" % (p.name, leer(p, 15_000)))

    for p in recientes(BITACORA / "propuestas", 6):
        piezas.append("\n\n===== PROPUESTA %s =====\n%s" % (p.name, leer(p, 10_000)))

    cuerpo = "".join(piezas)
    if len(cuerpo) > TOPE_TOTAL:
        cuerpo = cuerpo[:TOPE_TOTAL] + "\n\n[...cortado: la bitacora no cabia entera...]"

    doc = leer(RAIZ / "agentes" / papel, 60_000)
    hoy = ""
    if encargo.strip():
        hoy = ("\n\nY esto es lo que el bucle te encarga en esta vuelta concreta:"
               "\n\n" + encargo.strip() + "\n")

    return (
        doc
        + "\n\n---\n\n## Tu encargo en esta vuelta\n\n"
        "Abajo tienes TODO lo que el laboratorio ha acumulado. Leelo entero antes de\n"
        "escribir una sola linea. No tienes herramientas en esta vuelta: no puedes\n"
        "lanzar cribas ni abrir ficheros, asi que trabaja solo con lo que esta aqui.\n\n"
        "Escribe tu critica completa tal como pide tu encargo: veredicto, lo que\n"
        "esto cambia, rumbo, y el encargo al implementador si el siguiente paso no\n"
        "es un muestreo. El estado del laboratorio NO lo escribas aqui: te lo voy a\n"
        "pedir aparte en cuanto termines esto, asi que concentrate en la critica.\n\n"
        "Dos avisos del humano que mandan sobre cualquier otra cosa:\n"
        "- Los costes y comisiones NO entran en ningun juicio. Da numero de ordenes\n"
        "  al dia y tamano por orden, que son hechos, y nada mas.\n"
        "- El plazo de cinco sesiones era una restriccion mia, no suya. Cualquier\n"
        "  conclusion del tipo 'no hay direccion' solo vale para el plazo en que se\n"
        "  midio, y hay que decirlo asi.\n\n"
        + hoy
        + "\n=========== LO ACUMULADO ===========\n" + cuerpo
    )


def llamar(modelo: str, prompt: str, clave: str, pensar: str = "high", reintentos: int = 3) -> str:
    cuerpo = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.3,
            # 32768 se quedo corto: los tokens de pensamiento cuentan como salida,
            # asi que con --pensar high la critica se corto a la mitad y encima el
            # modelo afirmo haber escrito el estado que nunca llego a escribir.
            "maxOutputTokens": 65536,
            # Carbon viene en "medium" por defecto. Para el critico el razonamiento
            # ES el producto: no hay motivo para racanear ahi. Los tokens de
            # pensamiento se cobran como salida, asi que esto sube la factura.
            "thinkingConfig": {"thinkingLevel": pensar},
        },
    }).encode("utf-8")

    ultimo = ""
    for intento in range(1, reintentos + 1):
        req = urllib.request.Request(
            URL % modelo,
            data=cuerpo,
            method="POST",
            headers={
                "Content-Type": "application/json",
                # La clave va en cabecera, nunca en la URL: una URL se queda en
                # logs de proxy y en el historial. Una cabecera no.
                "x-goog-api-key": clave,
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=900) as r:
                d = json.loads(r.read().decode("utf-8"))
            cands = d.get("candidates") or []
            if not cands:
                ultimo = "sin candidatos: %s" % json.dumps(d)[:800]
            else:
                partes = cands[0].get("content", {}).get("parts", [])
                txt = "".join(p.get("text", "") for p in partes).strip()
                if txt:
                    uso = d.get("usageMetadata", {})
                    print("  tokens: entrada %s, salida %s" % (
                        uso.get("promptTokenCount", "?"),
                        uso.get("candidatesTokenCount", "?")), flush=True)
                    return txt
                ultimo = "respuesta vacia (motivo: %s)" % cands[0].get("finishReason")
        except urllib.error.HTTPError as e:
            ultimo = "HTTP %s: %s" % (e.code, e.read().decode("utf-8", "replace")[:800])
            if e.code == 402:
                # Sin saldo. Reintentar es tirar el tiempo y, peor, deja al
                # bucle dando vueltas en vacio: una vuelta de 33 segundos que
                # parece que ha trabajado. Se para y se dice con claridad.
                raise SystemExit(
                    "SIN SALDO en la cuenta de Google (HTTP 402). El laboratorio "
                    "no puede razonar sin credito. Recarga en Google AI Studio y "
                    "la siguiente tanda arrancara sola.")
            if e.code in (400, 401, 403, 404):
                break   # mal la clave o mal el nombre del modelo: reintentar no arregla
            if e.code == 429:
                time.sleep(60)   # limite de ritmo: esperar de verdad, no 10 s
        except Exception as exc:
            ultimo = "%s: %s" % (type(exc).__name__, exc)
        print("  intento %d fallido: %s" % (intento, ultimo), flush=True)
        if intento < reintentos:
            time.sleep(10 * intento)
    raise SystemExit("La llamada a %s fallo. Ultimo error: %s" % (modelo, ultimo))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo", default="gemini-4-carbon")
    ap.add_argument("--pensar", default="high", choices=["low", "medium", "high"],
                    help="cuanto razona antes de contestar. Carbon trae medium de "
                         "fabrica; para el critico el razonamiento es el producto.")
    ap.add_argument("--encargo", default="",
                    help="el encargo de esta vuelta que le pasa el bucle.")
    ap.add_argument("--papel", default="3_critico.md",
                    help="que encargo de agentes/ se usa. El auditor corre con "
                         "el mismo motor que el critico: los dos leen y "
                         "escriben, y ninguno necesita herramientas.")
    ap.add_argument("--nombre", default="critica",
                    help="como se llama el fichero que deja.")
    ap.add_argument("--destino", default="criticas_gemini",
                    help="carpeta dentro de bitacora donde deja su critica. En "
                         "el bucle de verdad es 'criticas'; 'criticas_gemini' es "
                         "para probar a mano sin ensuciar la bitacora.")
    ap.add_argument("--manda", action="store_true",
                    help="ademas de escribir su critica, reescribe 00_ESTADO.md. "
                         "Sin esto solo deja su version al lado, para comparar.")
    ap.add_argument("--solo-prompt", action="store_true",
                    help="monta el prompt, dice lo que ocupa y no llama a nadie.")
    ap.add_argument("--ping", action="store_true",
                    help="llamada minima para comprobar que la clave y el nombre del "
                         "modelo valen. Hazlo con --modelo gemini-4-hydrogen, que es "
                         "el barato: probar fontaneria no merece el precio de Carbon.")
    a = ap.parse_args()

    if a.ping:
        clave = os.environ.get("GEMINI_API_KEY", "").strip()
        if not clave:
            raise SystemExit("No hay GEMINI_API_KEY cargada.")
        print("ping a %s ..." % a.modelo, flush=True)
        print("RESPUESTA:", llamar(a.modelo, "Contesta solo: OK", clave, a.pensar)[:200])
        return

    prompt = montar_prompt(a.encargo, a.papel)
    print("prompt montado: %d caracteres (~%d mil tokens)"
          % (len(prompt), len(prompt) // 4000), flush=True)
    if a.solo_prompt:
        (BITACORA / "prompt_critico_ejemplo.txt").write_text(prompt, encoding="utf-8")
        return

    clave = os.environ.get("GEMINI_API_KEY", "").strip()
    if not clave:
        raise SystemExit("No hay GEMINI_API_KEY. Esta en /opt/lab/.env; cargalo con "
                         "'set -a; . /opt/lab/.env; set +a'.")

    print("llamando a %s (pensando: %s) ..." % (a.modelo, a.pensar), flush=True)
    t0 = time.time()
    txt = llamar(a.modelo, prompt, clave, a.pensar)
    print("  tardo %d s" % (time.time() - t0), flush=True)


    sello = datetime.now().strftime("%Y%m%d_%H%M")
    destino = BITACORA / a.destino
    destino.mkdir(parents=True, exist_ok=True)

    # Antes se le pedia critica y estado en una sola respuesta, separadas por una
    # marca. No funcionaba: entregaba la critica, se saltaba la marca, y encima
    # escribia "he reescrito el estado". Dos llamadas siempre, y se acabo.
    critica, estado = txt, ""

    f_crit = destino / ("%s_%s_%s.md" % (a.nombre, a.modelo, sello))
    f_crit.write_text(
        "<!-- razonado por %s, %s -->\n\n" % (a.modelo, sello) + critica.strip() + "\n",
        encoding="utf-8")
    print("escrita %s" % f_crit, flush=True)

    # El auditor no escribe el estado del laboratorio: eso es del critico. El
    # auditor escribe su auditoria y SIN_PROBAR.md, y se lo lleva --manda.
    if not estado.strip() and a.papel == "3_critico.md":
        # Pedir critica y estado en una sola respuesta no funciona: aunque le
        # sobren tokens de salida, el modelo entrega la critica y se olvida del
        # separador. Y como ademas suele escribir "he reescrito el estado", lo
        # peor es creerselo. Asi que se pide aparte, en una llamada corta que
        # solo ve el estado viejo y la critica recien escrita: unos 20 mil
        # tokens en vez de 130 mil, o sea calderilla.
        print("  no vino el estado en la respuesta; lo pido aparte", flush=True)
        viejo = leer(BITACORA / "00_ESTADO.md", 60_000)
        segundo = (
            "Eres el mismo critico que acaba de escribir la critica de abajo.\n"
            "Reescribe entero bitacora/00_ESTADO.md para que recoja lo que esa\n"
            "critica cambia. Devuelve SOLO el contenido del fichero, en markdown,\n"
            "sin preambulo, sin explicar lo que has hecho y sin vallas de codigo.\n\n"
            "Tiene que leerse en tres minutos y dejar claro: que esta medido y con\n"
            "que numero, que esta muerto y por que (familias enteras, no pruebas\n"
            "sueltas), el recorrido -que sabemos hoy que no sabiamos hace diez\n"
            "pruebas-, que ejes se han tocado y cuales no (mas el que creas que\n"
            "falta y nadie ha nombrado), y una sola pregunta abierta.\n"
            "Borra lo que haya quedado obsoleto en vez de apilar.\n\n"
            "===== ESTADO DE AHORA =====\n" + viejo +
            "\n\n===== LA CRITICA QUE ACABAS DE ESCRIBIR =====\n" + critica.strip()
        )
        try:
            estado = llamar(a.modelo, segundo, clave, a.pensar, reintentos=2)
        except SystemExit as exc:
            print("  no se pudo pedir el estado: %s" % exc, flush=True)
            estado = ""

    if estado.strip():
        f_est = destino / ("ESTADO_propuesto_%s_%s.md" % (a.modelo, sello))
        f_est.write_text(estado.strip() + "\n", encoding="utf-8")
        print("escrita %s" % f_est, flush=True)
        if a.manda:
            (BITACORA / "00_ESTADO.md").write_text(estado.strip() + "\n", encoding="utf-8")
            print("00_ESTADO.md REESCRITO por %s" % a.modelo, flush=True)
    else:
        print("  OJO: el estado sigue sin escribirse. La bitacora no avanza.",
              flush=True)


if __name__ == "__main__":
    main()
