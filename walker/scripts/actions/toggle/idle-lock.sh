#!/usr/bin/env bash

restart=false
if [[ ${1:-} == restart-if-running ]]; then
  restart=true
fi

# Keep a bar toggle from racing a Settings restart.
exec 9>"${XDG_RUNTIME_DIR:-/run/user/$(id -u)}/eitr-idle-lock.lock" || exit 1
flock -w 5 9 || exit 1

enabled=true
if pgrep -u "$UID" -x hypridle >/dev/null; then
  pkill -u "$UID" -x hypridle || exit 1
  enabled=false
  if "$restart"; then
    for ((attempt = 0; attempt < 40; attempt++)); do
      pgrep -u "$UID" -x hypridle >/dev/null || break
      sleep 0.05
    done
    if pgrep -u "$UID" -x hypridle >/dev/null; then
      echo 'hypridle did not stop' >&2
      exit 1
    fi
    enabled=true
  fi
  eitr-run quickshell/desktop-bar/scripts/brightness.py restore
elif "$restart"; then
  exit 0
fi

started=true
if "$enabled"; then
  if command -v uwsm >/dev/null 2>&1; then
    uwsm app -- eitr-hypridle 9>&- >/dev/null 2>&1 &
  else
    setsid eitr-hypridle 9>&- >/dev/null 2>&1 &
  fi
  # Report the lock as on only once hypridle is really running, so a failed start
  # never leaves the screen unlocked while the bar and Settings say otherwise.
  started=false
  for ((attempt = 0; attempt < 60; attempt++)); do
    if pgrep -u "$UID" -x hypridle >/dev/null; then
      started=true
      break
    fi
    sleep 0.05
  done
  "$started" || enabled=false
fi

eitr-shell desktop-bar ipc call -- bar idleLock "$enabled" >/dev/null 2>&1 || true
if ! "$started"; then
  echo 'hypridle did not start; automatic locking is off' >&2
  exit 1
fi
