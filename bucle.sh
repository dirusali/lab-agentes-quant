#!/usr/bin/env bash
# El bucle del laboratorio. Una vuelta = una idea nacida, medida y juzgada.
#
# Se ejecuta en el servidor viejo, dentro de /opt/lab. Cada agente es una
# llamada a Claude Code en modo headless con su propio documento de encargo.
#
#   ./bucle.sh            una vuelta y para
#   ./bucle.sh 5          cinco vueltas
#   ./bucle.sh 5 --seco   cinco vueltas sin llamar a los agentes (prueba el bucle)
#
set -uo pipefail

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$RAIZ"

# El token de Claude Code vive en /opt/lab/.env, que no va a git. Tiene que
# cargarse aqui y no en el .bashrc: nohup arranca una shell que no lee .bashrc,
# asi que un token puesto alli funciona cuando lo pruebas a mano y falla cuando
# el bucle corre solo. Eso ya nos paso una vez.
[ -f "$RAIZ/.env" ] && set -a && . "$RAIZ/.env" && set +a

VUELTAS="${1:-1}"
SECO=0
[ "${2:-}" = "--seco" ] && SECO=1

PY=/opt/lopez_prado/venv/bin/python
PY3=/usr/bin/python3            # el critico solo usa la libreria estandar
BITACORA="$RAIZ/bitacora"
DIARIO="$BITACORA/bucle.log"
# Tope de vueltas al dia. Una vuelta entera cuesta del orden de 4 a 12 dolares
# entre los cinco agentes, asi que esto es el grifo del dinero y no un detalle.
# Se cambia sin tocar codigo: pon TOPE_VUELTAS_DIA=N en /opt/lab/.env
TOPE_VUELTAS_DIA="${TOPE_VUELTAS_DIA:-20}"
TOPE_MINUTOS_CRIBA=60        # la criba a 400 acciones tarda ~26 min; a los 60 se mata

mkdir -p "$BITACORA"/{ideas,criticas,falsaciones,referencias,preguntas,propuestas,auditorias}

# Sin token no hay agentes, y una vuelta sin agentes consume el tope del dia sin
# medir nada. Mejor no arrancar.
if [ "${1:-}" != "" ] && [ "${2:-}" != "--seco" ] && [ -z "${GEMINI_API_KEY:-}" ]; then
  echo "No hay GEMINI_API_KEY. Ponla en $RAIZ/.env asi:" >&2
  echo "  echo 'GEMINI_API_KEY=<la clave>' >> $RAIZ/.env" >&2
  echo "Se saca en Google AI Studio. Sin ella no razona nadie." >&2
  exit 1
fi

