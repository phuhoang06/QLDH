#!/usr/bin/env bash
# Chạy kiểm thử tích hợp trên Supabase local. Cùng lệnh cho máy dev và CI (C1).
# Cần Docker và Node. Dùng: scripts/integration.sh
set -euo pipefail

SUPABASE_CLI_VERSION="3.5.0" # ghim: khớp bản dùng ở CI
cd "$(dirname "$0")/.."
sb() { npx --yes "supabase@${SUPABASE_CLI_VERSION}" "$@"; }

trap 'sb stop >/dev/null 2>&1 || true' EXIT
sb stop >/dev/null 2>&1 || true
sb start

STATUS="$(sb status -o json)"
getkey() { python3 -c 'import json,sys; print(json.load(sys.stdin)[sys.argv[1]])' "$1" <<<"$STATUS"; }
export SUPABASE_URL="$(getkey API_URL)"
export SUPABASE_SERVICE_KEY="$(getkey SERVICE_ROLE_KEY)"
export SUPABASE_ANON_KEY="$(getkey ANON_KEY)"

cd reader
PY="${PYTHON:-python3}"
[ -x .venv/Scripts/python ] && PY=.venv/Scripts/python
[ -x .venv/bin/python ] && PY=.venv/bin/python
"$PY" -m pytest -m integration -q
