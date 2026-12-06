#!/usr/bin/env bash
# Una sola vez: poner al dia 00_ESTADO.md con todo lo aprendido hasta hoy.
#
# El estado seguia siendo el documento de septiembre, byte por byte, mientras el
# laboratorio hacia nueve pruebas y escribia nueve criticas y catorce propuestas.
# El encargo del critico decia "di que linea hay que reescribir" -decirlo, no
# escribirlo-, asi que no lo escribia nadie y cada vuelta empezaba casi de cero.
# Ya esta arreglado para adelante; esto es la deuda hacia atras.
set -u
RAIZ=/opt/lab
cd "$RAIZ" || exit 1
[ -f "$RAIZ/.env" ] && . "$RAIZ/.env"
: "${CLAUDE_CODE_OAUTH_TOKEN:?falta el token}"
export CLAUDE_CODE_OAUTH_TOKEN

REG="$RAIZ/bitacora/consolidacion.log"
echo "=== consolidacion arrancada $(date '+%F %T') ===" >> "$REG"

timeout 45m claude -p "$(cat "$RAIZ/agentes/3_critico.md")

---

## Tu encargo en esta vuelta: una sola cosa, y es la mas importante que has hecho

\`00_ESTADO.md\` no se ha tocado desde que se escribio. Sigue siendo el documento
de partida de septiembre mientras el laboratorio ha hecho nueve pruebas, nueve
criticas tuyas y catorce propuestas. El resultado es que cada vuelta empieza casi
de cero: el creativo lee un estado que no sabe nada de lo que has averiguado tu.

Hoy no juzgas ninguna prueba nueva. **Reescribes \`00_ESTADO.md\` entero**, como si
se hubiera ido escribiendo vuelta a vuelta desde la primera. Es la memoria del
laboratorio y a partir de ahora la mantienes tu en cada vuelta.

### Lee antes, de verdad y entero

- \`bitacora/00_HISTORIAL.md\` -los informes completos, en orden-
- tus nueve criticas en \`bitacora/criticas/\`
- las catorce propuestas en \`bitacora/propuestas/\` y los vetos en \`VETOS.md\`
- \`registro_pruebas.csv\` y las salidas de \`bitacora/contrastes/\`
- el \`00_ESTADO.md\` actual: lo que siga siendo cierto se queda

### Que tiene que tener el estado nuevo

Lo de siempre -objetivo en numeros, donde estamos, como se prueba, las trampas-
y ademas estas cuatro cosas, que son las que faltan:

1. **Lo medido, con su numero y de donde sale.** Una linea por hallazgo. Si una
   frase del estado viejo la han desmentido tus mediciones, la corriges; no la
   dejes conviviendo con la nueva.
2. **El recorrido: que sabemos hoy que no sabiamos hace nueve pruebas.** Esto es
   lo mas valioso del fichero. Si varias pruebas han muerto en el mismo sitio por
   la misma razon, eso no son N fracasos: es **un hallazgo**, y probablemente dice
   mas del mercado que cualquier exito que hubieramos tenido. Nombralo, escribe
   que implica fisicamente, y di cual es la salida -el experimento que lo rompe, o
   cerrar la familia y cambiar de eje-.
3. **El mapa de ejes.** Dinero, precio, tiempo, aceleracion, acumulacion,
   estructura. Cual se ha tocado, con que resultado, y cual no ha tocado nadie.
   Sin ese mapa el creativo propone a ciegas.
4. **La pregunta abierta de ahora mismo.** Una sola, la que mandan los numeros.

### Como

Lenguaje llano, sin jerga, como el resto del documento. **Que se lea en tres
minutos**: si para contarlo necesitas veinte paginas, no lo has entendido. Borra
lo que haya quedado obsoleto en vez de apilar; un estado que solo crece deja de
leerse, y entonces es como no tenerlo. Y no inventes ni un numero: todo lo que
pongas tiene que estar en un informe o en un contraste, y se cita de donde sale.

Trabajas en $RAIZ. Escribe en fichero: lo que solo digas aqui se pierde." \
  --permission-mode acceptEdits \
  --allowedTools "Bash,Read,Write,Edit,Glob,Grep" \
  --add-dir "$RAIZ" \
  >> "$REG" 2>&1

echo "=== claude termino con $? a las $(date '+%F %T') ===" >> "$REG"

git add -A
git -c user.email=lab@local -c user.name=laboratorio \
    commit -q -m "estado: consolidado con las nueve pruebas, las criticas y las propuestas" 2>/dev/null
GIT_TERMINAL_PROMPT=0 timeout 90 git push -q origin HEAD:lab/en-marcha >> "$REG" 2>&1
echo "=== subido, fin $(date '+%F %T') ===" >> "$REG"
