#!/bin/zsh
set -u
DASHBOARD_DIR="${0:A:h}"
cd "$DASHBOARD_DIR" || exit 1
DASHBOARD_PORT=4179
DASHBOARD_URL="http://127.0.0.1:${DASHBOARD_PORT}/dashboard/index.html"
DASHBOARD_HEALTH="http://127.0.0.1:${DASHBOARD_PORT}/api/health"
if [[ "$(/usr/bin/curl --max-time 2 -fsS "$DASHBOARD_HEALTH" 2>/dev/null)" == "vinh-material-dashboard-v1" ]]; then
  /usr/bin/open "$DASHBOARD_URL"
  exit 0
fi
DASHBOARD_NODE="$(command -v node || true)"
if [[ -z "$DASHBOARD_NODE" && -x /usr/local/bin/node ]]; then DASHBOARD_NODE=/usr/local/bin/node; fi
if [[ -z "$DASHBOARD_NODE" && -x /opt/homebrew/bin/node ]]; then DASHBOARD_NODE=/opt/homebrew/bin/node; fi
if [[ -z "$DASHBOARD_NODE" ]]; then
  print '找不到 Node.js，无法启动教材进度。请联系维护者。'
  read -k 1 '?按任意键关闭窗口。'
  exit 1
fi
"$DASHBOARD_NODE" "$DASHBOARD_DIR/server.mjs" >> "$DASHBOARD_DIR/dashboard-server.log" 2>&1 &
DASHBOARD_PID=$!
for attempt in {1..20}; do
  if [[ "$(/usr/bin/curl --max-time 1 -fsS "$DASHBOARD_HEALTH" 2>/dev/null)" == "vinh-material-dashboard-v1" ]]; then
    /usr/bin/open "$DASHBOARD_URL"
    print "教材进度正在运行。请保持此窗口打开；关闭窗口会停止本地服务。"
    wait "$DASHBOARD_PID"
    exit $?
  fi
  /bin/sleep 0.25
done
print "启动失败，可能端口 ${DASHBOARD_PORT} 已被其他程序使用。详情请查看：${DASHBOARD_DIR}/dashboard-server.log"
read -k 1 '?按任意键关闭窗口。'
exit 1