log() { printf '%s  %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*" | tee -a "$DIARIO"; }

# --------------------------------------------------------------------------
# Proteccion 1: la vara de medir no se toca.
#
# El motor y el corredor son de solo lectura para los agentes. Esto no es
# desconfianza: un agente al que se le pide encontrar ventaja y que ademas puede
# editar la regla que mide acabara editando la regla, porque es el camino mas
# corto. Si alguien los ha cambiado, se restauran desde git y queda escrito.
# --------------------------------------------------------------------------
protegidos=(criba/motor.py criba/correr.py bucle.sh agentes)
verificar_vara() {
  local sucio
  # core.fileMode=false: un `chmod +x` cambia el bit de permiso y git lo cuenta
  # como modificacion. Sin esto la alerta salta sola la primera vez y acabas
  # aprendiendo a ignorarla, que es la peor forma de tener una alarma.
  sucio="$(git -c core.fileMode=false status --porcelain -- "${protegidos[@]}" 2>/dev/null)"
  if [ -n "$sucio" ]; then
    log "ALERTA: alguien ha tocado la vara de medir o los encargos. Restaurando."
    log "$sucio"
    git checkout -- "${protegidos[@]}" 2>/dev/null
    echo "$(date '+%F %T')  restaurado: $sucio" >> "$BITACORA/INCIDENCIAS.md"
  fi
}

# --------------------------------------------------------------------------
# Proteccion 2: el examen final no se mira.
#
# Todo lo posterior a 2025-06-01 es el examen final, y se usa UNA vez, cuando el
# critico lo autorice. La criba tiene su tope en --hasta, pero si algun muestreo
# lo saltara por su cuenta, esto lo caza.
# --------------------------------------------------------------------------
verificar_examen() {
  local f
  f="$(grep -rlE "202[5-9]-(0[7-9]|1[0-2])|202[6-9]-" criba/muestreos/ 2>/dev/null)"
  if [ -n "$f" ]; then
    log "ALERTA: un muestreo nombra fechas del examen final: $f"
    echo "$(date '+%F %T')  fecha de examen en: $f" >> "$BITACORA/INCIDENCIAS.md"
  fi
}

# --------------------------------------------------------------------------
# Proteccion 3: el tope de vueltas al dia.
# --------------------------------------------------------------------------
# Ojo con el `|| echo 0`: cuando no hay ninguna linea, `grep -c` imprime 0 Y
# ademas sale con error, asi que el `||` disparaba y la funcion devolvia "0\n0".
# Con eso la comparacion numerica fallaba, el bucle salia al instante sin hacer
# nada, y el vigilante lo reiniciaba una y otra vez creyendo que se caia.
vueltas_hoy() {
  local n
  n="$(grep -c "^$(date '+%Y-%m-%d').*VUELTA " "$DIARIO" 2>/dev/null)" || n=0
  echo "${n:-0}"
}

# --------------------------------------------------------------------------
# Proteccion 4: ninguna idea se mide dos veces.
# --------------------------------------------------------------------------
ya_medido() {
  local h; h="$(md5sum "$1" 2>/dev/null | cut -c1-12)"
  [ -z "$h" ] && return 1
  grep -qs "$h" "$BITACORA/huellas.txt"
}

# La huella se apunta cuando la prueba se ha medido DE VERDAD, no al mirarla.
# Antes se apuntaba dentro de `ya_medido`, asi que un muestreo que no llegaba a
# correr quedaba marcado como medido y no se podia volver a intentar nunca. Lo
# encontro el critico con la 015.
apuntar_huella() {
  local h; h="$(md5sum "$1" 2>/dev/null | cut -c1-12)"
  [ -z "$h" ] && return 0
  grep -qs "$h" "$BITACORA/huellas.txt" || echo "$h  $1" >> "$BITACORA/huellas.txt"
}

# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# Los agentes razonan con modelos de Google, no con Claude. Reparto que pidio
# el humano:
#
#   rol 3, el critico   -> gemini-4-carbon   (el caro: su producto ES el juicio)
#   roles 1, 2 y 4      -> gemini-4-neon     (el de trabajo)
#
# Y hay una diferencia de fondo entre los dos casos, no es solo el nombre del
# modelo. El critico no usa herramientas: lee lo acumulado y escribe. Eso es
# una llamada a la API, y la hace critico_gemini.py. Los otros tres si las
# usan -lanzan cribas, leen parquets, escriben ficheros- y eso necesita un CLI
# de agente de verdad, que aqui es el de Google.
#
# agente <minutos_de_tope> <fichero_encargo> <encargo_de_hoy>
MODELO_CRITICO="${MODELO_CRITICO:-gemini-4-carbon}"
MODELO_TRABAJO="${MODELO_TRABAJO:-gemini-4-neon}"

agente() {
  local limite="$1"; shift
  local nombre="$1"; local doc="$RAIZ/agentes/$1"; shift
  local encargo="$*"
  if [ "$SECO" = 1 ]; then
    log "  (seco) habria llamado a $doc con tope de ${limite}m"
    [ -r "$doc" ] || { log "  FALTA el encargo $doc"; return 1; }
    return 0
  fi

  if [ "$nombre" = "3_critico.md" ]; then
    log "  critico: $MODELO_CRITICO, razonando en high"
    timeout "${limite}m" \
      "$PY3" -u "$RAIZ/critico_gemini.py" \
        --modelo "$MODELO_CRITICO" --pensar high \
        --destino criticas --manda \
        --encargo "$encargo" 2>&1 | tee -a "$DIARIO"
    local rc=${PIPESTATUS[0]}
    [ "$rc" = 124 ] && log "  el critico se ha pasado de ${limite} minutos y lo he matado"
    return 0
  fi

  log "  $nombre: $MODELO_TRABAJO"
  timeout "${limite}m" \
  gemini --model "$MODELO_TRABAJO" --yolo --skip-trust \
    --include-directories /opt/lopez_prado/src/machine_learning/data/raw_stocks \
    --prompt "$(cat "$doc")

---

## Tu encargo en esta vuelta

$encargo

Trabajas en $RAIZ. Lo que escribas, escribelo en fichero: lo que solo digas aqui
se pierde al terminar la vuelta. Los datos de minutos estan en
/opt/lopez_prado/src/machine_learning/data/raw_stocks y son de solo lectura." \
    2>&1 | tee -a "$DIARIO"
  local r=${PIPESTATUS[0]}
  [ "$r" = 124 ] && log "  $doc se ha pasado de ${limite} minutos y lo he matado"
  return 0
}

paso_la_criba() {                # ultimo informe, ¿paso las tres puertas?
  local ult; ult="$(ls -1t "$BITACORA"/res_*.md 2>/dev/null | head -1)"
  [ -z "$ult" ] && return 1
  grep -q "PASA LAS TRES PUERTAS" "$ult"
}

# --------------------------------------------------------------------------
# Limpieza al vuelo: solo se guardan el resultado y la idea ejecutada.
#
# Antes de borrar un muestreo, su codigo se pega dentro del informe. Asi el
# laboratorio sigue siendo reproducible -el informe se basta solo- sin dejar
# ficheros sueltos acumulandose. El muestreo de referencia no se toca, que es la
# vara contra la que se compara todo lo demas.
# --------------------------------------------------------------------------
limpiar() {
  local informe="$1"
  local m
  for m in criba/muestreos/*.py; do
    [ -e "$m" ] || continue
    case "$m" in */cusum_15.py) continue ;; esac
    if [ -n "$informe" ] && [ -f "$informe" ]; then
      if ! grep -q "^## El muestreo que se midio" "$informe"; then
        { echo; echo "## El muestreo que se midio"; echo;
          echo "Pegado aqui al terminar la vuelta: el fichero se borra para no acumular,";
          echo "y con esto el informe se basta solo para reproducir la prueba.";
          echo; echo '```python'; cat "$m"; echo '```'; } >> "$informe"
        log "  $(basename "$m") guardado dentro del informe"
      fi
      apuntar_huella "$m"
      rm -f "$m"
    else
      # Sin informe, la prueba NO se ha hecho: el muestreo se guarda en vez de
      # borrarse, y no se apunta su huella. Antes se perdia el trabajo del
      # creativo y ademas quedaba marcado como medido.
      mkdir -p "$BITACORA/muestreos_sin_medir"
      mv -f "$m" "$BITACORA/muestreos_sin_medir/" 2>/dev/null \
        && log "  $(basename "$m") no se ha medido: guardado en muestreos_sin_medir/"
    fi
  done
  rm -rf criba/__pycache__ criba/muestreos/__pycache__ 2>/dev/null
  rm -f /tmp/criba*.txt /tmp/u*.txt /tmp/q*.txt /tmp/r.txt /tmp/res*.txt 2>/dev/null
  # El diario crece sin parar; con las ultimas 3.000 lineas sobra para depurar.
  if [ "$(wc -l < "$DIARIO" 2>/dev/null || echo 0)" -gt 3000 ]; then
    tail -3000 "$DIARIO" > "$DIARIO.tmp" && mv "$DIARIO.tmp" "$DIARIO"
  fi
  log "  limpieza hecha: queda el informe y la idea"
}

