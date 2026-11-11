#!/bin/bash
set -eu
project_dir="$(cd "$(dirname "$0")" && pwd -P)"
port="${OPENSLIDE_TEST_PORT:-5173}"
has_required_services() {
  curl -fsS --max-time 1 "http://127.0.0.1:$port/__vinh_html/health" 2>/dev/null | /usr/bin/grep -q 'vinh-html-editor-v1' &&
    [ "$(curl -fsS --max-time 1 "http://127.0.0.1:$port/__openslide_dual_health" 2>/dev/null)" = 'vinh-openslide-dual-v2' ] &&
    [ "$(curl -fsS --max-time 1 "http://127.0.0.1:$port/__independent_duplicate_health" 2>/dev/null)" = 'vinh-independent-duplicate-v1' ]
}
listeners="$(lsof -nP -t -iTCP:"$port" -sTCP:LISTEN 2>/dev/null || true)"
if [ -n "$listeners" ]; then
  for listener in $listeners; do
  listener_dir="$(lsof -a -p "$listener" -d cwd -Fn 2>/dev/null | sed -n 's/^n//p')"
  if [ "$listener_dir" != "$project_dir" ]; then
    echo "端口 $port 已被其他程序使用。请先关闭该程序，再重新打开。"
    read -r -p '按回车关闭窗口。' _
    exit 1
  fi
  done
  if ! has_required_services; then
    echo "当前 OpenSlide 服务需要更新，请先关闭旧服务，再重新打开。"
    read -r -p '按回车关闭窗口。' _
    exit 1
  fi
else
  cd "$project_dir"
  if [ ! -x node_modules/.bin/open-slide ]; then
    echo "找不到 OpenSlide 依赖，请在项目中恢复依赖后再启动。"
    read -r -p '按回车关闭窗口。' _
    exit 1
  fi
  OPENSLIDE_PORT="$port" nohup /usr/local/bin/node dual-server.mjs > "${TMPDIR:-/tmp}/vinh-openslide.log" 2>&1 < /dev/null &
  for attempt in {1..30}; do
    if has_required_services; then break; fi
    sleep 1
  done
  if ! has_required_services; then
    echo "OpenSlide 未能启动，请检查日志：${TMPDIR:-/tmp}/vinh-openslide.log"
    read -r -p '按回车关闭窗口。' _
    exit 1
  fi
fi
open -a 'Google Chrome' "http://localhost:$port/"
echo "OpenSlide 已启动；可使用 Chrome 书签 http://localhost:$port/。"
