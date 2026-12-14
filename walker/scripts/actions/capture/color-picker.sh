#!/usr/bin/env bash
# Picks a color and copies it. Waits for Walker to close first, because hyprpicker
# shows a still frame of the screen and would otherwise keep the fading menu in it.
set -euo pipefail
# shellcheck source=walker/scripts/actions/capture/freeze-screen.sh
source "${BASH_SOURCE[0]%/*}/freeze-screen.sh"

wait_for_menu_close
exec hyprpicker -a
