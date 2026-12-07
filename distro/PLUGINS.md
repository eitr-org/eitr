# Plugin author guide

## Schema version 1

Declare `"schemaVersion": 1` in the root `eitr-plugin.json`. A missing field is
accepted as version 1 for existing plugins, with a review reminder. Version 2 adds the optional visual declarations below; a higher integer requires a newer Eitr. Booleans are not versions.

Version 1 fields and hook names will not change meaning or be removed within
1.x. Additions are optional fields. A breaking change requires schemaVersion 2;
Eitr will support both versions for at least one release.

The manifest is a JSON object of at most 64 KiB, without duplicate or unknown
keys. Required fields:

- `id`: up to 64 lowercase letters/digits, separated by single hyphens; stable
  across updates and unique among installed plugins.
- `name`, `author`, `version`: nonblank display strings, at most 256 characters.
  `version` is the author's display version; approval pins a Git commit.
- `description`: nonblank summary, at most 72 characters.
- `rows`: 1–20 actions (0–20 for a schema version 2 plugin that declares `ui` components). Each requires `title` and `description` (at most 72
  characters) and `run`. Optional `icon` is a nonblank string up to 64 characters;
  optional `arguments` is an array of at most 64 fixed strings, each at most 4096
  characters. Empty arguments are allowed; control characters are refused.

Optional fields are `schemaVersion`, `service`, `packages` and `hooks`. Display text rejects
control characters. `run` names an executable file inside the repository, never
an absolute path or a path containing `..`. Symlinks anywhere in a plugin are
refused. Submodules are not initialized.

## Official plugins

Plugins from Eitr's own repository, `github.com/eitr-org/eitr-plugins`, are shown as
**Official Eitr plugin** in Walker rows, the safety page, reviews and update
summaries. Trust follows the repository address (HTTPS or SSH spelling), never a
manifest's author field: any repository can claim to be by "The Eitr project". Official
plugins still run with your account's full permissions and go through the same
commit review.

## AI advice before installation

Press **A: Ask the AI to check** in the install review when your installed default
assistant supports a text-only check. Ollama and Claude qualify. Other defaults
get a short translated explanation naming the assistant; Eitr never substitutes
another assistant automatically. Assistant Access never adds permissions here.

The assistant receives serialized text from a fresh temporary copy of the whole
repository, with the selected folder identified for indexed repositories. Git
metadata is excluded. Home secrets, credentials and real configuration are never
added to the prompt. No repository code runs. The model has no tools: no shell,
file reads/writes, web, MCP, skills or subagents. Claude uses the selected Claude
account and sends the repository text to its provider; Ollama stays local.

