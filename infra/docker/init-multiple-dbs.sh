#!/bin/bash
# Creates one database per service inside the single Postgres container.
set -euo pipefail
for db in auth_db user_db notebook_db note_db; do
  psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" <<-SQL
    SELECT 'CREATE DATABASE $db'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '$db')\gexec
SQL
done
echo "databases ready"
