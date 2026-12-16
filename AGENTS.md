# Repository Conventions

This repository backs up Eitr, a customized Arch Linux desktop. Preserve the
existing design and workflows rather than replacing them with upstream defaults.

## Engineering Practices

- Setup flows asking more than one question use `distro/lib/eitr_wizard.py`
  with a review step and apply nothing before confirmation. Single confirmations,
  system updates and vendor-driven prompts stay as they are. Terminals close
  with Esc through `distro/lib/eitr_terminal.py`.

- New wallpapers and website illustrations follow `branding/ART-DIRECTION.md`:
  clearly drawn Norse fantasy, bold ink contours, flat limited colors, black
  negative space and varied compositions. Crowns and knotwork are optional,
  never a template for every image. Avoid realistic rendering and
  scenic backdrops unless the owner explicitly requests them.

- Keep the EITR Handbook current whenever changing documented shortcuts, menus,
  panels, preferences, installers, security/recovery procedures or limitations.
  Update the relevant Markdown chapters and privacy-safe screenshots, then run
  `python3 tools/handbook-build.py` and its `--check`.
  The catalog bundles canonical distro guides rather than duplicating them;
  keyboard/mouse tables are generated from Learn's shortcut/gesture sources. Secure Boot docs
  belong only in the Handbook, without a separate Learn or Security menu entry.
  The reader is an offline, read-only window: never
  execute commands from document links or include secrets/private screen content.
  It closes only from its close button, Escape, its shortcut or the compositor close, never from a click
  beside it. Its Getting Started chapter is the first-login welcome; its setup
  cards are reader controls that open existing Settings pages, not document links.

- Keep the docs in step, proportionately: a change updates what directly
  describes it (the nearby comments, its menu text or messages, the Handbook or
  README section about it, and the `TODO.md` or `distro/RELEASES.md` item it
  finishes) in the same commit. Only when something is renamed, moved or removed,
  also search the repository once for its old name and fix those mentions. Full
  documentation sweeps are occasional check-ups, not part of every change.

- Keep code comments and repository guidance focused on current behavior and
  relevant design constraints. Remove stale comments, change narratives, and
  historical notes that no longer apply; Git history records ordinary changes.
  Preserve history only when it is essential to understanding a current safety,
  compatibility, or design decision. Put that context in a dedicated document
  and, when needed, link to it from a brief current-behavior comment instead of
  keeping the historical explanation inline.

- Keep folders and filenames organized and descriptive. Promote selected artwork
  out of concept folders and replace draft identifiers such as `05b-rune-liquid`
  with stable Eitr asset names. Store branding sources, vector masters, and sized
  exports in clearly separated directories; update every consumer when renaming.
  Keep export scripts with their assets so formats and sizes can be regenerated.

- Keep changes small and cohesive. Read neighboring code before adding a new
  component or helper; reuse existing patterns and shared style APIs.
- Keep files small and single-purpose: one owner per page, panel, component or
  helper (one Settings page per file; shared rows, cards and controls in
  `quickshell/desktop-bar/components/`). Aim to keep source files under the
  limit in `tools/file-size-baseline.json` (400 lines). A file may stay larger
  when there is a reason (one transaction, one broker, one probe set): list it
  there with its size and a one-line reason; growing a listed file means updating
  its entry in the same change. `tools/tests/test_file_sizes.py` checks this.
  Large files are never refactored just for the limit. Before writing a component, control or
  helper, search for an existing one and extend it: a second copy of the same
  behaviour is a review failure, as is a bar panel embedded in Settings where it
  does not fit (build a Settings page on the same data and helpers instead).
- Avoid duplicated behavior and duplicated theme constants. Put reusable
  logic in one owner module and update its callers, but do not create an
  abstraction merely to eliminate a few clear lines.
- Prefer descriptive names, simple control flow, explicit errors, and data
  formats with real parsers. Avoid hidden side effects and hardcoded user paths.
- Keep generated files and their generators synchronized. Validate both the
  immediate result and what a later theme change or reboot will regenerate.
- Add focused tests for new behavior and regressions; run syntax/lint checks
  for every edited script. Do not claim untested hardware behavior as verified.
- Keep external packages and installers in `distro/` manifests rather than
  scattering installation commands across unrelated desktop scripts. Package
  lists should distinguish official, AUR, and hardware-specific dependencies.