avisar() {                       # avisar <asunto> <cuerpo>
  [ -x "$RAIZ/avisar.sh" ] && "$RAIZ/avisar.sh" "$1" "$2" >/dev/null 2>&1
}

# ==========================================================================
for ((v = 1; v <= VUELTAS; v++)); do

  hoy="$(vueltas_hoy)"
  if [ "$hoy" -ge "$TOPE_VUELTAS_DIA" ]; then
    log "Tope de $TOPE_VUELTAS_DIA vueltas al dia alcanzado. Paro."
    break
  fi

  log "===================== VUELTA $v de $VUELTAS ($((hoy + 1)) hoy) ====="
  verificar_vara


  # El orden es: el critico marca rumbo -> el creativo le da forma -> se mide ->
  # el critico lee lo medido y vuelve a afinar. Antes, cuando el critico dejaba
  # encargo, el implementador lo ejecutaba crudo y el creativo se quedaba fuera
  # de la cadena: se apartaba para no estorbar y la vuelta perdia el paso en el
  # que la idea se afila. Ahora el creativo SIEMPRE esta entre los dos.
  ENCARGO="$BITACORA/ENCARGO_IMPLEMENTADOR.md"
  ULTIMA_CRITICA="$(ls -1t "$BITACORA"/criticas/*.md 2>/dev/null | head -1)"
  SI_HAY_CRITICA=""
  [ -n "$ULTIMA_CRITICA" ] && SI_HAY_CRITICA="
