#!/usr/bin/env bash
# Runs every Bruno request in this folder against the TELL API.
#
#   ./run-api-tests.sh           start a throwaway backend (temp SQLite, fake LLM, no Google sign-in),
#                                apply the Alembic migrations, run the collection, stop the backend
#   ./run-api-tests.sh --live    run against the backend already running at $BASE_URL (default http://localhost:8000)
#
# The collection cleans up after itself: every create is followed by an update and a delete,
# and the "99 After" folder checks that the word/song/score counts are what they were at the start.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND="$HERE/../tell-backend"
export PATH="$HOME/.local/bin:$PATH"

[ -d "$HERE/node_modules/@usebruno/cli" ] || (cd "$HERE" && npm install --silent)

run_collection() {
  cd "$HERE"
  npx --no-install bru run -r --env local --env-var "baseUrl=$1" "${@:2}"
}

if [ "${1:-}" = "--live" ]; then
  shift
  run_collection "${BASE_URL:-http://localhost:8000}" "$@"
  exit $?
fi

PORT="${PORT:-8765}"
TMP="$(mktemp -d)"
LOG="$TMP/backend.log"
PID=""
cleanup() {
  [ -n "$PID" ] && kill "$PID" 2>/dev/null && wait "$PID" 2>/dev/null || true
  rm -rf "$TMP"
}
trap cleanup EXIT

export TELL_DATABASE_URL="sqlite:///$TMP/api-test.db"
export TELL_LLM_MODE=fake
export TELL_GOOGLE_CLIENT_ID=""
export TELL_ALLOWED_EMAILS="[]"

cd "$BACKEND"
echo "▶ migrating a fresh database"
uv run --quiet alembic upgrade head >"$LOG" 2>&1 || { cat "$LOG"; exit 1; }

echo "▶ starting the backend on port $PORT"
uv run --quiet uvicorn tell_backend.main:app --host 127.0.0.1 --port "$PORT" >>"$LOG" 2>&1 &
PID=$!
for _ in $(seq 1 60); do
  curl -fs "http://127.0.0.1:$PORT/api/health" >/dev/null 2>&1 && break
  kill -0 "$PID" 2>/dev/null || { echo "backend failed to start:"; cat "$LOG"; exit 1; }
  sleep 0.5
done

echo "▶ running the Bruno collection"
set +e
run_collection "http://127.0.0.1:$PORT" "$@"
STATUS=$?
set -e
[ $STATUS -ne 0 ] && { echo; echo "── backend log ──"; tail -n 40 "$LOG"; }
exit $STATUS