- Reviewed local packages belong in `distro/local-packages.txt` and `distro/pkg/`.
  Keep online installation, offline payload building and guided-install transactions
  in sync. Pin third-party binaries and checksums; never replace cmux TUI with the
  unrelated AUR serial-debugging package or run its per-user installer at first login.
- Fresh-install code must not assume a particular username, monitor, GPU,
  locale, account, or disk layout. Never bundle secrets or migrate live caches.
- Do not overwrite existing user configs or start/restart services during a
  repository audit. Installer actions belong on a new target system only.

## Working With Live Configs

- Commit identity: the owner's checkout keeps `core.hooksPath=.githooks`. The
  hooks read the required identity, the allowed push remote and forbidden
  identities from local Git config (`eitr.guard.*`), never from this repository.
  Check BOTH author and committer identities before committing, never bypass the
  guard, and never change global Git identity or global CLI logins. The owner's
  own identity and account rules live in their local agent instructions.
  Never add `Co-Authored-By` trailers, AI/agent attribution, or another author
  (including Claude, Codex, Anthropic, or OpenAI). Keep the commit-message
  attribution guard enabled.

- On the owner's machine, the active configuration is under `$HOME/.config`.
  Read the live files and repository versions before editing: either may contain
  newer user changes. Never restore the backup over live configs indiscriminately.
- For requested desktop changes, update the relevant live files, verify them,
  then sync the matching files into this repository. On other machines, do not
  assume this layout is installed or modify the desktop without authorization.
- Shipped desktop code runs from `/usr/share/eitr`, installed by `eitr-desktop`
  (see `distro/CONFIG-LAYOUT.md`); `~/.config` holds preferences, generated output,
  tiny loaders and deliberate overrides under `eitr/overrides`. Classify every new
  file in `distro/layout-manifest.json`. A home that has not run
  `eitr-config adopt-layout` still runs its old copied code; check
  `$XDG_STATE_HOME/eitr/layout.json` before assuming either layout. On an adopted
  machine, mirror code changes by updating the package, not by copying into
  `~/.config`; pass `--repo CHECKOUT` to `eitr-shell` or `eitr-run` to try a checkout.
- Repository directories generally mirror the shipped tree. `HOME_FILES` contains
  files belonging elsewhere under `$HOME`; preserve relative symlinks and permissions.
  Tools for the owner's own hardware live in the owner's private overlay
  repository, never in this public one.
- Keep unrelated user changes. Do not commit credentials, tokens, clipboard data,
  generated QR codes, logs, caches, or Python bytecode.
- The owner's standing preference is to sync, commit, and push completed changes.
  Review the diff and status first; report failures rather than claiming success.
  Never force-push or reset unrelated work.
- Treat new messages as steering ongoing work. Handle added requests and then
  resume outstanding tasks; stop or abandon a task only when the owner explicitly
  asks to stop or replaces it with an incompatible request.

## Desktop Architecture

- Hyprland configuration uses Lua in `hypr/hyprland.lua`; follow its existing APIs.
- The active bar and native popups are in `quickshell/desktop-bar`.
  Use local scripts from that directory, not legacy Waybar or Wofi helpers.
- Walker is the launcher; Elephant supplies its menus. Update all relevant
  shortcut and Learn/Shortcuts entry points when changing a workflow.
- Start Elephant through its single systemd user service, not a second raw
  autostart process. Keep `KillMode=process`: short-lived menu helpers and the
  non-uwsm fallback still inherit the backend's cgroup. Applications and terminals
  use `walker/bin/app-launch` (terminals through `walker/bin/menu-path/kitty`)
  to enter separate uwsm scopes. Detached sessions alone do not isolate cgroups;
  native provider launch prefixes do not cover custom menu actions.
- SUPER+Space and Main > Apps must share the custom `menus:apps` provider,
  including Enter/Open, Delete/Uninstall with confirmation, and back navigation.
  The owner retired the separate native Apps/pin workflow. Global search launches
  apps without uninstall actions; keep uninstall scoped to the Apps menu.
  Existing desktops must not require distro snapshot setup just to update;
  fresh distro installs snapshot only the System Update workflow. Terminal-only
  Pacman/AUR updates intentionally do not create automatic snapshots.
