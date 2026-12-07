#!/usr/bin/env bash
set -euo pipefail
if grep -q 'Config path: .*/emoji-picker/shell.qml' < <(quickshell list --all 2>/dev/null); then
    eitr-shell emoji-picker kill
else
    eitr-shell emoji-picker --daemonize
fi
