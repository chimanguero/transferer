#!/usr/bin/env bash
# Copia nocturna de la base (CU-10.05, RF10.6). Corre en el host, como root, con el
# timer de systemd: restic y su acceso al Drive viven ahí y no entran a ningún
# contenedor. restic cifra antes de que la copia salga del servidor (R20).
# Conserva 7 diarias, 4 semanales y 3 mensuales (ADR 0013). El resultado queda en
# EjecucionTarea; una falla da el aviso al administrador (ADR 0019).
#
# Variables (en el archivo de entorno de la unidad, sin secretos en el repositorio):
#   PRODUCCION   carpeta del compose de producción, por ejemplo /srv/transferer/produccion
#   RESTIC_ENV   archivo con RESTIC_REPOSITORY y RESTIC_PASSWORD_FILE; nunca una
#                contraseña en línea: se exporta al entorno de docker compose
#
# El script y el compose son root:root y nadie más los escribe: los corre root.
set -Eeuo pipefail

TAREA=copia_nocturna
INICIO=$(date -Is)
cd "${PRODUCCION:?Falta PRODUCCION}"

registrar() {
    docker compose run --rm --no-deps -T web python manage.py registrar_tarea \
        "$TAREA" "$@" --inicio "$INICIO" --fin "$(date -Is)"
}

fallo() {
    local linea=$1 codigo=$2
    trap - ERR
    registrar falla --error "Salió con código $codigo en la línea $linea." || true
    exit "$codigo"
}
trap 'fallo $LINENO $?' ERR

# El volcado lleva datos personales: archivo de root, borrado al salir
VOLCADO=$(mktemp --tmpdir transferer-copia.XXXXXX)
trap 'rm -f "$VOLCADO"' EXIT

set -a
# shellcheck source=/dev/null
. "${RESTIC_ENV:?Falta RESTIC_ENV}"
set +a

# Volcado con el superusuario de la base, por el socket local del contenedor. Se
# verifica antes de subirlo: un volcado cortado nunca entra a la retención
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' \
    >"$VOLCADO"
docker compose exec -T db pg_restore -l <"$VOLCADO" >/dev/null
restic backup --stdin --stdin-filename transferer.dump --tag base --quiet <"$VOLCADO"
restic forget --tag base --keep-daily 7 --keep-weekly 4 --keep-monthly 3 --prune --quiet

registrar correcta