- Keep Walker menus organized: group related setup/actions into named submenus.
  List submenus first, like folders, then the rows that open something, each
  group sorted alphabetically (case-insensitive). Main retains its custom order,
  Settings the Settings app's group order, and Apps its existing behavior.
  instead of crowding their parent. Set each submenu's parent to its actual
  location so Shift+Backspace returns correctly. A menu with submenus is a Lua
  menu on `elephant/scoped-menu.lua` with its rows in `elephant/menu-rows/<name>.json`,
  so typing in it searches everything below it. Dynamic providers use
  `elephant/live-menu.lua`: one loader returns browse rows and optional descendant
  groups (`parent`, `entries`) from the same loaded data. Empty queries refresh
  Elephant's per-menu snapshot; typed queries reuse it and the prepared index,
  never invoking provider commands. Bind descendant actions to explicit IDs,
  preserve real Parents, and invalidate snapshots when their context changes.
  Keyboard layouts are searched only inside Keyboard/Add Layout; cloud account
  contents only inside the opened account menu. Skip deeper resource selectors
  or external providers requiring new CLI/network reads. Global app search keeps
  launch actions only. Menus share one row layout
  (edit item_menus-main.xml, then run `python3 tools/walker-xml.py`;
  run the generator after adding a menu too).
  Shared row presentation lives in `elephant/row-entry.lua`; Python consumers
  use `distro/lib/eitr_menu.py`. Learn's shell shortcut reference uses
  `elephant/shortcut-reference.json`, referring to indexed shortcut rows for
  shared bindings/actions; the Handbook uses that projection too. See
  `walker/MENU-DEFINITIONS.md`. The
  description sits below the title, and rows in the "submenu" state show a
  right-aligned ">" marker. Submenu rows keep `subtext = ">"` in their data,
  which scoped-menu.lua and the search index turn into that state; they carry
  no description. Every other row has a short description of what it opens or
  does. In menus that pick one option (theme, wallpaper, lockscreen, fonts,
  corners, update channel, bar settings) the current choice, and installed apps
  in Install lists, use the check icon with the "current" state; write the icon
  as `"\u{F00C}"` in TOML, JSON and Python so editors cannot drop the glyph, but
  as `"\239\128\140"` in Lua: Elephant's Lua 5.1 has no `\u{}` escape and would
  send the text `u{F00C}`, which Walker draws as a missing icon. Use
  `elephant/choice-entries.lua` for small fixed choices.
- The bar's data has one owner per kind. `quickshell/desktop-bar/services/DesktopData.qml` starts
  one `scripts/bar-data.py` for every screen and talks to it in JSON lines; its domains
  (network, capture, power, display, hardware, remote, weather, AI usage, updates, audio ports, network throughput) own
  the reads and actions, and panels only display state and send requests. Add new bar
  data as a domain there, not as a `Process` or timer in a panel. Domains load lazily
  inside the bounded thread pool, every read and command has a deadline, nothing reads
  on a fixed timer while no one observes it, the broker never starts a Python process
  per read, and an action interrupted by a crash or timeout is never replayed. A domain's
  validation accepts every shape its CLI really prints (null fields, empty lists,
  "nothing found" exits). Helper scripts keep their CLI for Walker, hypridle and
  shortcuts and share the domain's code. Debug with
  `eitr-shell desktop-bar ipc call -- data status`; see the README's ownership section.
- Settings helpers that a panel reads (Style: cursor, fonts, terminal, lockscreen,
  desktop and workspace style, bar settings) answer with one JSON `summary`; panels ask
  each helper once and parse through `JsonState.js`, never positional text. Keep the
  helpers' menu subcommands unchanged for Walker.
- Notification images decode at the size cards show them and share a byte budget
  (`NotificationLogic.js`); visible images are never evicted and history is not shortened.
- Walker system actions should open the same native panels as bar clicks. Use
  the existing `panels` IPC interface, including `call -- panels show <kind>`.
- Walker's Settings follows the Settings app's groups and their order (Devices, Desktop,
  Apps & Keys, Accounts & Security, System), with Control Center and Dotfiles rows
  last. System holds Maintenance and Update Channel, with About, Check This PC, Report
  a Problem and System Update rows. Hardware, Weather and AI Usage open from their
  bar icons and have no Walker rows. Calendar and Workspace Overview remain
  searchable through the hidden system-shortcuts provider and accessible from the
  bar, without adding rows to Settings.
