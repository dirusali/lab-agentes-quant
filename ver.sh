#!/usr/bin/env bash
# Un vistazo al laboratorio, para el humano. Sin comandos que recordar.
#   /opt/lab/ver.sh
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1
B=bitacora

echo "================ EL LABORATORIO AHORA ================"
est="$(systemctl is-active lab.service 2>/dev/null)"
case "$est" in
  activating|active) echo "  TRABAJANDO ahora mismo" ;;
  *) echo "  parado entre tandas (el vigilante lo arranca en <30 min)" ;;
esac
echo "  vigilante: $(systemctl is-active lab.timer 2>/dev/null)"
echo "  vueltas hoy: $(grep -c "$(date '+%Y-%m-%d')" "$B/bucle.log" 2>/dev/null | head -1) lineas de hoy en el diario"
echo "  vueltas totales: $(cat "$B/vueltas_totales.txt" 2>/dev/null || echo '?')"

echo
echo "================ LO QUE HAY ESCRITO ================"
for f in "$B/CARTERA_DE_IDEAS.md:el banco de ideas, ordenado" \
         "$B/SIN_PROBAR.md:lo que falta por medir y es gratis" \
         "$B/00_ESTADO.md:la memoria del laboratorio" \
         "$B/ENCARGO_IMPLEMENTADOR.md:lo que se esta midiendo ahora"; do
  r="${f%%:*}"; d="${f#*:}"
  if [ -s "$r" ]; then
    printf "  SI   %-28s  %s  (%s, %s)\n" "$(basename "$r")" "$d" \
      "$(date -r "$r" '+%d %b %H:%M')" "$(wc -c < "$r" | tr -d ' ') bytes"
  else
    printf "  --   %-28s  %s  (todavia no)\n" "$(basename "$r")" "$d"
  fi
done

echo
echo "  informes:    $(ls -1 "$B"/res_*.md 2>/dev/null | wc -l | tr -d ' ')   ultimo: $(ls -1t "$B"/res_*.md 2>/dev/null | head -1 | xargs -r basename)"
echo "  criticas:    $(ls -1 "$B"/criticas/*.md 2>/dev/null | wc -l | tr -d ' ')"
echo "  auditorias:  $(ls -1 "$B"/auditorias/*.md 2>/dev/null | wc -l | tr -d ' ')"

echo
echo "================ ULTIMOS PASOS ================"
grep -E '^\S+ \S+  (--|=====)' "$B/bucle.log" 2>/dev/null | tail -12

echo
echo "================ FALLOS DE HOY ================"
fallos="$(grep -iE 'error|Traceback|SyntaxError|se ha pasado de|no he podido' "$B/bucle.log" 2>/dev/null | grep "$(date '+%Y-%m-%d')" | tail -5)"
[ -n "$fallos" ] && echo "$fallos" || echo "  ninguno"

echo
echo "Para verlo en directo:  tail -f /opt/lab/bitacora/bucle.log"
