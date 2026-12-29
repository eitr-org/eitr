# 窗口模式

![窗口模式](assets/windowed.png)

**设置 > 桌面 > 窗口 > 窗口布局 > 窗口模式**

选择要保持平铺的工作区编号。选择平铺或滚动会关闭所有工作区的窗口模式。如果仅部分工作区使用窗口模式，布局选项下方会列出其编号。 在 Walker 中，打开“窗口模式选项”即可调整相同的设置。

SUPER + Ctrl + Shift + W 可切换当前编号工作区。启用 Focus 时会暂时优先使用该模式。

拖动标题栏可移动窗口。即使没有标题栏，按住 SUPER 并用左键拖动也能移动窗口，用右键拖动可调整大小。Mac 按钮在左侧，Windows 按钮在右侧。从边缘向内依次为关闭、最小化和最大化。双击可最大化或还原。最大化的窗口会占满屏幕，点击其他窗口仍可将其置于前方。Chrome 等自带边框的应用不会添加额外的标题栏，并会在自身边框的同一侧显示相同的按钮。在平铺和滚动布局中不显示按钮。

按 SUPER + Ctrl + M 最小化窗口。点击快捷栏图标或选择预览可返回原工作区。只要有工作区使用窗口模式，快捷栏就会保持启用。快捷栏和桌面栏的自动隐藏设置相互独立。

如果插件与正在运行的 Hyprland 不匹配，标题栏将在下次 Eitr 更新后恢复。偏好设置保存在 `$XDG_CONFIG_HOME/eitr/windowed.json`。以下命令分别用于启用工作区 2、查看其状态、启用整个桌面和恢复平铺。

```sh
eitr windowed on --workspace 2
eitr windowed status --workspace 2
eitr windowed on --desktop
eitr windowed off --desktop
```