- Existing cloud CLI configurations belong to the owner and may hold work
  accounts. Never run commands against, edit, reformat or write to a profile,
  account or config file (`~/.aws/config`, `~/.aws/credentials`, gcloud or Azure
  config, SSO caches) that the current task did not create, including
  `aws configure set`. Use the project's own credentials (such as Cloudflare R2)
  only through the profile the owner named for them, with the profile and
  endpoint explicit on every command; never print keys, and ask before anything
  that could reach another account.
- Cloud tools select an explicit provider context before resource queries.
  Git Accounts use a confirmed managed Git include, default identity and
  narrow-to-specific folder rules; repository settings win. Keep SSH keys,
  provider CLI profiles and backups private and outside the repository. Never
  change existing remotes, global CLI logins or credential helpers during setup.
  Keep Google configuration/account/project and Azure tenant/subscription visible,
  preserve selections across terminal returns, and never switch global CLI defaults
  just to navigate menus. Friendly environment labels are machine-local, not inferred.
- Walker installation/update/setup terminals use `task-terminal.py` to show
  the EITR banner in the current theme accent. Successful tasks close automatically;
  failed tasks keep their output visible until dismissed. Do not add this banner
  to ordinary interactive terminals or About. Keep informational viewers open
  long enough to read their output.
  Status/guide terminals also show that banner but stay open for reading. Cloud
  tasks print it after their initial clear via `--banner-only`, keeping their
  provider-specific return behavior. Ordinary terminals and About remain unbranded.
  Cursor settings live in machine-local `eitr/cursor.json`: retain the family,
  size and explicit color override across theme switches. Auto follows the
  theme's light.mode marker; generated cursor-env.conf must not be committed.
- Use `walker/bin/walker` for Walker launches. It carries an application-scoped
  GTK workaround required for compositor blur; do not bypass it casually.
- WiFi defaults to iwd and supports an explicit reboot-only NetworkManager choice
  through the root-owned Eitr network helper. Keep live connections untouched when
  saving a backend, preserve both sets of profiles, and require CA/server validation
  for enterprise WiFi. Audio uses PipeWire, Bluetooth uses the native Quickshell service,
  and Quickshell's NotificationServer handles notifications. Do not substitute
  backends without agreement. Notification cards and the center follow the same
  shared panel styles and the bar's current color/transparency setting.
- The custom lockscreen and SDDM login themes have separate responsibilities.
  Keep the `hyprlock` PAM dependency and existing idle/suspend timings intact.

## Visual And Interaction Patterns

- Read `quickshell/desktop-bar/PanelStyle.js` and its README before styling panels.
  Use the shared font, text roles, padding, and corner radii. Utility headings are
  16 px, body/control text 13 px, and captions 11-12 px. Calendar dates, weather
  temperatures, and glyphs have intentional size exceptions.
- Panel surfaces follow the bar's selected theme color or transparency with
  blur. Maintain both light and dark theme support; do not reintroduce the
  no-color appearance option.
- Keyboard layout lists share `KeyboardLayoutRow` in the keyboard popup and
  Control Center: follow WiFi's foreground-tinted selected/hover rows, with
  action icons inset inside the row and vertically centered.
- Selectable device/layout rows and Control Center tiles follow WiFi's shared
  `PanelStyle.selectionAlpha` and `selectionBorderWidth` pattern: selected rows
  have a foreground-tinted fill without an outline; inactive rows have a subtle
  foreground border and hover fill. Keep action buttons inside their row,
  vertically centered, without changing the behavior of unrelated action buttons.
  Use the shared WiFi row metrics: 36 px height, 6 px row gap, 10 px leading
  inset, 36 px text inset, 2 px title/detail gap, and 24×24 px action buttons
  with 4 px inset and 6 px spacing. Keep two-line labels vertically centered.
- Use subtle foreground-colored dividers and existing `PanelButton`,
  `PanelSwitch`, `BarTooltip`, and `ThemedPopup` components where appropriate.
  Keep hover tooltips short and theme-aware; do not introduce bar hover fills.
