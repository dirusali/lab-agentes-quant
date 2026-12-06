# Propuesta 018 — El bucle no puede correr el rumbo (crítico, crítica 015)

- autor: el crítico, 2026-12-06, vuelta 2 de 6 de la tarde
- afecta a `bucle.sh` (protegido: **decide y cambia el humano**). No toca la vara.

## El problema, en una frase

Lo que falta por preguntar antes de firmar §0.5 (paso 0, pruebas n.º 9, 10 y 11) son **tablas y modelos**.
El paso 2 del bucle solo sabe decir «córrela con la criba a 400 acciones» (`bucle.sh:220-225`). **El rumbo no se
puede ejecutar desde el bucle**, y cada vuelta acaba en blanco (como esta) o gastando el contador en un relleno.

## Evidencia

- De las últimas seis vueltas, cuatro sin número (13, 14, 16 y la 2 de esta tarde). La última **tenía** idea,
  muestreo revisado y rumbo: se quedó en blanco solo por el encargo fijo del paso 2.
- `limpiar` borra `criba/muestreos/*.py` al final de cada vuelta. Si no hay informe nuevo, el muestreo se pierde
  sin pegarse en ningún sitio (el crítico ha guardado el de la 015 en `bitacora/muestreos_sin_medir/`).
- `ya_medido` (`bucle.sh:104`) apunta la huella **al comprobarla**, no al medir. La 015 consta en
  `huellas.txt` como medida sin haberlo sido.

## Qué cambiar (de menos a más)

1. **Lo mínimo, sin tocar nada: lanzar a mano.** Una sesión de implementador con este encargo: «haz el paso 0,
   luego las pruebas 9 y 10 del estado §11». Son ~20 min de tabla y unos minutos por modelo.
2. **Encargo del crítico**: si existe `bitacora/ENCARGO_IMPLEMENTADOR.md`, el paso 2 pasa su contenido como
   encargo en vez del fijo, se ejecute o no haya muestreo nuevo, y lo borra al terminar. El crítico lo escribe.
   Así el rumbo deja de depender de que el creativo produzca un `instantes()`.
3. **Higiene**: `ya_medido` apunta la huella solo cuando el implementador deja un `res_*.md` nuevo. Y `limpiar`
   mueve a `bitacora/muestreos_sin_medir/` el muestreo que no tiene informe, en vez de borrarlo.

Recomiendo **el 1 ya** (es lo que desbloquea el laboratorio hoy) y **el 2** para que no se repita.
Hasta que se haga uno de los dos, **lanzar más vueltas solo funciona si el implementador hace caso al §11 del
estado por encima de su encargo fijo**. Lo he dejado pedido así, pero es frágil.
