# Windowed

![Windowed](assets/windowed.png)

Tiling is the default. In Settings or Walker, open Settings > Desktop > Windowed. Set the whole desktop or select individual workspace numbers. SUPER + Ctrl + Shift + W toggles the current numbered workspace. Focus temporarily takes precedence.

Drag a title bar to move a window. SUPER + left drag moves it and SUPER + right drag resizes it, even without a title bar. Choose Mac on the left or Windows on the right. From that edge the buttons close, minimize, maximize and tile. Double-click to maximize or restore. Tile removes the bar and keeps that window tiled until you leave Windowed. Apps with their own frames may have no extra bar.

SUPER + Ctrl + M minimizes a Windowed window. Click its dock icon or select its preview to return to the original workspace. The dock stays enabled while any workspace uses Windowed. Auto-hide dock works independently of the desktop bar.

If the installed plugin and running Hyprland differ, title bars wait for the next Eitr update. Your preferences remain in `$XDG_CONFIG_HOME/eitr/windowed.json`. Try these commands to enable workspace 2, check it, enable the whole desktop or return to tiling.

```sh
eitr windowed on --workspace 2
eitr windowed status --workspace 2
eitr windowed on --desktop
eitr windowed off --desktop
```