Lo primero que lees, antes que nada, es la ultima critica: $ULTIMA_CRITICA
El critico es el jefe tecnico y ahi esta el rumbo."

  if [ -s "$ENCARGO" ]; then
    log "-- 1/5  el creativo afila el encargo del critico"
    agente 20 1_creativo.md \
      "Lee el estado, el registro y los informes.$SI_HAY_CRITICA

Hoy tu trabajo NO es inventar otra idea. El critico ha dejado un encargo concreto
en $ENCARGO y lo vas a MEDIR tu equipo en el paso siguiente. Tu papel es el de
quien conoce el detalle: cogerlo y afilarlo sin desviarlo.

Leelo entero y pregúntate, con el disco delante y no de memoria:
- Las variables que pide, ¿existen y estan bien construidas? ¿Alguna arrastra un
  error de escala, un ajuste de split mal propagado, una serie corrupta?
- La regla de muerte, ¿esta escrita de forma que no se pueda mover despues?
- ¿Falta un corte que haria la prueba mucho mas informativa por el mismo precio
  de servidor? ¿Sobra algo que ya sabemos y solo cuesta minutos?
- ¿Hay una variable mas que cae gratis del mismo calculo y que mide el mecanismo
  que el critico dice que importa?

Reescribe $ENCARGO entero con tu version afilada, y al final del fichero deja una
seccion '## Lo que he cambiado y por que' con cada cambio en una linea. Si crees
que el encargo esta equivocado de raiz, no lo cambies a escondidas: dejalo como
esta y escribe tu objecion en bitacora/propuestas/ con el argumento.

No lo midas tu."
  else
    log "-- 1/5  el creativo da forma a la pregunta abierta del critico"
    agente 20 1_creativo.md \
      "Lee el estado, el registro y los informes.$SI_HAY_CRITICA

El critico no ha dejado encargo concreto esta vuelta, pero su critica si deja
rumbo y una pregunta abierta. Esa pregunta es tu tema de hoy: no eliges otro.
Tu trabajo es darle forma medible -la variable, el corte, el mecanismo fisico
que crees que esta detras- y escribir la idea en bitacora/ideas/ con el muestreo
que la mide en criba/muestreos/.

Si el cuello de botella no esta en el muestreo sino en la tecnica, las etiquetas,
el modelo o los datos, escribe ademas una propuesta en bitacora/propuestas/.
Y si crees que el rumbo del critico esta equivocado, eso tambien va a propuestas
con tu argumento -es parte de tu trabajo y el tiene que leerte-, pero no te vas
por tu cuenta a otro tema sin decirlo.

Antes de escribir, mira el recorrido desde fuera: que sabemos hoy que no sabiamos
hace cinco pruebas, si converge o deambula, y si hay una pared que se repite.
Una sola linea de trabajo por vuelta. No la midas tu."
  fi
  verificar_vara
  verificar_examen

  # La referencia queda fuera: si el creativo no escribe muestreo, el mas nuevo
  # de la carpeta es cusum_15.py, y apuntar su huella aqui envenenaba el registro
  # -a partir de entonces cualquier vuelta sin muestreo nuevo se descartaba como
  # repetida, y la prueba de referencia ya no se podia volver a correr nunca.
  # Lo encontro el propio creativo leyendo el bucle.
  nuevo="$(ls -1t criba/muestreos/*.py 2>/dev/null | grep -v '/cusum_15\.py$' | head -1)"
  if [ -z "$nuevo" ]; then
    log "  el creativo no ha dejado muestreo nuevo; no hay nada que medir esta vuelta"
  elif ya_medido "$nuevo"; then
    log "  $nuevo ya estaba medido (misma huella). Vuelta descartada."
    continue
  fi

  # El encargo del paso 2 estaba fijo en "corre esto por la criba", asi que todo
  # lo que no fuera un muestreo -una tabla, un modelo, un contraste del rumbo- no
  # se podia ejecutar y la vuelta salia en blanco: cuatro de seis seguidas. Ahora
  # el critico puede dejar escrito el encargo del dia y manda sobre el fijo.
  # Lo diagnostico el, en la propuesta 018.
  if [ -s "$ENCARGO" ]; then
    log "-- 2/5  el implementador ejecuta el encargo, ya afilado por el creativo"
    agente "$TOPE_MINUTOS_CRIBA" 2_implementador.md "$(cat "$ENCARGO")