- Keep rounded corners, centered icons, consistent gaps, and stable dimensions.
  Corner choices (Square, Rounded, Extra Rounded) use the shared DesktopStyle
  preference for Eitr surfaces, Walker and compositor window decorations; theme
  regeneration and reloads must preserve it. Keep circular status dots and slider
  thumbs circular. Notifications get a 1 px outline (no glow or exterior shadow):
  the theme accent for normal urgency, the theme's color1 for critical, none for
  subdued low-priority cards, in history and popups.
  Changing values must not shift bar items. Match icon sizes visually, not just
  by font size, since glyph shapes differ.
- The date/time stays exactly screen-centered regardless of neighboring items.
  The Main display switch in a monitor's Display panel settings selects the bar's
  primary screen and saves it in the machine-local `hypr/primary-display` file. If the chosen display is
  disconnected, fall back to an available one. Until a choice is saved, use the
  first connected output in the machine-local `hypr/preferred-outputs`, else the
  largest active display. Do not commit primary-display or preferred-outputs.
- Shared `hypr/hyprland.lua` stays generic: automatic monitor layout and no
  connector names, input device names, or other machine-specific settings.
  Those belong in the Git-ignored `~/.config/hypr/local.lua`, loaded last and
  error-guarded; the owner's layout is kept in `hypr/local.lua.example` and
  `hypr/preferred-outputs.example`. Update the examples, not the shared file,
  when the owner's hardware changes.
- AI Usage and Hardware icons sit after the workspaces and open on the left,
  followed by the Idle Lock icon, which toggles on click with no panel;
  calendar/weather open centered; other controls open on the right. Panels
  share the bar's Wayland surface and attach directly to its actual edge with
  inward-curved corners and continuous blur. Unfold them inward on opening and
  fold them back on dismissal. Keep content padded inside the curved surface.
  Hardware uses one icon, with CPU/GPU/RAM, only the root-drive Storage data and
  Network (connection and adapter speed) inside the popup. Growing content must stay within the usable screen.
- Empty-bar double-left-click cycles Theme Color, Blur, Clear and Website (the site palette
  with its gold labels), double-right-click cycles
  the Full, Centered, Tabs, Islands, Dynamic and Drop layouts, and left drag changes the screen edge. These settings
  persist in `bar-settings.json` and also appear under Settings > Desktop > Desktop Bar.
  Centered mode shows only the clock until hovered or pinned. Expansion preserves
  icon order and the clock's exact screen center on all four edges; pin sits
  between media and clock. Keep it expanded during panel use/dragging. Its panels
  use detached rounded surfaces beside the bar, centered along its axis, with
  the live Hyprland inter-window gap and existing 320 ms reveal. Full-bar panels
  keep their connected surfaces. Gaps must pass clicks through.
- Panels close on outside click or Escape, not merely when the pointer leaves.
  Use the shared DockPanel and PanelSurface components for bar controls.
  Full-bar panel backgrounds stay attached to the bar with fluid concave joins.
  Twice Hyprland's outer gaps inset the content on all four sides, not the attached
  surface. Do not align glyph centers at the expense of button backgrounds or
  add duplicate per-panel padding above the shared content frame.
- Collapse icons is on by default. Full, Tabs, expanded Centered and Islands start
  with their right-side status icons collapsed, except notifications and battery.
  The manual toggle has no auto-close timer. Turning the setting off keeps the
  available status icons visible and removes the toggle. Dynamic and Drop use
  their own status presentation. Preserve the arrow direction and icon order.
- Focus is a separate Style preset, controlled by `eitr focus on|off|toggle|status`,
  Walker's Settings > Desktop > Focus and the Settings window's Focus page. Its machine-local preference preserves
  normal bar settings; native groups provide tabs and up to four panes per monitor.
  Focus strips have square edges and show only tabs, clock and network/battery status.
