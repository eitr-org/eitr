# shellcheck shell=bash
# Sourced by the capture actions. freeze_screen waits until Walker has closed and
# faded out, then freezes the screen with hyprpicker so the selection overlay
# captures what is underneath. Started from Walker, the action runs while the menu
# is still on screen; freezing then would keep its fading ghost in the frozen frame.
# The caller kills "$freeze_pid" when done.

# Hyprland's fadeLayersOut takes about 140 ms; this leaves a little margin.
readonly menu_fade_seconds=0.2

walker_is_open() {
  hyprctl layers -j 2>/dev/null |
    jq -e '[.[].levels[][] | select(.namespace == "walker")] | length > 0' >/dev/null 2>&1
}

wait_for_menu_close() {
  local tries=50
  while ((tries-- > 0)) && walker_is_open; do
    sleep 0.02
  done
  sleep "$menu_fade_seconds"
}

freeze_screen() {
  wait_for_menu_close
  hyprpicker -r -z >/dev/null 2>&1 &
  freeze_pid=$!
  sleep 0.15
}