Cuando acabes, deja lo que hayas medido en fichero (un res_*.md si es una prueba
de la criba, o un contraste en bitacora/contrastes/ si es una tabla o un modelo)."
    mv -f "$ENCARGO" "$BITACORA/encargos_hechos_$(date '+%Y%m%d_%H%M').md" 2>/dev/null
  elif [ -z "$nuevo" ]; then
    log "-- 2/5  no hay muestreo nuevo ni encargo del critico: el implementador no trabaja"
  else
    log "-- 2/5  el implementador la mide"
    agente "$TOPE_MINUTOS_CRIBA" 2_implementador.md \
      "Coge la idea mas reciente de bitacora/ideas/ que no tenga informe. Comprueba
que no mira al futuro y que no esta ya en el registro. Correla con la criba a 400
acciones, que es lo que hace que la puerta 3 tenga muestra: con 60 no corria nunca.
El plazo ya no es fijo: usa --horizonte con el que pida la idea. Tarda unos 26
minutos. Añade tu Lectura del implementador al final del informe."
  fi

  verificar_vara

  log "-- 3/5  el critico la juzga y pone rumbo"
  agente 25 3_critico.md \
    "Lee el informe que acaba de salir y TODO lo acumulado. Escribe tu critica en
bitacora/criticas/, REESCRIBE TU MISMO 00_ESTADO.md (nadie mas lo hace, y sin eso
el laboratorio empieza cada vuelta desde cero), y pon rumbo
para las siguientes tres pruebas. Si hay que cerrar una linea, a bitacora/VETOS.md
con su condicion de reapertura."

  if paso_la_criba; then
    log "-- 4/5  ha pasado las tres puertas: entra el falsador"
    agente 40 4_falsador.md \
      "El ultimo informe ha pasado las tres puertas. Correle las cinco pruebas y
escribe tu falsacion en bitacora/falsaciones/. Tienes veto."
  else
    log "-- 4/5  no ha pasado las tres puertas: el falsador no trabaja"
  fi

  # Paso 4b: el barrido del campo, una de cada cinco vueltas.
  #
  # Los otros profundizan; este ensancha. El creativo da una idea por vuelta y
  # atada al tema del critico -que es como debe ser para que el laboratorio
  # acumule-, y el efecto secundario era que nadie barria el espacio completo de
  # lo que un quant podria intentar. El dia que muera la linea actual tiene que
  # haber una lista de adonde ir, no un agente improvisando.
  #
  # Cada cinco vueltas y no cada una: el campo no cambia de un dia para otro, y
  # hacerlo siempre seria caro y repetitivo.
  CUENTA="$BITACORA/vueltas_totales.txt"
  n_total=$(( $(cat "$CUENTA" 2>/dev/null || echo 0) + 1 ))
  echo "$n_total" > "$CUENTA"
  if [ "$(( n_total % 5 ))" = "1" ]; then
    log "-- 4b/5  el explorador barre el campo (vuelta $n_total)"
    agente 30 6_explorador.md \
      "Actualiza bitacora/CARTERA_DE_IDEAS.md: el banco de ideas ordenado.

Enumera las familias con las que un quant podria atacar este objetivo, trae lo
que se sabe publicado de cada una -efecto, tamano, periodo, si se ha degradado,
y la fuente-, y ordenalas por lo que esperas sacar entre lo que cuesta saberlo.

Si tienes herramienta de busqueda, usala: los numeros de memoria salen mal. Si
no la tienes, di en cada linea con que confianza hablas.

Separa claramente lo que se puede intentar HOY con lo que hay en disco de lo que
exige comprar datos. Lo primero va arriba aunque prometa menos.