Claude runs non-interactively with every tool disabled, safe mode, no settings
sources and strict MCP configuration without any MCP config. User hooks and
plugins are disabled. The prompt travels on stdin, never argv. No permission-bypass
flags are used. See [the exact command and per-assistant reasoning](ASSISTANT-STARTUP.md#advice-before-git-plugin-installation).

The report describes commands, login hooks, services, files, network access,
permissions, obfuscation and unusual code, and flags repository text that tries
to steer the reviewer. Binary contents are listed as uninspected. The serialized
text budget, including JSON and instructions, is **400 KiB for Claude** and
**24 KiB for Ollama** (32,768-token context with 4,096 output tokens). Copies
are limited to 32 MiB and 1,000 files. Larger inputs are refused, never truncated.
Scroll reports with PgUp/PgDn.

**AI can miss things. This is advice, not approval. The full-permissions warning
still applies.** This translated notice comes from Eitr, not the model. Enter
installs and Esc cancels, including while checking; either decision kills and
reaps a pending worker and deletes its temporary copy. Errors, empty answers and
a 180-second timeout return to the same review. Nothing installs automatically.
The JSON Git theme backend is documented in [THEMES.md](THEMES.md). Themes are data-only packages and do not use plugin execution or approval flows.

## Checking and updating plugins

System Update only checks for new plugin commits, including when packages are
current. It fetches Git metadata into the existing installed repository cache,
without checking out new code, changing approved commits or running plugin code.
`plugins.py check` prints JSON mapping checked plugin IDs to their new commit counts (including zero);
a plugin from a repository with several plugins counts only commits that change its
own folder, and updating it skips commits that leave that folder unchanged.
Network errors are silently ignored. The last check is saved in the machine-local
`$XDG_STATE_HOME/eitr/plugin-updates.json`, tied to each approved commit.

When the last check found an update, use **Update Plugins** next to **Add Plugins** in **Control Center > Plugins**,
**Plugins > Update Plugins**, or `eitr plugin update [ID]` to review
and install updates. Each plugin keeps the same diffs, risk flags and confirmation.
The Plugins list shows a small ↑ mark and details show **Update available** when
the last check found new commits.

## Repositories containing several plugins

Single-plugin repositories keep their root `eitr-plugin.json`. To offer several
plugins, instead put this index at the repository root:

```json
{
  "schemaVersion": 1,
  "plugins": [
    {"id": "weather", "path": "plugins/weather"},
    {"id": "calendar", "path": "plugins/calendar"}
  ]
}
```

Each indexed folder contains its own valid `eitr-plugin.json` with the matching
`id`. All command, QML, icon and preview paths are relative to that folder, so
plugins cannot use files in sibling folders. The index accepts exactly these
keys, schema version 1 (an integer), and 1–100 entries. IDs and paths are unique;
folders cannot overlap. Paths must be normalized relative directories inside the
repository: no absolute paths, `..`, dot segments, backslashes or symlinks.
Duplicate JSON keys, unknown keys, invalid manifests and an index over 64 KiB
are rejected before selection. Symlinks anywhere in the repository are refused.
When an index exists, it is authoritative; a root manifest is not a fallback.

Add Plugins downloads once after the existing safety confirmation. Its picker
lists names, descriptions and icon paths; arrows move, Space selects one or more,
Enter proceeds to individual reviews and Escape cancels. The terminal displays
icon paths as text. No plugin code runs to generate this list. Every selected
plugin receives the same author, source, exact commit, code and risk review as a
single-plugin repository; declining a review skips only that plugin. Choosing
nothing installs nothing. Selection itself grants no execution permission.
Plugins that are already installed show as Installed and cannot be selected; a
single-plugin repository that is already installed is refused before anything
is downloaded, pointing to Control Center > Plugins to update or remove it.

Approved siblings share one stored repository snapshot per commit. Each record
pins its own commit and folder. Update reviews only that plugin's folder and
commit changes, refuses rewritten history or a moved/missing indexed folder,
and leaves siblings at their previous commits. Old snapshots remain until the
last installed plugin stops referencing them. Removing one plugin preserves its
siblings. Control Center > Plugins shows the source URL and folder in details.
The official collection is `https://github.com/eitr-org/eitr-plugins`; its `eitr-plugins.json` index lists the plugins it holds.

## Execution

Rows launch as the current user, detached, with the plugin directory as their
working directory and the desktop process's environment. The executable and
arguments form argv: no shell expansion, interpolation or command string is
performed. Use an executable script with a shebang. Plugins have the user's
full permissions; they are not sandboxed or reviewed by Eitr. Installation and
updates require review before any plugin command runs.

An optional `service` object accepts `run` and optional `arguments` with the same
validation. Eitr manages one systemd user service, enabled at login and started
on approval, with `NoNewPrivileges=yes`, `Restart=on-failure` and `RestartSec=5`.
Its working directory and environment are the user manager's defaults, rather
than the plugin directory. Use paths relative to your script's location there.
Removal disables and stops the service but cannot undo changes a plugin made.

## Event hooks

`hooks` maps event names to objects with `run` and optional `arguments`, using
the row command validation:

```json
"hooks": {
  "theme-changed": {"run": "notify.sh", "arguments": ["Theme changed"]}
}
```

- `theme-changed`: after the theme switch finishes; `EITR_THEME` is the theme id.
- `wallpaper-changed`: after wallpaper application; `EITR_WALLPAPER` is its
  absolute path.
- `after-update`: after System Update installed updates successfully. A check
  that finds nothing to update, and the terminal-only `eitr update pacman`,
  `aur` and `full` commands, do not emit it.
- `login`: once per desktop session after the bar starts.

Hooks run as the user, with argv, plugin working directory and inherited desktop
environment, plus `EITR_EVENT` and the relevant context above. Unrelated Eitr
event context is removed. System Update waits for its hooks before releasing the
bar reload. Theme changes, wallpaper changes and login dispatch hooks in the
background. Each hook has a 30-second timeout and its process group is killed on timeout.
Output, failures and timeouts go to `$XDG_STATE_HOME/eitr/plugin-hooks.log`
(default `~/.local/state/eitr/plugin-hooks.log`). A failure does not stop other
plugins or fail the triggering action. Hooks from separate events may overlap;
authors must handle this. Do not rely on ordering between plugins.

The runner is `eitr plugin hooks EVENT`. Blocklisted plugins, plugins disabled
by organization policy and repositories outside a policy allowlist never run
hooks. Hook declarations appear in install review; added or changed declarations
raise update RISK flags. Hooks are not run during installation or update review.

See `distro/plugins/example/` for a manifest, notification row and theme hook.
The example is documentation and is never installed automatically.

## Visual components (schema version 2)

Version 2 retains all version 1 fields and adds optional `ui` and `capabilities`. Version 1
manifests keep their validation and behavior; they cannot declare `ui`.
`ui` accepts `tiles`, `panels`, `widgets` and `barItems`, each an array of at most eight objects.
Every object requires `id`, `title` (72 characters maximum), and `qml` (a
relative `.qml` path inside the plugin). IDs follow the plugin ID grammar and
must be unique across all four kinds. Optional `icon` is up to eight characters.
Optional `dataCommand` uses the same `{run, arguments}` validation as rows.
Optional `refreshInterval` is milliseconds: zero (on demand), or 1000–3600000;
a nonzero interval requires a data command. Unknown fields are refused.
At most 32 QML files are allowed per visual plugin, each UTF-8, without NUL,
and no larger than 64 KiB. Symlinks are refused anywhere in the repository.

```json
"ui": {
  "tiles": [{"id": "hello", "title": "Hello", "qml": "HelloTile.qml", "panel": "hello-panel"}],
  "panels": [{"id": "hello-panel", "title": "Hello status", "qml": "HelloPanel.qml"}]
}
```

### Eitr controls for plugin QML

`api.controls` holds Eitr's own themed controls as components: `dropdown`
(ChoiceDropdown: `floatingLabel` and `helperText`, which every dropdown sets, `choices`
of `{value, label}`, `current`, `available`, signal `chosen(value)`), `button` (PanelButton: `text`, or `icon: true` with a glyph as
`text`; signal `clicked()`), `textField` (PanelTextField), `textArea` (PanelTextArea: `text`,
`placeholderText`, `maximumLines`, default 5, `minimumHeight`; it grows with the text up
to that many lines and then scrolls; Enter emits `submitted()`, Shift+Enter adds a line;
older desktops lack it, so fall back to `textField`) and `toggle` (PanelSwitch:
`checked`, signal `toggled()`). They already follow the theme, corners and
fonts. Use them instead of drawing look-alike controls, so plugins match the desktop:

```qml
Loader {
    sourceComponent: api.controls.dropdown
    width: parent.width
    onLoaded: {
        item.floatingLabel = "Count";
        item.helperText = "How many to show.";
        item.choices = [{value: "1", label: "1"}, {value: "2", label: "2"}];
        item.current = Qt.binding(() => String(settings.count));
        item.chosen.connect(value => save(Number(value)));
    }
}
```

`api.controls.countBadge` is a themed overlay for an icon slot. Fill the slot
with a Loader and bind its item's `count`. The badge is hidden at zero and
displays `99+` above 99 without changing the icon slot's size. Plugins supporting
older Eitr versions can check for the component before loading it.

```qml
Loader {
    anchors.fill: parent
    sourceComponent: api.controls.countBadge || null
    onLoaded: item.count = Qt.binding(() => unreadCount)
}
```

Tiles appear at the end of **Control Center > General**, under **Plugins**, only
when tiles are declared. The host draws each 36 px row: declared icon centred
in the 10 px leading slot, title at 36 px, and optional caption with a 2 px gap.
With `look: "eitr"` (the default), plugin tile QML supplies `api.detail` and optional trailing content (root
`implicitWidth`, capped at 96 px); the host supplies the title and row. With `look: "custom"`, QML fills the whole fixed 36 px high, full-width slot and draws everything. The host only handles click/Return/Space, keyboard focus and the focus ring.
Declare `panel` on a tile or bar item to name one of this plugin's panels. The host handles
click, Return and Space. Panels replace the tiles; by default the host shows a back chevron and title.
Back or Escape returns to tiles; another Escape closes Control Center.
Panel height follows the root `implicitHeight`, scrolling above 360 px.
Placements are prefetched in the background, retained while closed, and refreshed
on installation, update, removal and re-enabling, without open-page polling.

Every root component must be a QtQuick Item and declare
`required property var api`. The injected object exposes:

- `foreground`, `background`, `accent`: optional live theme colors.
- `palette`: full theme palette, including `color0`–`color15` and named roles from colors.toml. `themeChanged()` signals changes to the palette or style helpers.
- `fontFamily`, `bodySize`, `captionSize`, `headingSize`, `radius`: shared style.
- `barTextSize`: text in a bar item, bold, so it matches the clock and weather.
- `clockFormat`: the bar’s live `"12h"` or `"24h"` preference.
- `title`, `icon`: this component's manifest labels.
- `runDataCommand()`: runs only this component's declared argv, with its plugin
  directory as cwd. Repeated calls while busy are ignored. Runs on component
  load and at `refreshInterval` while the General page is open.
- `loading`, `dataText`, `dataError`: command progress, UTF-8 stdout and helper
  error text. Commands time out after ten seconds and output above 64 KiB is
  refused. Do not use this helper for unbounded output or background jobs.
- `detail`: writable optional tile caption; on a bar item, the text after the title in its tooltip.
- `instance`: read-only string identifier for the current widget copy (empty outside widgets).
- `surface`: read-only `"panel"` or `"none"` surface mode configured for the entry.
- `instanceData`, `instanceDataReady`, `instanceDataLoaded()`, `saveInstanceData(value)`: per-instance JSON storage (up to 256 KiB) saved atomically under `$XDG_DATA_HOME/eitr/plugin-data/<plugin>/<id>/<instance>.json` and deleted when that widget copy is removed.
- `acceptsKeyboard`, `keyboardFocus`, `releaseKeyboard()`, `keyboardReleased()`: desktop behind-windows keyboard opt-in (`WlrKeyboardFocus.OnDemand`) when hovered/focused, dropping immediately back to `WlrKeyboardFocus.None` on `releaseKeyboard()` or clicking elsewhere.
- `hardware`: read-only live CPU/GPU/RAM/storage/network snapshot when capability `"hardware"` is declared and the widget is live (`null` otherwise).
- `openPanel(id)`: in-panel navigation to a panel belonging to the same plugin.
- `reportError(message)`: reports a fatal component error and unloads it.

The Loader checks status and replaces failed content with an inline error.
Failures are logged to `$XDG_STATE_HOME/eitr/plugin-ui.log`. After three load
or reported errors across a plugin's components, its visual components are
persistently disabled (including after updates). The tile shows how to reset:
`eitr plugin enable-ui ID`. Close and reopen General to retry before the
threshold; after resetting, the next refresh reloads the component. Script rows,
hooks and services retain their existing independent behavior. Policy and
blocklist refusals also hide visual components. Disabled state lives in
`$XDG_STATE_HOME/eitr/plugin-ui.json`.

**QML is not a sandbox.** Components run inside the bar with the user's full
permissions. The API is a supported interface, not a security boundary: QML
can import other modules, execute code and reach its environment. Loader error
handling cannot contain infinite loops or native crashes. Authors should catch their own fatal runtime errors and call
`reportError`. Install only trusted code. No in-process host can promise crash
isolation against arbitrary plugin code.

Install review lists every QML file, including helpers not declared as entry
points, and displays its full source without executing it. Added, changed or
removed QML raises update RISK flags. Visual updates open the full scrollable
diff before approval and display the candidate's full QML sources as well.
The example includes HelloTile.qml and HelloPanel.qml; select Hello to open
its status panel. It is never installed automatically.


### Desktop widgets and bar items

A newly installed plugin's `barItems` are placed on the bar; removing one keeps it
hidden across updates. Nothing in `widgets` appears until the user places it from
**Control Center > Plugins** or **Plugins > Installed Plugins > plugin > Visuals**.
Widgets require a monitor choice. Each widget supports optional integer
`minWidth`, `minHeight` (default 96), `defaultWidth`, `defaultHeight` (default 192),
with `24 <= min <= default <= 4096` in logical pixels. Like tiles, both kinds
support `dataCommand` and `refreshInterval`. Bar items may name a declared `panel`.
The example's ClockWidget.qml and StatusDot.qml demonstrate both kinds.

Widgets use individual bottom-layer Wayland surfaces, behind ordinary windows,
with input limited to each widget rectangle by default. Their appearance belongs to the author. Eitr backgrounds and theme helpers are optional. Widgets do not expose a programmatic duplicate call; additional copies are created through the host's **Duplicate** action in the right-click menu or Control Center. Behind-windows widgets that accept text input set `api.acceptsKeyboard = true` so clicks grant temporary `OnDemand` keyboard focus without stealing global shortcuts on idle hover, and call `api.releaseKeyboard()` (for example on `Escape`) or lose focus when clicking elsewhere. The placed widget’s **Edit position** action exposes
move and resize handles on a stable monitor-sized editing surface; **Done** leaves edit mode. Motion follows the pointer without snapping until release. Geometry then snaps to the
Hyprland inner gap and is clamped to the monitor's usable area, including reserved
edges. If the screen is smaller than a declared minimum, fitting the screen wins.
Positions are stored in logical monitor-local coordinates. Disconnecting a monitor
hides its widgets and keeps their placements; reconnecting restores them.

`$XDG_CONFIG_HOME/eitr/plugin-placements.json` is machine-local and never shipped:
`{"version":3,"widgets":[{"plugin":"example","id":"clock","instance":"3f9a0c12","monitor":"DP-1",
"x":24,"y":48,"width":240,"height":144,"aboveWindows":false,"rotation":90}],"barItems":[{"plugin":"example",
"id":"status-dot"}]}`. A widget can be placed any number of times, also several times on
one display: each copy is named by `instance` (eight lowercase hex digits), and
`monitor`, geometry, `rotation` (whole degrees 0–359, left out when 0), `surface` and
`aboveWindows` belong to that copy. Versions 1 and 2 had one copy per display; they are
read with an instance derived from the display name and written as version 3 on the
next change. Edits use the manager's lock and atomic writer. Removing
or updating a plugin preserves preferences, so a later matching declaration can
restore the placement. Removing a widget from a missing monitor is available in
both management interfaces. Edit mode is session-only.

The helper changes one copy at a time: `plugins.py place PLUGIN WIDGET --monitor M --new`
adds a copy and prints its instance; `duplicate --instance I [--geometry JSON]` copies
one (Eitr's controls place it at the display's top left); `move --instance I --monitor M [--geometry JSON]`, `rotate
--instance I --rotation DEGREES`, `surface`, `toggle-layer`, `place --geometry` and
`unplace` take `--instance`. Without `--instance`, `--monitor` still names that
display's first copy, as a bar started before version 3 asks.

A rotated copy turns about its centre. Its layer surface is the rotated bounding box,
moved inside the usable area when it would cross an edge, and its input region is that
box, so no corner is clipped. Edit-mode moves follow the pointer on screen; the resize
grip still sizes the unrotated widget. Duplicate offsets the copy by 24 px, back up and
left where it would leave the screen; moving to another display keeps size and settings
and clamps the position to that display.

Bar items accept four optional named slots in schema 2. Omitting `slot` keeps the
legacy `status` default. Settings > Plugins > a plugin > On the bar lets the user
override each item's slot; the optional `slot` in its bar placement wins over the
manifest. Old placement versions and manifests remain valid.

| Slot | Position | Limit |
| --- | --- | --- |
| `start` | After Idle Lock, following the built-in left group | 4 |
| `clock` | Immediately before the independently centred clock | 2 |
| `clockEnd` | Immediately after the clock | 2 |
| `status` | End of the status group, before notifications | 8 |

Limits apply in saved placement order, independently per slot. Excess items stay
placed but hidden until space in their chosen slot becomes available; they never
spill into another region. Status uses fixed icon slots. Start and the clock slots
use the root's natural width, capped at 960 px (room for ten world clocks), and natural height; the allocation
grows at once for wider content and shrinks only when the content becomes more than
16 px narrower, so a changing digit does not move neighbours. Vertical content rotates as one line.
A zero-sized root is hidden. The Weather host view uses its compact icon vertically.

`eitr-shell desktop-bar ipc call -- panels plugin <id>` opens a placed bar item's panel
exactly as clicking it does (for shortcuts and scripts).

Full shows the slots directly; Centered reveals them when expanded. Tabs includes
start in its left tab, both clock slots in the centre tab and status on the right.
Islands joins start to the hardware pill and gives each clock slot its own pill.
Dynamic reveals start/status in their expanded side islands and both clock slots
in its expanded clock island. Drop hides all bar plugin slots, as before. The
clock keeps its independent screen-centre anchor on all four edges.

### Bundled plugins

Weather (`weather`), AI Usage (`ai-usage`) and Hardware (`hardware`) ship in `eitr-desktop` without a Git
checkout or download. User upgrade migrations and host startup share versioned,
one-time defaults for fresh and existing homes. The machine-local
`$XDG_STATE_HOME/eitr/bundled-plugins.json` marker records that default migration;
package updates never reinstall a removed default or re-enable a disabled one.
If an existing desktop had the external official `hardware` plugin from `eitr-plugins`,
the migration replaces that record in place with the bundled one, preserving placed
widget instances and their settings.
Eitr Store > Installed > Plugins labels them Built in and offers Remove. Discover
can install any of them again from the package copy, offline. Their files update with the
package and have no separate Git update or background service.

Weather places its item in `clockEnd`. The schema-2 `weather` capability supplies `api.weatherWidgetComponent`, the host's
existing Weather view, plus `api.observed`, `api.verticalBar` and `api.compactBarItem`. Icon slots and vertical bars use the compact host view. The view observes
`weather.default` through DesktopData only while displayed. The single bar-data
weather domain still owns caching, location, deadlines and city requests. No plugin
poller or duplicate fetch code is added. The bundled item's panel request reuses
the host's centred weather panel; Drop reuses its existing in-place weather view.
Removing/disabling Weather hides both views and releases their observations. Drop
uses the space for its calendar. Temporary city choices remain session-only.

AI Usage places its item at the start of the left group, ahead of Hardware
and Idle Lock. Its manifest's limits panel opens the native usage view, also
used in Drop. The bar-data `ai.usage` domain still owns provider reads and the
cache. Removing or disabling the plugin hides its icon, Drop page and the Usage
tab in Settings > AI Assistant. The remaining Assistant settings work independently.

Hardware combines its bar item (in `start` after AI Usage, opening the native
CPU/GPU/RAM/Storage/Network panel and Drop's Performance page) and its desktop
widget (`Hardware.qml`, Compact or Detailed layout) in one built-in plugin.
Removing or disabling Hardware removes the bar icon, Drop page and desktop
widget copies, and stops polling `hardware.details`. Under any plugin's details,
each bar item has its own **Show on the bar** switch (hiding the bar item and
closing its bar/Drop panel entry points while keeping the plugin and any desktop
widgets active), and each desktop widget shows how many copies are placed with
its add-widget button.

Status bar items occupy fixed icon slots at the end of the existing right-side group, just before the notifications, with its
normal hidden/show toggle (always shown in Tabs). They have no hover fill and
use short themed tooltips: the plugin's title, followed by `api.detail` when the item sets it
("Phone Link · Phone · 80%"), so a bar item needs no tooltip of its own. Their content is clipped to the slot. Declared panels
use the same attached Full or detached Centered/Tabs geometry, Escape and
outside-click dismissal as built-in controls; their surface is opt-in. The clock's independent screen
centre anchors remain unchanged on every edge and layout.

All four kinds share the loader, style/data API, failure counter and full QML
review. **Re-enable** in Control Center’s Plugins page (or **Re-enable visuals** in Walker) resets the same
counter as `eitr plugin enable-ui ID`. Widgets and visible bar items refresh data
while loaded; tiles and panels refresh while open. The existing QML runtime
limitations still apply; URL-attributed warnings are diagnostic and do not increment the fatal failure counter.


### Audio spectrum (schema version 2)

Declare `"capabilities": ["audio-spectrum"]` at the manifest root. The `weather`
and `hardware` host capabilities are also supported. Unknown names, duplicates and non-array values
are refused. Version 1 cannot declare capabilities. Installation review describes it
as “Reads the system audio spectrum (levels only, no audio is recorded or sent)”.

### Hardware (schema version 2)

Declare `"capabilities": ["hardware"]` at the manifest root to read `api.hardware`
without spawning a separate hardware reader. Installation review describes it as
“Reads system hardware and network throughput metrics (CPU, GPU, RAM, storage, and adapter speeds)”.

While the widget copy is live (`active`, `observing`, visible, enabled and without error),
the host observes `DesktopData` topics `hardware.details` and `throughput.network` (plus
any loaded `network.summary` connection label) through `HardwareConsumer` and releases
the subscription automatically when hidden, unplaced or destroyed. `api.hardware` is `null`
when idle or undeclared, and otherwise exposes:

- `status`, `error`, `identity`
- `sections`: array of `{title, name, usage, rows}` for CPU, GPU (if available), RAM and root Storage
- `network`: `{status, download, upload, interfaces, connection}` in bytes/sec (nullable before the second delta sample)
Adding it raises an update RISK flag. This is playback-monitor analysis only:
the host fixes PipeWire `source = auto` (sink capture), with no microphone or
input-source API. No audio samples are exposed, stored or transmitted.

The component API adds:

- `spectrum`: read-only array of normalized 0..1 levels, empty while inactive.
- `audioActive`: true when a recent spectrum frame contains a nonzero level.
- `spectrumBars`: writable integer, default 64, clamped to 8–128.
- `spectrumFrameRate`: writable integer, default 30, clamped to 1–60 fps.
- `spectrumSmoothing`: writable boolean, default false; requests light smoothing.

For example, set `api.spectrumBars = 48` and `api.spectrumFrameRate = 30` from
`Component.onCompleted`, then bind a Repeater to `api.spectrum` and each bar's
height to its level. A single reference-counted provider serves all visible
components and the media equalizer. It uses the maximum requested count and fps (capped at 128/60), with weighted
area resampling and capped delivery for each consumer. Configuration changes are
debounced by 300 ms, retaining the last frame during restart. Cava smoothing is
enabled only when all consumers are plugins requesting it; otherwise requesting
consumers smooth locally. The media equalizer alone uses 4 bars at 30 fps with
no smoothing section, preserving its original config.
The private cava config supports bars, framerate, monstercat and noise reduction.
The shared stream stops when the last consumer hides or unloads. Failure retries
back off from 500 ms to 30 seconds; missing frames clear after 1.5 seconds.
Silence yields zero levels. This does not depend on MPRIS metadata.

### Live line streams

Each visual declaration may include `dataStream: {"run": "levels.py",
"arguments": ["--fixed-option"]}`. It has exactly the same executable/path/argv
validation as `dataCommand`, and both may coexist. Install review lists the
command; added or changed stream declarations raise update RISK flags.

`api.streamLine` holds the latest complete stdout line without its newline;
`api.streamReceived(line)` fires for each accepted line, including repeated
identical lines. Output is UTF-8 (invalid bytes replaced), capped at 4096 bytes
per line and 60 accepted lines per second. Oversized lines are discarded through
the next newline, excess lines are dropped, partial EOF lines are discarded,
and stderr is discarded. The transport reads bounded chunks and retains only a
bounded partial line; it does not accumulate output or log payloads.

The command runs in the plugin directory only while its component is visible
and enabled. Exits retry with exponential backoff (500 ms–30 s, reset after ten
seconds running). Hiding/unloading stops the supervisor and kills the child
session's process group, including descendants. The Linux supervisor also
cleans up when its parent exits. Commands must flush stdout. These limits bound
the supported transport, not arbitrary trusted QML or escaped process sessions;
plugins still have the user's full permissions.

### Window layers

Each placed widget offers **Show above windows** in Control Center > Plugins and Walker Visuals.
It switches from Bottom to Top and uses an empty input region except during
**Edit position**. Above-window widgets hide while their monitor has a fullscreen
window. Both layers remain on every workspace; monitor-local geometry and
unplug/reconnect behavior are unchanged. Behind windows remains the default.
Placement version 2 adds boolean `aboveWindows` per widget. Version 1 is migrated
in memory with `false`; the next placement edit atomically saves version 2.


### Plugin manager and artwork

Control Center has a dedicated **Plugins** page (`controlCenter show plugins`).
It lists all installed plugins, including disabled ones, as compact icon/name/switch
rows. Select a row for its author, version, description, status, visual placements
and **Preview**. Back or Escape returns to the list.
Add, Update and Remove open the reviewed terminal flows; removal still asks for
confirmation. General keeps only plugin tiles and their panel navigation.

The bar refreshes plugin visuals after installation, update or removal, and
reloads in place once idle. Each
approved visual revision gets its own directory under
`$XDG_CACHE_HOME/eitr/plugin-ui/<id>/<commit>/`. Relative QML imports, scripts
and images load from that revision together. The cache keeps the current and
previously served revisions while the bar switches between them. Services,
Walker actions, hooks and plugin data commands still run from the installed
plugin directory.

`eitr plugin disable ID` stops and disables the service, hides all visuals and
Walker actions, and skips hooks and data streams. `eitr plugin enable ID` checks
policy and the approved commit before restoring the service and declarations.
The boolean `enabled` lives in Eitr's existing `plugins.json` approval record;
missing means enabled. Placements and the independent visual failure counter
survive disable, updates and enable. Reset visual failures with `enable-ui`.

New schema v2 installations require `icon`, a relative path inside the repository:
PNG (square, 64–1024 pixels) or a square self-contained SVG, at most 512 KiB.
SVGs contain shapes only, without entities, external references or scripts.
Optional `preview` is a PNG/JPEG screenshot up to 2 MiB and 3840 pixels on either
axis. Optional `homepage` is an HTTPS URL without credentials. Images must have
valid headers and structure; symlinks and paths escaping the repository are
refused. Install/update review lists artwork paths. Schema v1 and existing v2
plugins without an icon remain readable and use a generic glyph, with a review
note. Existing iconless v2 updates may remain iconless; an update cannot remove
a declared v2 icon.

### Widget options and transparent surfaces

A widget declaration accepts `surface: "panel" | "none"` (default `none`).
The placement can override it with the same field. **Background: Transparent**
sets `none`: the host draws no color, border or blur. Transparent widgets use
`eitr-plugin-transparent`, outside the panel-only `eitr-plugin-widget` blur rule.
Plugin QML may draw any colours, images, shaders or animation, including its own opaque background. Edit mode always
shows the outline, title handle, resize grip and Done control.

Right-click a behind-window widget, or any widget while editing, for the copy's
settings card: **Edit position**, **Duplicate**, **Size** − / + (90% / 110%,
preserving aspect and centre where bounds permit) and **Full width**, **Rotation**
(a 0–359° slider snapping within 3° of quarter turns, 45° turns and **Reset**),
**Display**, **Background**, **Show above windows**, plugin options and **Remove from
desktop**. Each copy's card in Control Center shows the same controls. Size is limited by declared minimums
and the monitor's usable area; fitting the screen takes precedence over minimums.
Full width uses the largest aspect-preserving size that fits the usable screen.
Above-window widgets stay click-through: their options are in **Control Center >
Plugins**, including plugin-declared entries. **Edit widgets** in that page or
Walker Visuals toggles global edit mode (`plugin-widgets edit` IPC); **Done**,
Escape or `plugin-widgets done` exits. Editing temporarily raises widgets above
windows and permits keyboard and pointer input. Dragging uses global pointer coordinates on a stable editing surface and
unsnapped motion; release snaps and atomically saves.

Widgets may call `api.setMenu([{id: "wave", text: "Wave", checked: true}])`.
At most 20 entries are accepted, with unique lowercase alphanumeric/hyphen IDs
(up to 64 characters), nonblank single-line text (up to 72 characters), and an
optional boolean `checked`, and an optional `group` label (single line, up to 32 characters):
entries sharing a group show as one labelled row of choices, ungrouped ones under Style.
Invalid lists leave the previous menu intact.
Handle `api.menuTriggered(id)` through a QML `Connections` object; call `setMenu`
again to update checkmarks. These actions run only in the loaded widget instance,
so each monitor can keep independent state. Menus do not execute shell strings.

### Author-controlled appearance

Following Eitr's style is optional for every visual component. Theme colors,
fonts, sizes and radius are helpers, not requirements. Authors may use any
colors, images, shaders and animations. Relative QML asset paths (for example
`Image { source: "images/logo.png" }`) resolve inside the plugin's own directory,
relative to the QML file; assets are part of the reviewed repository.

Panels accept `surface: "none" | "panel"` (default `none`), integer `width` (320-720 px,
default 400), integer `maxHeight` (200-720 px of content before it scrolls, default 360) and boolean `header`
(default `true`). The plugin area is a free canvas: no host fill, border, tint
or content inset is added unless `panel` is requested. Control Center retains
its existing page surface behind that canvas; bar panels have a transparent
outer surface by default. This one default avoids adding a second panel inside
Control Center while allowing bar panels to draw their own appearance.
`header: false` hides the navigation header; Back/Escape navigation remains.
The outer desktop frame, bounds, scrolling, dismissal and navigation are host UI.

Widgets default to `surface: "none"`; `panel` opts into the Eitr background and
blur. Explicit saved placement choices win over the declaration; without a saved
choice the current declaration wins, falling back to `none`. Edit handles remain
host UI. Bar slots never add hover fills or tint to plugin content. Fixed tile,
bar and widget bounds, clock centring, review, capability checks and visual
failure handling apply regardless of appearance. The example's CustomTile.qml
shows independent purple/yellow colors beside the Eitr-styled Hello tile.

Widget context menus stay open until an action, Escape or an outside click.


### Runtime diagnostics

The Plugins list marks “This plugin has errors” and shows the first message. Select the plugin and choose View error details for selectable diagnostics with plugin ID, file, line and UTC time. The enable switch still disables it in one click. Diagnostics are de-duplicated and kept for this bar session only (50 per plugin, 200 total). Loader failures and QML warnings or JavaScript exceptions with a file URL inside the plugin folder are attributed, including helper components and Qt.createComponent errors that Qt logs. Messages without a plugin URL, swallowed exceptions, infinite loops and native crashes cannot be reliably attributed or isolated. Plugins run with the desktop’s permissions; install only plugins you trust. The existing install review already warns about full permissions, including plugins outside the official collection.

Quickshell 0.3.2 exposes no QML engine warning signal to QML. The host follows only its own instance’s plain-text log (`$XDG_RUNTIME_DIR/quickshell/by-pid/<Quickshell.processId>/log.log`) with `tail -F --pid`, matching file URLs against approved plugin folders. `quickshell log --follow` is not used: it aborts on its own at times, which would show up as a crash. It does not read other instances. The file URL boundary includes the trailing slash, so sibling folders cannot match. A Loader error also records a fallback diagnostic with line 0 when Qt supplies no location. Warnings do not unload components or increment the persistent fatal failure counter. Diagnostics are not a security boundary: trusted plugin code can spoof log messages or interfere with the host.

A `Qt.createComponent()` failure returned silently to plugin code is not observable by the host: the installed API provides no engine warning signal or interception hook for that call. The author must log `errorString()` or call `api.reportError()`. Exceptions caught by plugin code and messages without a file URL likewise have no reliable host attribution.

The bar explicitly starts the registry at startup. Its log reader starts after 500 ms and retries failed launches or exits with exponential back-off (500 ms–30 s), resetting after ten seconds running. Both output channels are consumed; the last stderr message and exit code remain available on the registry for diagnosis. The QML-owned process and retry timers stop when the registry is destroyed, including bar shutdown or reload.

Catalog cards show the manifest’s `preview` screenshot, falling back to a centered
`icon` on a tinted surface, or a generic plugin glyph when neither is declared.
Listing reads only index and manifest blobs; visible cards request artwork on demand.
Plugin download size is unavailable without fetching the remaining blobs.
Catalog installation and updates use the native review described below.

## Catalog media and native reviews

Optional `media` is an ordered array of at most eight objects, each with exactly
`type` (`image` or `video`), `path` and `caption`. Captions may be empty and are
limited to 80 printable characters. Paths must be unique, normalized, relative
regular files inside the plugin folder, without symlinks or parent traversal.
Images use the preview rules: PNG/JPEG, at most 2 MiB and 3840 pixels per axis.
Videos are MP4 (H.264/AAC family) or WebM, at most 24 MiB. Python checks the MP4
`ftyp` box or WebM EBML signature as well as the suffix, without probing codecs
or executing a media tool. Authors must encode a supported codec; container
validation does not establish codec compatibility.

Official and Community cards open a detail sheet with preview then media in
manifest order, components, commands, source and status. The metadata list does
not fetch media blobs. A selected asset alone is downloaded, size-checked and
validated, then cached by commit and path. Video uses Qt Multimedia, loops muted
by default, and stops when selecting another asset or closing details.

Install and Update open a native review, without a terminal. It shows the exact
commit, Git and manifest authors, files, QML source, components, commands and risk
flags; updates also list commits and changed files. Non-official sources show a
stronger trust warning. Optional AI advice uses the same text-only reviewer as
Walker. Confirm (Enter) installs; Cancel (Escape) keeps the existing version.
Policy and blocklist refusals have no confirmation button.

Prepare validates through the installer approval boundary and stores a candidate
under the user cache. The opaque, single-use review token binds its URL, folder,
plugin ID and commit, expires after 15 minutes and is discarded on catalog close.
Confirm rechecks policy, installed state, every file byte, executable bit and
file list against that commit, then uses the existing installation and rollback
transaction. It never resolves HEAD again. Community installs and updates use
only the index's pinned commit. Nothing from a plugin runs before confirmation.

Installed > Add from a Git address accepts HTTPS or SSH, then opens the same
review. An indexed address offers a choice of one available plugin per review. Theme Git
addresses use the data-only theme package validation and their own review.
Official status always follows the address, never the author field.

## System packages

Optional `packages` is an array of at most 32 unique plain pacman package names
(up to 128 characters each), for example `"packages": ["wireguard-tools"]`.
Only enabled official Arch (`core`, `extra`, `multilib`) and `[eitr]` repositories
are accepted. AUR packages, repository prefixes, versions, URLs and local paths
are refused. Unknown names refuse the review, even if installed locally.

Both native and terminal reviews list installed and missing packages. Confirming
allows Eitr's root-owned helper to request the administrator password through
polkit and install only missing packages as dependencies. Existing packages are
not reinstalled or marked as dependencies. The helper validates names and sync
availability again and excludes other repositories from dependency resolution.
Updates adding packages require the same explicit review.

Approval records keep the declared package names installed for each plugin. A small
`plugin-package-installs.json` state journal preserves ownership if package installation
succeeds but the subsequent plugin transaction fails; retry and removal reconcile it. Removal offers
an optional cleanup of those packages and of the dependencies they pulled in, listed in full
before anything is removed. A package is listed only when its install reason is dependency,
no other plugin declares it, and nothing outside the list requires or optionally uses it
(`pacman -Rs` alone ignores optional use). Explicitly installed packages are kept. Shared
ownership moves to another declaring plugin on removal. Cleanup rechecks the whole list as
root and removes exactly that list; declining cleanup keeps the system packages.

A plugin keeps anything it saves under `$XDG_DATA_HOME/eitr/plugin-data/<id>/`
(widget instance data lives there too). Removal shows that folder's size and asks
whether to delete it as well, in the terminal flow and as an unticked switch in
the Store; declining keeps it for a later reinstall. A symlinked data folder is
never counted or deleted, and nothing inside it is followed. Data a plugin writes
anywhere else stays behind on removal.
