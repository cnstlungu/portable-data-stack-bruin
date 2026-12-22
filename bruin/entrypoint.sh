#!/bin/sh
set -e

# Substitute only the expected template variables into .bruin.yml
envsubst '${POSTGRES_USER} ${POSTGRES_PASSWORD} ${POSTGRES_HOST} ${POSTGRES_PORT} ${POSTGRES_DB} ${DUCKDB_FILE_PATH}' \
  < /bruin/bruin.yml.template > /bruin/.bruin.yml

git init .

if [ "$#" -gt 0 ]; then
  exec "$@"
fi

mkdir -p "$(dirname "$DUCKDB_FILE_PATH")"

# One asset at a time. Every asset writes the same DuckDB file, and DuckDB lets
# only one process hold it: with bruin's default 16 workers, an ingestr load
# could start while bruin itself had the file open for a SQL asset, and fail
# with "Could not set lock on file".
exec bruin run --workers 1 ./ecommerce/pipeline.yml