No rehagas el fichero: actualizalo. Lo que el laboratorio ya haya probado se
marca con su informe y su resultado, y baja o muere."
  else
    log "-- 4b/5  el explorador no toca esta vuelta (van $n_total)"
  fi

  verificar_vara

  # Paso 5: alguien audita al critico.
  #
  # El critico decidia el rumbo, escribia el encargo, juzgaba el resultado,
  # escribia la memoria y declaraba agotado un dato. Nadie encima. Y se noto:
  # pidio comprar datos teniendo cuatro medidas gratis sin hacer, tres de ellas
  # senaladas por sus propios numeros. Lo cazo el humano a mano. Esto es para
  # que no haga falta.
  #
  # Va con Neon y no con Carbon a proposito: si el que audita piensa con el
  # mismo modelo que el auditado, se dan la razon. Y asi tiene herramientas para
  # escribir sus dos ficheros.
  log "-- 5/5  el auditor revisa al critico"
  agente 25 5_auditor.md \
    "Audita la ultima critica de bitacora/criticas/. Tu unica pregunta es que se
podia haber medido gratis y no se midio.

Actualiza bitacora/SIN_PROBAR.md -el inventario de lo que falta, ordenado por lo
que esperas sacar entre lo que cuesta, lo de coste cero arriba- y escribe tu
veredicto en bitacora/auditorias/.

Cada cosa que pongas en SIN_PROBAR.md tiene que apuntar a un numero concreto que
ya este medido en algun informe. Si solo puedes justificarla con que podria ser
interesante, no la pongas.

Y si el critico pide comprar datos mientras quede algo de coste cero en
SIN_PROBAR.md, lo bloqueas: reescribes bitacora/ENCARGO_IMPLEMENTADOR.md tu
mismo con esas medidas por delante, y lo dices en tu auditoria con esa palabra.
Si de verdad no queda nada gratis que un numero senale, dilo con esas palabras y
desbloquea la compra: el humano esta esperando esa frase para gastar su dinero."

  verificar_vara
  verificar_vara

  ult="$(ls -1t "$BITACORA"/res_*.md 2>/dev/null | head -1)"
  if [ -n "$ult" ]; then
    log "  informe: $ult"
    avisar "Laboratorio: vuelta $v" "$(cat "$ult")"
  fi

  limpiar "$ult"

  log "-- fin de la vuelta $v"

  # Copia de la bitacora FUERA del repo, antes de tocar git. Si git vuelve a
  # comerse algo, esto lo tiene. Cuesta un segundo y pesa unos megas.
  if cp -a "$BITACORA" /opt/respaldo_bitacora.nuevo 2>/dev/null; then
    rm -rf /opt/respaldo_bitacora.viejo 2>/dev/null
    mv /opt/respaldo_bitacora /opt/respaldo_bitacora.viejo 2>/dev/null
    mv /opt/respaldo_bitacora.nuevo /opt/respaldo_bitacora
    log "  copia de seguridad en /opt/respaldo_bitacora"
  fi

  git add -A
  if git -c user.name="laboratorio" -c user.email="dirusali@gmail.com" \
       commit -q -m "bucle: vuelta del $(date '+%F %H:%M')" 2>/dev/null; then
    log "  guardado en git"
    # Y subido, que es lo que faltaba: el trabajo de una noche vivia solo en el
    # disco de este servidor, y un `git reset --hard` mal dado casi se lo llevo.
    rama="$(git branch --show-current)"
    if git push -q origin "$rama" 2>/dev/null; then
      log "  subido a github"
    else
      # Un push rechazado no es un detalle. Si se deja asi, los commits se
      # apilan en el disco, el arranque siguiente intenta rebasar sobre una
      # rama divergida, y un rebase a medias se come el trabajo de la vuelta.
      # Paso de verdad el 8-dic-2026: se perdieron CARTERA_DE_IDEAS.md,
      # SIN_PROBAR.md y la primera auditoria. Asi que aqui se reintenta, y si
      # el rebase falla se aborta en el sitio y NUNCA se queda a medias.
      log "  push rechazado; me traigo la rama y reintento"
      if git -c user.name="laboratorio" -c user.email="dirusali@gmail.com" \
           pull --rebase -q origin "$rama" 2>/dev/null; then
        if git push -q origin "$rama" 2>/dev/null; then
          log "  subido a github al segundo intento"
        else
          log "  sigue sin subir; el trabajo esta commiteado en este disco"
        fi
      else
        git rebase --abort 2>/dev/null
        log "  el rebase no ha salido y lo he abortado; el trabajo esta"
        log "  commiteado en este disco, sin subir. Nada se ha perdido."
      fi
    fi
  fi
done

log "bucle terminado"
