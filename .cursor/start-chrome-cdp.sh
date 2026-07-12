#!/usr/bin/env bash
set -euo pipefail

CDP_PORT="${CDP_PORT:-9222}"
PROFILE_DIR="${CHROME_USER_DATA_DIR:-/tmp/chrome-cdp-profile}"
LOG_FILE="${CHROME_CDP_LOG:-/tmp/chrome-cdp.log}"

if curl -sf "http://127.0.0.1:${CDP_PORT}/json/version" >/dev/null 2>&1; then
  echo "[chrome-cdp] already listening on port ${CDP_PORT}"
  exec tail -F "${LOG_FILE}" 2>/dev/null || sleep infinity
fi

mkdir -p "${PROFILE_DIR}"

google-chrome \
  --headless=new \
  --no-sandbox \
  --disable-gpu \
  --disable-dev-shm-usage \
  --remote-debugging-port="${CDP_PORT}" \
  --user-data-dir="${PROFILE_DIR}" \
  about:blank \
  >>"${LOG_FILE}" 2>&1 &

for _ in $(seq 1 30); do
  if curl -sf "http://127.0.0.1:${CDP_PORT}/json/version" >/dev/null 2>&1; then
    echo "[chrome-cdp] ready on http://127.0.0.1:${CDP_PORT}"
    exec tail -F "${LOG_FILE}" 2>/dev/null || sleep infinity
  fi
  sleep 1
done

echo "[chrome-cdp] failed to start within 30s; see ${LOG_FILE}" >&2
exit 1
