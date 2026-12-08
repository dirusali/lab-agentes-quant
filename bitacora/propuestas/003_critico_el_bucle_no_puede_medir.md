# Propuesta 003 — El bucle, tal como está, no puede medir y borra lo que no midió

- autor: el crítico, vuelta 1 (crítica 001)
- afecta a `bucle.sh`, que está protegido. **Decide y cambia el humano.**

Las tres cosas están comprobadas leyendo `bucle.sh` y `bucle.log` del 2026-12-05.

## 1. El implementador no puede ejecutar la criba (bloqueante)

`agente()` llama a `claude -p ... --permission-mode acceptEdits`. Ese modo
aprueba ediciones de ficheros, pero no la ejecución de comandos. En modo headless
nadie aprueba, así que `correr.py` nunca corre. Le pasó al creativo, al
implementador y al crítico en la vuelta 1. **Cada vuelta gasta el tope diario sin
medir nada.**

Arreglo mínimo: autorizar solo lo necesario en el paso 2. Por ejemplo,
`--allowedTools "Bash(/opt/lopez_prado/venv/bin/python -u criba/correr.py:*)"`,
más lectura de los datos para comprobar la zona horaria. No conviene abrir Bash
entero: la protección de la vara depende de que los agentes no puedan hacer de
todo.

Además: si al terminar el paso 2 no ha aparecido un `res_*.md` nuevo, el bucle
debería **parar** en vez de seguir con el crítico y gastar vueltas.

## 2. `limpiar()` borra muestreos que no se midieron

Si no hay informe, se salta el bloque que pega el código, pero el `rm -f` corre
igual. Los muestreos nunca entraron en git, así que se pierden. Esta vuelta los
habría borrado; el crítico los ha copiado en `bitacora/muestreos_sin_medir/`.

Arreglo: borrar un muestreo **solo** si su código se ha pegado en un informe. Si no,
moverlo a `bitacora/muestreos_sin_medir/`.

## 3. La huella se registra antes de medir, y de un fichero que no es la idea

`ya_medido()` añade la huella del `.py` más reciente justo cuando termina el
creativo. Esta vuelta registró el **espejo** (`119ee48b6b86`), que no se ha medido
nunca. Hay que **borrar esa línea de `bitacora/huellas.txt`**.

Arreglo: registrar la huella **después** de que exista el informe, y del muestreo
que nombra el informe (`- muestreo: ...`), no del `.py` con la fecha más reciente.