- Tabs: a thin edge strip with three content-sized tabs (left, centre, right)
  joined by rounded 45° slopes, square at the screen edges; it ignores the corner
  preference. Its panels float detached at their Full-layout positions, and the
  weather always shows after the clock in the centre tab. Side style Straight (`sideStyle`,
  also Centered's) replaces the slopes with straight sides and rounded free corners, and
  straight Tabs drop the strip between the tabs.
- Island style (`islandStyle`, Settings > Desktop Bar > Layout) applies to Islands, Dynamic and
  Drop: Floating as described below, or Attached: pills against the screen edge with no gap,
  square on the edge side with straight sides (`EdgeSlopes.attached`), cards growing from the
  edge the same way, and only the pill depth reserved.
- Islands: content-sized pills for logo, Overview/workspaces, AI/Hardware/Idle Lock,
  clock, weather, conditional media/capture and status, preserving icon order and
  Full spacing. Pills are always fully rounded (ignoring the corner preference) and float half the live outer gap
  off the screen edge, with the full gap between pills. Reserve pill depth plus that
  half gap; gaps pass clicks through.
  Clock remains screen-centred. Opening a panel grows a card out of its pill toward
  the pill's free side and pushes neighbouring pills aside; the pill hides under the
  card until it has shrunk back.
  The status pill contains the right-side toggle when Collapse icons is on.
- Dynamic: uses the shared BarMoments owner for notification, level, song, Bluetooth and keyboard moments; three full-pill islands side by side at the screen centre (always fully
  rounded, ignoring the corner preference): logo, time-only clock exactly centred at
  rest, network/battery; while a player is present, a media island (controls and
  equalizer) sits between logo and clock. Hover expands one island along the bar (the clock island then
  shows date, AM/PM and weather; the time stays centred and the island grows only on the
  side that gains content); a moment under the pointer is held; 320 ms, instant with
  Reduce motion, collapse after 350 ms. Opening a panel grows its island into the panel
  (no separate surface) and the other islands slide aside. Reserve resting depth plus
  half the outer gap; empty space passes clicks through.
- Drop: one full pill with only the time, exactly centred on the bar's edge (always
  fully rounded, theme colour and blur), reusing Dynamic's island. With auto-hide nothing
  stays on screen: a drop in the bar's colour falls out of the edge and swells into the
  pill (closing the dashboard retracts card and bar in one motion). Click grows the pill
  into its dashboard (`panels/DropDashboard.qml`, pages in `drop/`), right-click
  opens it on Quick controls; pages swipe sideways and wrap; Quick controls and Plugins are embedded Control Center pages and Display, Streaming, Hardware and AI Usage the bar's own panels, plugin items follow the pages on one scrolling left rail; (its WiFi, Bluetooth, Sound and Microphone tiles open in place, also in the Control Center itself); the rail sits inside the card on its leading side (top on side edges; Weather has no plugin pill), use per-pill input regions, and open plugin panels in place with Back. The dashboard never opens
  another panel: everything (weather, a day's plans, WiFi/Bluetooth/audio devices, an
  assistant's limits) opens in place with a back arrow. `bar/DropPillActivity.qml` adds
  activity around the time (before it recording, next event, timer ring, the update check and found updates while their notification shows, and the note; the
  bell after it; workspace and low-battery flashes; one lyric line on dragging the note
  right), making room
  only on the side that has something while the time keeps the screen centre. Hover grows the visible pill
  into the clock card with the full date, local week, plan dots and available weather.
  Click the card for the dashboard, right-click for Quick controls or click weather
  for the forecast in place. The card grows in 320 ms (instant with Reduce motion),
  collapses after 350 ms away and keeps an auto-hidden bar out while open. Moments, alerts
  and activity gestures take precedence. On top/bottom Drop bars, compact carousels grow from the pill and
  follow its auto-hide reveal and retraction. Reserve pill depth plus half the outer gap;
  at rest only the pill takes clicks.
- Clock activity in every layout comes from one `bar/ClockActivityState.qml` per bar: a
  new notification rings the bar's bell (a bell slides out beside the clock where the
  layout hides its own: Drop, Centered collapsed, Dynamic at rest) and holds an
  auto-hidden bar out until its popups go; the timer ring and next-event mark sit in
  `CaptureIndicator` beside the clock (clicking the timer ring opens `Clock` on the matching page, while Control Center > Tools keeps a compact Timer & Focus row), so each layout makes room as for the recording dot;
  low-battery flashes show over the time (`ClockButton`), the workspace number only where
  the workspaces are hidden. BarMoments owns moments once per bar in every layout, controlled by the default-on `moments` boolean. Moments replace clock text (or visible media for songs), hold on hover and defer for panels; Focus suppresses them. Full/Tabs keep neighbours fixed; collapsed Centered, Islands and Drop grow around the screen-centred clock. Level keys and panel sliders use swayosd only with moments off or Focus on; levels outrank critical moments and show beside open panels except in Drop.
