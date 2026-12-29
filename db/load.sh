#!/bin/sh
# Prepares the bundled database on every start. Safe to repeat: once both tables
# hold cards, they are left alone. Connection settings come from PG* variables.
set -eu
sql() { psql -X -q -v ON_ERROR_STOP=1 "$@"; }
count() { sql -Atc "SELECT COUNT(*) FROM $1" 2>/dev/null || echo 0; }

# The game's own user can only read, including any table created later.
sql -v pw="$READER_PASSWORD" <<'SQL'
SELECT 'CREATE ROLE date_night_reader LOGIN'
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'date_night_reader') \gexec
ALTER ROLE date_night_reader PASSWORD :'pw';
GRANT USAGE ON SCHEMA public TO date_night_reader;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO date_night_reader;
SQL

if [ "$(count date_night_spill_questions)" = 0 ] || [ "$(count date_night_sip_challenges)" = 0 ]; then
  sql -o /dev/null -f /db/date_night_complete_schema_and_seed.sql
  echo "Loaded the seed script."
fi
echo "Cards: $(count date_night_spill_questions) Spill, $(count date_night_sip_challenges) Sip"
