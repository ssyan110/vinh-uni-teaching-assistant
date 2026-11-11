#!/bin/zsh
set -u
APP_DIR="${0:A:h}"
PORT=8777
URL="http://127.0.0.1:${PORT}/"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
NODE="$(command -v node)" || exit 1
if ! /usr/bin/curl --max-time 1 -fsS "$URL" >/dev/null 2>&1; then
  /bin/launchctl submit -l local.vinh.oral-exam-order -o /dev/null -e /dev/null -- "$NODE" "$APP_DIR/serve.cjs" || exit 1
  for attempt in {1..20}; do
    if /usr/bin/curl --max-time 1 -fsS "$URL" >/dev/null 2>&1; then break; fi
    /bin/sleep 0.2
  done
fi
/usr/bin/open "$URL"
