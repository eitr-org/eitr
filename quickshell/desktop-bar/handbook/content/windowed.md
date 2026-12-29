# Windowed

![Windowed](assets/windowed.png)

**Settings > Desktop > Windows > Window layout > Windowed**

Select workspace numbers to keep them tiled. Choosing Tiling or Scrolling turns off Windowed on every workspace. When only some workspaces use Windowed, their numbers appear below the layout choice. In Walker, open Windowed options to change the same settings.

SUPER + Ctrl + Shift + W toggles the current numbered workspace. Focus temporarily takes precedence.

Drag a title bar to move a window. SUPER + left drag moves it and SUPER + right drag resizes it, even without a title bar. Choose Mac on the left or Windows on the right. From that edge the buttons close, minimize and maximize. Double-click to maximize or restore. A maximized window fills the screen, and clicking another window still brings it forward. Apps with their own frames, such as Chrome, get no extra bar and show the same buttons on the same side in their own frame. In Tiling and Scrolling they show no buttons.

SUPER + Ctrl + M minimizes a Windowed window. Click its dock icon or select its preview to return to the original workspace. The dock stays enabled while any workspace uses Windowed. Auto-hide dock works independently of the desktop bar.

If the installed plugin and running Hyprland differ, title bars wait for the next Eitr update. Your preferences remain in `$XDG_CONFIG_HOME/eitr/windowed.json`. Try these commands to enable workspace 2, check it, enable the whole desktop or return to tiling.

```sh
eitr windowed on --workspace 2
eitr windowed status --workspace 2
eitr windowed on --desktop
eitr windowed off --desktop
```
