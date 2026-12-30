# Windowed

![Windowed](assets/windowed.png)

**Settings > Desktop > Windows > Window layout > Windowed**

Select workspace numbers to keep them tiled. Choosing Tiling or Scrolling turns off Windowed on every workspace. When only some workspaces use Windowed, their numbers appear below the layout choice. In Walker, open Windowed options to change the same settings.

SUPER + Ctrl + Shift + W toggles the current numbered workspace. Focus temporarily takes precedence.

Drag a border to resize a floating or tiled window. Drag a title bar to move a window. SUPER + left drag moves it and SUPER + right drag resizes it, even without a title bar. Choose Mac on the left or Windows on the right. From that edge the buttons close, minimize and maximize. Double-click to maximize or restore. A maximized window fills the screen, and clicking another window still brings it forward. Apps with their own frames, such as Chrome, get the same title bar, and their own buttons stay hidden in every layout.

Drag to the left, right or bottom edge for a half, or to a corner for a quarter. Release over the preview. At the top, move into a zone on the layout bar and release. Drop elsewhere to move freely. Drag a snapped window away to restore its size. If a snapped window already fills that half, the side splits: the new window takes the top or bottom quarter, wherever you release it, and the other moves to the remaining quarter.

Snap Assist offers other windows from this workspace for each free zone. Click one or use the arrows and Enter. Press Esc or click outside to stop. Esc also cancels snapping during a drag.

SUPER + Left / Right / Down fills that half. SUPER + Up maximizes or restores. All three switches are on by default. You can turn off drag snapping, the top bar or suggestions independently. Snapping requires the matching title bar plugin.

SUPER + Ctrl + M minimizes a Windowed window. Click its dock icon or select its preview to return to the original workspace. The dock stays enabled while any workspace uses Windowed. Auto-hide dock works independently of the desktop bar.

If the installed plugin and running Hyprland differ, title bars wait for the next Eitr update. Your preferences remain in `$XDG_CONFIG_HOME/eitr/windowed.json`. Try these commands to enable workspace 2, check it, enable the whole desktop or return to tiling.

```sh
eitr windowed on --workspace 2
eitr windowed status --workspace 2
eitr windowed on --desktop
eitr windowed off --desktop
```
