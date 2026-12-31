# Eitr

<p align="center">
  <img src="branding/png/eitr-wordmark-green-1024.png" alt="Eitr rune wordmark" width="360">
</p>

An Arch-based Linux desktop built around Hyprland, Quickshell and a consistent,
theme-aware experience: one offline installer that takes about a minute on a
fast machine, a ready graphical desktop after the first reboot, and safe updates
you can undo.

<p align="center">
  <img src="website/public/shots/hero.webp" alt="The Eitr Linux desktop: About with the Eitr logo, the Walker main menu and Neovim" width="960">
</p>

Website and download: **https://eitr.info**

Community chat: [Discord](https://discord.gg/Z9VzTyKa8Z) (help, feedback and the testing channel).

Eitr is free and open source. If it helps you, you can support its development
on [GitHub Sponsors](https://github.com/sponsors/erickbatistaprado).

**Status:** beta. The current release, its codename and the roadmap are in
[distro/RELEASES.md](distro/RELEASES.md). Eitr is used daily on its developer's
desktop and every ISO is tested in virtual machines (offline install, updates and
both factory resets). Hardware we have not tested yet, such as other laptops and
GPUs, may still need fixes; please [report problems](https://github.com/eitr-org/eitr/issues).
Contributions are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md); security problems go
privately through [SECURITY.md](SECURITY.md).

## Desktop

- A custom Quickshell bar with joined, animated panels: audio, network,
  Bluetooth, display (brightness, nightlight, resolution, refresh rate and scale),
  calendar, removable bundled Weather, AI Usage and Hardware and a control center.
  Plugin items support start, before-clock, after-clock and status placements in every layout.
- The Eitr lockscreen unlocks immediately after successful authentication. Password
  runes crumble only with Backspace or Delete; previews close instantly.
- Native notifications with grouped stacks, history and Do Not Disturb.
- Workspace Overview with live previews; Eitr and Eitr Light built in, plus
  official Store themes with matching wallpapers, lockscreens and application colors. Each realm theme has two to
  five original wallpapers, from ink and gouache to painted environments, in
  both aspect ratios.
- Walker menus for apps, tools, settings and installs; typing searches every menu.
- Tools: screenshots, screen recording, OCR, QR codes, color picker, LocalSend
  sharing, reminders, a calculator and offline dictation (hold `Super + D`).
- The EITR Handbook: an offline guide to everything, opened with `Super + F1`.
- Kitty (default) or optional Ghostty via Settings > Desktop > Appearance > Terminal, Zsh, Neovim/LazyVim, Lazygit and Lazydocker; optional installs for
  languages, databases, developer apps, browsers and AI coding assistants.

## Safety and recovery

- System Update takes a Btrfs snapshot first and shows Arch news since the last completed full upgrade;
  the boot guard rolls back an update after which the system no longer starts.
- Factory reset back to the first login, keeping your files or erasing everything.
- Optional hourly home-folder snapshots with restore of single files or folders.
- A firewall on by default, and stable or testing update channels.

## Getting started

Download the ISO from **https://eitr.info**, write it to a USB drive and boot it.
The guided installer erases the disk you choose (or installs beside Windows) and
installs the complete desktop offline, so no downloads are needed during setup.
After the reboot you reach Eitr's login screen and a ready desktop.

[The installation guide](distro/README.md) covers the guided and unattended
installs, building the ISO yourself and installing onto an existing Arch system
with Btrfs root (`bash distro/install.sh --check`, then `bash distro/install.sh`).
Package defaults are recorded in [distro/](distro/README.md). Credentials and
account state are never part of the installation.

`eitr` lists the available terminal commands; `eitr version` prints the release,
`eitr picture` shows your picture status; `eitr picture set FILE` saves a centred crop and
`eitr picture remove` clears it. Settings > User changes it through the system file
chooser and a crop editor (the avatar on Settings' System overview opens that page).

`eitr about` opens or focuses the About window, and `eitr matrix` rains runes in
the theme's colours until a key is pressed (Walker > Tools > Fun > Rune Rain).

## Everyday shortcuts

- `Super + Space`: search applications.
- `Super + F`: open the main menu.
- `Super + Tab`: toggle Workspace Overview.
- `Super + N`: open the notification center.
- `Super + /`: open Learn's shortcut list.
- `Super + F1`: open the EITR Handbook.
- `Super + D` (hold): dictate; release to type what you said.
- `Super + Ctrl + Shift + N`: open the theme carousel.

Inside Overview, arrows select, Enter switches, numbers jump, and Escape closes.

## Repository layout

Most top-level directories mirror `~/.config`. `HOME_FILES/` holds files installed
elsewhere in the user's home directory. `distro/` owns package manifests, hardware
detection, installation scripts, and the ISO recipe. `branding/` holds the logo.

The shared Hyprland config uses a generic, automatic monitor layout. Settings for
one machine (monitor modes, workspace rules, input devices) go in an optional,
Git-ignored `~/.config/hypr/local.lua`; see
[monitors and machine-local overrides](distro/README.md#monitors-and-machine-local-overrides).
On the original desktop, copy `hypr/local.lua.example` to
`~/.config/hypr/local.lua` and `hypr/preferred-outputs.example` to
`~/.config/hypr/preferred-outputs`.

More details: [desktop shell](quickshell/desktop-bar/README.md),
[lockscreen and login](quickshell/lockscreen/README.md),
[Walker](walker/README.md), [About](fastfetch/README.md),
and [branding](branding/README.md).

## Development

Keep changes focused, preserve existing workflows, and follow [AGENTS.md](AGENTS.md).
Run the tests relevant to your change; do not test disruptive hardware actions
on an active session. Installs, updates and resets are tested in virtual machines
([distro/vm-tests](distro/vm-tests/eitr-vm-test), see
[LINUX-VM-TESTING.md](distro/LINUX-VM-TESTING.md)). Releases follow
[distro/RELEASES.md](distro/RELEASES.md) and [PUBLISHING.md](PUBLISHING.md).

## Plugins

Plugin runtime diagnostics appear in **Control Center > Plugins**: an error state, the first message and **View error details**, with one-click disabling retained. The session list is bounded and de-duplicated; file URLs identify plugin QML warnings and exceptions. Messages without plugin URLs cannot be attributed reliably. Plugins run inside the desktop with its permissions, without a sandbox; install only trusted plugins. The existing installation review shows the full-permissions warning, including for plugins outside the official collection. See `distro/PLUGINS.md` for diagnostic limits.

Before installing a Git plugin, the review offers **Ask the AI to check** when
Ollama or Claude is the installed default assistant. It reviews text from a temporary
copy without tools (locally with Ollama, through its provider with Claude). The report is advice, never approval;
the full-permissions warning and Enter/Install or Esc/Cancel remain. Decisions
stay available during the check. Unsupported defaults get an explanation instead of an AI action. Install extra data-only themes through Eitr Store. See
[distro/PLUGINS.md](distro/PLUGINS.md#ai-advice-before-installation) for limits
and [assistant qualification](distro/ASSISTANT-STARTUP.md#advice-before-git-plugin-installation).

## License

EITR's code and configuration are licensed under the GNU General Public License,
version 3 or (at your option) any later version; see [LICENSE](LICENSE).
Components with their own licenses keep them: the lockscreen layouts
(GPL-3.0, `quickshell/lockscreen/LICENSE`) and `nvim/`. Wallpapers,
lockscreen backgrounds and screenshots are CC BY 4.0, and the EITR logo is
reserved for EITR; see [artwork licensing](distro/ARTWORK-LICENSING.md).
Packages the installer offers keep their own licenses. [NOTICE.md](NOTICE.md) lists
every third-party component, its license and where to get its source.

## Checks

`tools/check.sh` runs every repository check: Python and Node test suites,
`bash -n`/`py_compile`/`luac -p` syntax checks, ShellCheck (warnings and errors),
Qt 6 qmllint, whitespace, and JSON/TOML parsing. Files are discovered with
`git ls-files`, so new tests and scripts are picked up automatically. CI runs the
same script in an Arch Linux container (`.github/workflows/ci.yml`).

```sh
bash tools/check.sh                  # all stages; run as a normal user
bash tools/check.sh shellcheck qml   # selected stages (see --list)
```

On a non-Arch host, run it from a regular clone in a throwaway Arch container.
The checkout is mounted read-only and copied, so its file ownership is untouched:

```sh
docker run --rm --platform linux/amd64 -v "$PWD":/repo:ro archlinux:latest bash -c 'sed -i "/^\[options\]/a DisableSandbox" /etc/pacman.conf && pacman -Syu --noconfirm --needed bash git python python-pillow python-gobject nodejs shellcheck lua qt6-declarative jq util-linux xkeyboard-config noto-fonts ttf-jetbrains-mono-nerd >/dev/null && useradd -m tester && cp -a /repo /home/tester/eitr && chown -R tester: /home/tester/eitr && su tester -c "cd ~/eitr && bash tools/check.sh"'
```

## Windowed layout

Tiling is the default. Settings and Walker offer Desktop > Windows > Window layout > Windowed
for the whole desktop. Select workspace numbers to keep them tiled. SUPER + Ctrl + Shift + W
toggles the current workspace. See the [Windowed Handbook chapter](quickshell/desktop-bar/handbook/content/windowed.md)
for title bars, dock restore and `eitr windowed` commands.

## Focus preset

Settings > Desktop > Focus, the Settings window's Focus page and `eitr focus on|off|toggle|status`
share a machine-local preference. Focus uses native Hyprland groups with up to
four panes per monitor and a thin Quickshell tab strip. Turning it off restores
the normal bar and effects, spreading windows two per workspace. See the
[Focus Handbook chapter](quickshell/desktop-bar/handbook/content/focus.md) for keys, monitor behavior and recovery.

The desktop bar offers Full, Centered, Tabs, Islands, Dynamic and Drop layouts; Drop’s dashboard has page and plugin rails, with plugin panels opening in place. Dynamic has independently expanding islands with a screen-centred clock and brief notification, level, song, Bluetooth and keyboard moments; see [Desktop Bar](quickshell/desktop-bar/README.md).
The desktop bar offers Full, Centered, Tabs, Islands, Dynamic and Drop layouts. Every layout shares brief notification, level, song, Bluetooth and keyboard moments, enabled by the Bar moments switch. Dynamic has independently expanding islands with a screen-centred clock; see [Desktop Bar](quickshell/desktop-bar/README.md).

Settings (**SUPER + ,**) provides System, Desktop and Devices pages with shared
inline controls, plus Keybinds, Default apps, Users (accounts, your picture and password), Security,
Updates, Check This PC and About; Git and cloud accounts stay in Walker. Eitr Store has its own application window; it and the
Handbook use the Settings frame, sidebar, page header and cards. Default apps uses
installed MIME handlers and the shared terminal preference; diagnostics run only
on request. Account and privileged actions retain their existing guided flows. The Control Center
(**SUPER + I**) keeps quick toggles, sliders, media, plugins and tools; its All settings
button opens Settings. Window gaps are saved locally alongside Corners.

Connections has Wi-Fi and Bluetooth tabs; Displays and Appearance group separate subjects in tabs. Picture cards preview bar layouts, edges, surfaces, media, gaps, corners and lockscreen designs. Appearance offers Theme colours or Eitr website for Settings, the Handbook and Eitr Store; `settings palette theme|website` saves the same choice. Search and `settings show <page/tab>` open the matching tab (`network` remains a Connections alias).

**Eitr Store > Lockscreens > Discover** installs and removes official signed lockscreen designs with administrator authentication. Eitr stays built in; designs used by the session or login screen cannot be removed. Clicking an installed design uses it for the session and login, as Settings > Lockscreen and Walker do.

Eitr Store opens from the app launcher or `eitr-shell desktop-bar ipc call -- store show`. Its registry supplies Themes, Plugins, Lockscreens and Wallpapers, each with Installed and Discover. Discover merges official and community cards with provenance filters; search spans loaded kinds. See [Store architecture and wallpaper packs](distro/STORE.md).

### Keyboard overrides and window rules

Settings > Keybinds edits keyboard combinations, disables shortcuts, swaps clashes and
restores defaults. Search includes default and effective keys. Lock (SUPER + M) and the
D release and SUPER + D / SUPER + SHIFT + D combinations used by dictation are reserved. Mouse bindings and gestures keep their defaults.
Learn > Shortcuts shows effective keys; the Handbook tables document defaults.

Settings > Window Rules selects an open or installed app by its exact class and optionally
its exact title. Rules control floating, workspace (1–10, `name:NAME` or `special:NAME`),
size (two positive pixels/percentages) and opacity (0.2–1.0). Later personal rules follow
Eitr's rules. Existing windows may need reopening for initial placement changes.
Preferences live in `$XDG_CONFIG_HOME/eitr/keybinds.json` and `window-rules.json`;
the helpers atomically project them to `hypr/keybinds.lua` and `hypr/window-rules.lua`
and reload Hyprland. Updates preserve these machine-local files. Resetting all shortcuts
or removing the last rule deletes its projection. Broken/missing Lua files use defaults.

### Windows VM and apps

`eitr-windows` runs a local `dockur/windows` VM with FreeRDP 3 for the full desktop
(`eitr-windows desktop`) and individual Windows programs as ordinary Eitr windows via
RDP RemoteApp (`eitr-windows apps enable`, `eitr-windows apps refresh`,
`eitr-windows app <id> [file...]`). Apps prefer Eitr’s patched X11 client and fall back to
Arch’s `xfreerdp3`. Settings > Windows VM toggles which detected apps
appear as `Windows · <App>` entries in `SUPER+Space`, and Linux files inside `~/Windows`
translate to `\\tsclient\Windows\...`. See the [Apps Handbook chapter](quickshell/desktop-bar/handbook/content/apps.md).