- Keep calendar height fixed with six week rows. Weather city choices are
  session-only; the city close button restores the default geolocation.
- Media is hidden when no eligible player exists; meetings are excluded. Keep
  its compact controls and song-name tooltip on the animated equalizer. Dragging the
  equalizer left swaps it for one lyric line (`media/LyricLine.qml`). The Media panel
  and Drop's Media page are one `media/MediaPage.qml`.
- WiFi separates Connected, Known Networks, and Other Networks. Saved offline
  networks remain listed. Do not show fake signal percentages for offline rows.
- Workspace style examples must match the actual bar markers. Start with five
  numbered workspaces; expand sequentially through the current or highest occupied
  workspace, capped at ten. Remove extra empty markers after leaving them.
  Preserve dual-monitor assignments. The Overview icon precedes
  the workspace markers and shows only occupied numbered workspaces, using
  in-memory previews with no saved screenshots. Keep equal left-group spacing
  and centered icon/marker alignment on all bar edges. Right-side controls use
  the same icon-slot dimensions and spacing as the left group.
  Overview always uses a theme-tinted blurred background, independent of bar
  appearance. Stagger preview entrances in workspace order, finishing within
  one second; all Overview dismissal paths must be instant, with no closing effect.
- Wallpaper/theme changes should not emit success notifications. Preserve both
  Walker selection and the desktop carousel workflows.
- Theme-generator changes must accompany edits to generated styles so the next
  theme switch does not undo the fix. Use portable names and `$HOME` paths, not
  personal names or upstream branding for new components.

## Safety And Verification

- Factory reset means restoring the complete first-login system, settings and
  user data. Require two separate destructive-action warnings and a typed
  confirmation; never perform it on the running root/home filesystems. Keep
  the read-only baseline outside ordinary Snapper lists and cleanup, and verify
  coordinated system/home/boot recovery in an isolated VM before enabling it.
  Do not claim snapshots are undeletable by root or that installation works
  offline until the complete package payload has passed disconnected testing.

- Never test by disconnecting WiFi/Bluetooth, changing audio devices or levels,
  starting/stopping recordings or streams, locking, suspending, or logging out.
  Use read-only queries and mocks; ask before exercising disruptive actions.
- Never restart SDDM during a session. The owner permits Elephant restarts without
  asking; verify its `KillMode=process` protection before restarting it. Ask before
  restarting other services that could disrupt work, unless permission was given
  for the current task. Prefer Quickshell auto-reload and config-only Hyprland reload.
- Boot, disk, LUKS/TPM, Secure Boot and PAM changes stay explicit `eitr-system`
  actions behind typed confirmation, with backups or a documented undo. The
  installer may only offer them (`distro/bootloader/setup.sh --offer`); never
  automate sbctl key enrollment, initramfs `HOOKS` edits or `limine-update`.
  systemd-boot snapshot booting is unsupported. Laptop-only features (power
  profiles, battery limit) must stay hidden or refused without a system battery.
- Do not uninstall packages, delete configs, or weaken credential permissions
  without explicit authorization. Keep WiFi QR secrets out of files and argv.
- Inspect screenshots for clipping, alignment, and theme consistency without
  publishing private screen content. Close any test menus afterward.
- `bash tools/check.sh` runs every repository check (CI runs the same script;
  `--list` shows stages to run individually). Run focused checks appropriate
  to the change, for example:

```sh
/usr/lib/qt6/bin/qmllint --silent quickshell/desktop-bar/ChangedComponent.qml
python3 -m unittest discover -s quickshell/desktop-bar/tests
python3 -m unittest discover -s walker/tests
node quickshell/desktop-bar/tests/test_media_model.js
luac -p hypr/hyprland.lua
bash -n path/to/changed-script.sh
hyprctl configerrors
git diff --check
```

`hyprctl` checks require the live session. Use the Qt 6 linter, not the older
`qmllint` on PATH. Do not claim unperformed tests or end with a push still running.

## Recurring Review Findings

Check these before committing; reviews keep catching them.

