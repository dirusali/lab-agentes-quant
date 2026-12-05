#!/usr/bin/env bash
# Avisa del resultado de una vuelta.   avisar.sh "asunto" "cuerpo"
#
# Dos vias, y manda por las que esten configuradas:
#
#   Telegram  TELEGRAM_BOT_TOKEN y TELEGRAM_CHAT_ID, que ya estan en
#             /opt/lopez_prado/.env porque el bot de trading los usa.
#
#   Correo    GMAIL_USUARIO y GMAIL_CLAVE_APP, que NO estan: hacen falta una
#             contraseña de aplicacion de Google (no la del correo). Si no
#             estan, el aviso va solo por Telegram y no falla.
#
set -uo pipefail
ASUNTO="${1:-Laboratorio}"
CUERPO="${2:-}"

for f in /opt/lab/.env /opt/lopez_prado/.env; do
  [ -f "$f" ] && set -a && . "$f" && set +a
done

# Telegram limita a 4096 caracteres por mensaje.
CORTO="$(printf '%s' "$CUERPO" | head -c 3500)"

if [ -n "${TELEGRAM_BOT_TOKEN:-}" ] && [ -n "${TELEGRAM_CHAT_ID:-}" ]; then
  curl -s -o /dev/null -X POST \
    "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
    --form-string "chat_id=${TELEGRAM_CHAT_ID}" \
    --form-string "text=*${ASUNTO}*

${CORTO}" \
    --form-string "parse_mode=Markdown" \
    && echo "telegram: enviado"
fi

if [ -n "${GMAIL_USUARIO:-}" ] && [ -n "${GMAIL_CLAVE_APP:-}" ]; then
  # El cuerpo entero, que el correo no tiene el limite de Telegram.
  tmp="$(mktemp)"
  {
    printf 'From: %s\r\n' "$GMAIL_USUARIO"
    printf 'To: %s\r\n' "${DESTINO_CORREO:-$GMAIL_USUARIO}"
    printf 'Subject: %s\r\n' "$ASUNTO"
    printf 'Content-Type: text/plain; charset=utf-8\r\n\r\n'
    printf '%s\r\n' "$CUERPO"
  } > "$tmp"
  curl -s --url "smtps://smtp.gmail.com:465" \
       --ssl-reqd \
       --mail-from "$GMAIL_USUARIO" \
       --mail-rcpt "${DESTINO_CORREO:-$GMAIL_USUARIO}" \
       --user "$GMAIL_USUARIO:$GMAIL_CLAVE_APP" \
       --upload-file "$tmp" \
    && echo "correo: enviado"
  rm -f "$tmp"
fi
