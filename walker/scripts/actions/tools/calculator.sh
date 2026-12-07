#!/usr/bin/env bash
# Open Eitr's calculator, or close it when it is already open.
set -euo pipefail
if grep -q 'Config path: .*/calculator/shell.qml' < <(quickshell list --all 2>/dev/null); then
  eitr-shell calculator kill
else
  "${EITR_CODE_ROOT:-/usr/share/eitr}/walker/bin/app-launch" eitr-shell calculator --daemonize
fi
