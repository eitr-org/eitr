#!/usr/bin/env bash
# Quits the focused window's whole app, including what keeps running in the
# background after its window closes (Slack, Discord, Steam). Apps launched through
# app-launch run in their own app-*.scope, so stopping that unit ends every process
# of the app: systemd sends SIGTERM and SIGKILL only if they ignore it. A window
# outside an app scope gets its own process stopped the same way. Apps that share
# one process across windows (kitty) lose all of their windows.
set -euo pipefail

pid="$(hyprctl activewindow -j | jq -r '.pid // empty')"
[[ "$pid" =~ ^[0-9]+$ ]] && ((pid > 1)) || exit 0

unit="$(sed -n 's|^0::.*/||p' "/proc/$pid/cgroup" 2>/dev/null || true)"
if [[ "$unit" =~ ^app-.+\.(scope|service)$ ]]; then
  systemctl --user stop "$unit"
  exit 0
fi

kill -TERM "$pid" 2>/dev/null || exit 0
for _ in {1..30}; do
  kill -0 "$pid" 2>/dev/null || exit 0
  sleep 0.1
done
kill -KILL "$pid" 2>/dev/null || true