- Pages grow one feature at a time into grab-bag files: before adding to a Settings
  page, panel or helper, check its size; split it by responsibility when the addition
  would pass the limit without a real reason to stay whole. Briefs for delegated work
  state the limit and the reuse rule.

- One control, one look: dropdowns, buttons, text fields and switches are Eitr's shared
  components (`ChoiceDropdown`, `PanelButton`, `PanelTextField`, `PanelSwitch`) everywhere,
  including official plugins, which get them through `api.controls` (see `distro/PLUGINS.md`).
  Never hand-build a look-alike control in a page, panel or plugin; extend the shared one.
  Every dropdown is the outlined `ChoiceDropdown`: its title in `floatingLabel` on the
  border and its explanation in `helperText` below, never a `ControlRow` label beside a
  plain box. `test_control_rows.py` fails on a `ChoiceDropdown` without `floatingLabel`
  or a `ComboBox`.
- A new QML type under `quickshell/desktop-bar`, including its subfolders, must be
  listed with its relative path in the root `qmldir`,
  or the running bar cannot find it even though `qmllint` passes.
- Workspace styles and lockscreen designs are owned by `tools/choice-lists.json`
  (ids, alphabetical order and translation labels). Run `python3 tools/choice-lists.py`
  to update the Python, QML and Elephant projections, then update enumerations and
  counts in the README and Handbook. Bar layouts, bar appearances and update channels
  live there too, in their double-click/menu order, with labels, icons (hex code points)
  and descriptions; the tool generates `quickshell/desktop-bar/ChoiceLists.js`,
  `distro/lib/eitr_choice_lists.py` and `elephant/choice-lists.lua`, which every front end
  reads. Never write those lists inline; `i18n-build.py` collects their labels. `tools/choice-lists.py --check` verifies these
  copies, documentation and shipped designs; `tools/check.sh` runs it. Keep renderer
  behavior separate from the catalog and regenerate i18n if translation keys change.
- After editing `handbook/content/*.md`, rebuild `catalog.json` with
  `handbook-build.py`; `--check` fails otherwise.
- A new folder inside a theme needs `test_theme_schema.py`, the `eitr-artwork`
  glob and the `eitr-desktop` removal line. Renaming or deleting wallpapers also
  updates `artwork.md`, `references/*.json`, `distro/artwork.json` patterns,
  `branding/ART-DIRECTION.md` and `website/scripts/sync-art.mjs`.
- Run tests through `bash tools/check.sh`. The desktop session exports
  `XDG_CONFIG_HOME`/`XDG_CACHE_HOME`, which win over a patched `Path.home()`, so a
  direct run can write fixtures into the owner's real home (a saved wallpaper
  pointing at a deleted temporary image is a black desktop at the next login).
  Test modules that patch `Path.home()` import `setUpModule` and
  `tearDownModule` from `walker/tests/home_isolation.py`.
- Verify visuals without capturing private windows: render QML offscreen
  (`QT_QPA_PLATFORM=offscreen` and `grabToImage`) or take a screenshot only
  while the overlay under test covers the whole screen. Delete test captures.
- Start long-running test shells as transient `systemd-run --user` units and
  stop them afterwards; processes backgrounded from a tool shell die with it.
- The public ISO bucket (Cloudflare R2 `eitr-downloads`) keeps exactly one ISO.
  When publishing a new ISO, delete the previous one first, then upload, then
  verify; never leave two ISOs stored (`distro/RELEASES.md`, Downloads).
  The whole bucket (ISO plus the `repo/` and `repo-testing/` package folders)
  must stay under R2's free 10 GB. Check its total before and after every ISO
  upload and every package publish, and stop to ask if a step would pass it.
- Build and release tools (`handbook-build.py`, `i18n-build.py`, the package `check()`)
  read the tree they build, never `/usr/share/eitr`: the package check runs before
  anything is installed. Build packages only from committed code (`git archive HEAD`).
- Check real hardware, not just the VM, for shared-data changes: a burst of requests,
  real result shapes and slow commands only showed up there.
- Another agent may be editing this checkout. Read `git status` and stage
  explicit paths; never stage website build output.

Lockscreen design sources stay in this repository. Only Eitr is built in; eight optional signed packages own the other designs and per-design login manifests. Eitr Store manages installation; Settings and Walker choose among installed designs.
