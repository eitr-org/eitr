# Desktop Bar

## Source layout

The root `qmldir` is the public type registry. Its relative paths export the same
unqualified type names and retain every `singleton` declaration. Components in
subfolders use `import ".."` to resolve that registry, including shared singletons;
JavaScript imports and asset URLs point back to the root. Consumers and plugins
continue to import the shell root. Plugin manifest QML paths still refer to files
inside the plugin, independently of this layout.

| Folder | Responsibility |
| --- | --- |
| `bar/` | Bar window, sections, icons, masks, gestures and Focus strips |
| `panels/` | Settings and status popups, Control Center, chat and Handbook reader |
| `components/` | Shared panel surfaces, controls and presentation primitives |
| `services/` | Data owners, preferences, session state and shared singletons |
| `notifications/` | Notification service, cards, lists, center and popups |
| `plugins/` | Plugin registry, loaders, placements and management UI |
| `dock/` | Edge dock window and content |
| `overview/` | Workspace overview and preview tiles |
| `wallpaper/` | Live wallpaper scenes and realm effects |
| `media/` | Media indicator, strip, card and menu |

`shell.qml` remains the entry point. The preview entry points and
`ReloadPopupSmokeTest.qml` remain at the root to preserve their launch paths.
JavaScript helpers, scripts, assets, shaders, Handbook content and tests retain
their existing directories. No preference, shortcut, unit or IPC path changes.
The package stages these subfolders recursively as shipped code; historical
layout entries continue to describe old home copies. Whole-shell overrides keep
their own tree. Direct component URLs use the paths in `qmldir`.

Settings and workspace colours follow file/directory watches, including atomic
writes and theme symlink replacement. Monitor/configuration events refresh primary
output and gaps, with a 60 s recovery check. The dock also uses window events and
60 s recovery. Idle Lock toggles report their state over IPC (30 s recovery).
Battery stays at 30 s. WiFi glyphs and Focus share one 10 s status query without
IP/route telemetry; network details refresh only while WiFi or Control Center is
open. Hardware and recording details refresh immediately on opening, then every
2 s while open. Hardware identity and unsupported GPU detection are cached for
the broker session; utilization, frequency, temperatures and disk usage remain live.
One OBS status source refreshes every 2 s while an OBS window/process exists;
open recording details supply that snapshot instead. A startup probe discovers
an existing tray instance; subsequent OBS window events activate observation.
Remote details share the broker’s `remote.status` topic and refresh on opening and every 10 s while observed; closed panels
only read policy availability at startup and policy changes. Weather shares one default forecast across screens with a 15 min cache and schedule.
AI usage refreshes on opening and every 5 min only while a usage menu is open.

Live artwork decodes at the output's pixel dimensions. Aurora runs at 20 Hz on
an empty workspace and 5 Hz behind ordinary windows, retaining fullscreen and
Focus pauses. A one-shot Wayland EGL renderer probe detects llvmpipe/softpipe
and explicit software rendering. Software or unavailable EGL keeps Hyprpaper's
selected still image and skips the live scene. At startup, wallpaper preference changes and monitor events, the shared
`eitr_wallpapers` resolver uses a display’s assignment when `perDisplay` is on,
otherwise the global wallpaper or theme default. `eitr/wallpapers.json` stores
`perDisplay` (off by default) and assignments keyed by monitor name. Settings offers
Wallpaper per display; every picker and the next-wallpaper shortcut then targets
the focused monitor. Turning it off keeps assignments for later. Theme changes
clear assignments while keeping the switch setting. Temporary picker previews live only in the runtime directory;
cancel restores saved choices without changing the palette. Bounded Hyprpaper IPC
updates only outputs whose effective image changed, then checks each output,
with one follow-up check after 3 s. Outputs with missing, failed or stale replies
get the same still image from the bar on the background layer, cropped to fill
and decoded at screen size, including ultrawide variants. This fallback follows
Walker and carousel choices and remains visible in Focus mode and during
transitions; it does not animate the reveal. No polling is added.

Login starts the single Elephant service, clipboard watchers, session preparation
and the polkit watchdog independently. It imports the compositor variables first, so
Elephant need not wait for uwsm to finish polling for them; Elephant stops with the
graphical session, so a quick re-login starts it fresh with the new compositor's variables. Walker's GApplication service starts after
bounded session preparation ends, including when a preparation step fails. Walker publishes generated CSS atomically, so a failed generation leaves the previous stylesheet available. The renderer probe
(four-second deadline) and Hyprpaper start beside the bar; only confirmed software
rendering skips Hyprpaper, and only a detected renderer is shared with the wallpaper
component, which otherwise probes again itself. The bar waits at most one second for
Hyprpaper's still frame, then draws the same still image until Hyprpaper answers. The bar's
IPC poll has an eight-second deadline including command time; IPC does not prove
that a frame has been presented. The polkit watchdog starts KDE's agent if the
bar has not registered within fifteen seconds of session startup. The keyring
and idle locking retain their existing startup path. Elephant retains
`KillMode=process`. Plugin hooks start after 12 s and update checks after 45 s.

The last login's milestones live in `$XDG_STATE_HOME/eitr/login-timing.jsonl`
(default `~/.local/state/eitr/login-timing.jsonl`). Each record has an event, a
wall-clock Unix timestamp and Linux CLOCK_BOOTTIME seconds (monotonic, including
suspend). Run `eitr-run lib/eitr_login_timing.py` to print the timeline relative to
session-start; no SDDM/PAM timestamp is collected. Missing readiness marks mean
the corresponding deadline expired, not that the component was ready. The renderer
result is shared with the wallpaper component through the session runtime folder.

Choice menus read a generated settings schema directly in Lua, preserving the
helpers' validation and migration rules. Regenerate that schema after changing
those rules with `python3 tools/login-settings.py` and verify with `--check`.
The bar reads its saved settings with FileView; helper write and summary APIs
remain available. Plugin UI, installed metadata and placements share one helper
snapshot per refresh. Keyboard menus across screens share one event-refreshed
`keyboard.layouts` broker topic instead of starting their own Python readers.

The shared Audio/Mic panel includes a live PipeWire input-level meter. Monitoring runs
only while that panel is open; no audio is written to disk. The meter follows the
shared panel theme and shows zero when the selected microphone is muted.
Devices show readable names (`AudioNames.js` turns "GA104 High Definition Audio
Controller Digital Stereo (HDMI) [34GL750]" into "34GL750") with a type glyph. The
current device is a `ChoiceDropdown` whose list floats over the panel; a row's pencil
button turns the picker row into a name field (Enter saves, Escape cancels), saved by
PipeWire node name in the machine-local `eitr/audio-names.json`.

The desktop bar and its native popups follow the current theme. Shared selectable
rows are 36 px tall with 24 px inset action buttons and 4 px edge insets. WiFi
shows connection status beside the network name. Icon buttons have hover-only
backgrounds and spin their glyph while loading. Shared switches use a compact
36 px track.

Tailscale and Streaming panels put the main state in a header switch (connected,
sharing) that runs Walker's Connect/Disconnect or Start/Stop Sharing rows; before
that is possible the header shows the first step instead (Set Up, Sign In). Details
follow, then Tailscale's devices with direct or relayed paths, or Streaming's Start
at login switch and its everyday actions (Pair a Device, Connect to another PC).
Setup and diagnostic rows sit in the "…" menu, and a footer opens Settings > Streaming. Every control runs the same Walker row through menu-action.py. Streaming uses the Moonlight controller glyph.

Configuration reload errors use a native, padded popup with the bar's live
Theme Color or Blur appearance. Error details are selectable and scroll within
the screen; dismiss with the close button or Escape while focused. Successful
reloads stay quiet. The previous working configuration remains active after a
failed reload. A failure before any configuration loads still uses Quickshell's
built-in fallback, since the custom popup cannot run yet. `services/BarReload.qml`
watches the packaged `/usr/share/eitr/version` stamp and
`PluginRegistry.installedRevision`. It compares both with what the current bar
generation loaded. System Update holds reloads with a runtime PID marker through
its post-update hooks, clears the marker, then sends
`eitr-shell desktop-bar ipc call -- bar reload`. For terminal upgrades the stamp
watch waits for `/var/lib/pacman/db.lck` to clear and gives update triggers five
quiet seconds to settle. The coordinator refreshes the plugin registry for the
new package version and calls `Quickshell.reload(false)` when the bar is idle.

## Debugging bar visibility

Run `eitr-shell desktop-bar ipc call -- bar status` when the bar’s status
chevron disappears. The JSON reports the layout flags, Focus and bar visibility
settings, the `collapseIcons` preference, and whether the status icons are open. For each bar it includes the
resolved right-zone item IDs, whether any can collapse (`hasHideable`),
and the chevron’s QML visibility and width.

## EITR Handbook

Learn > EITR Handbook and SUPER+F1 toggle a centered, movable and resizable window.
Secure Boot is a chapter inside the Handbook; Security contains actions, not a
terminal documentation viewer. The reader has instant chapter/full-text search,
selectable Markdown, local screenshots, Previous/Next and Alt+Left/Right chapter
navigation. Ctrl+F focuses search; Up/Down and Enter pick a match. Page Up/Down
and Ctrl+Home/End scroll the chapter. Code blocks sit on a foreground-tinted
background. Escape, the close button, the compositor close or SUPER+F1 while focused
dismiss it; a click beside it does nothing. Its font, corners and
Blur/Theme Color surface follow desktop preferences. Document links can navigate
chapters or open HTTP(S) references on an explicit click, never run commands.

`handbook/chapters.json` selects Markdown sources, including canonical distro
recovery/network/Secure Boot guides. Run `python3 tools/handbook-build.py` from the
repository after changing them; `--check` detects a stale bundled catalog.
The Shortcuts chapter combines keyboard and mouse references generated from
Learn's `elephant/shortcut-reference.json` projection (shared with indexed
shortcut rows) and `mouse-gestures.sh`, not another maintained table.
Rendering Markdown is a build step using `python-markdown`; the installed reader
uses bundled HTML/Markdown and needs no Python Markdown dependency at runtime.
Screenshots must contain only sanitized EITR UI, with no personal screen content.
The bundle is installed with the desktop defaults and needs no network or pager.
Long chapters render as separate selectable rich-text blocks so scrolling does
not lose earlier text. Opening the reader closes bar panels before taking focus.
The screenshot fixture has no input region and uses example colors/data only.
Stop it with `quickshell ipc -p handbook-preview.qml call -- preview stop` from
this directory: it closes the surface before quitting, avoiding Qt's cursor
teardown abort observed when forcibly exiting a visible preview on Qt 6.12.

A `<!-- eitr-figure: NAME -->` line, then a blank line and one caption paragraph,
places a live figure in a chapter. `tools/handbook-build.py` accepts only the names
in its `FIGURES` list, turns the pair into a
`<figure data-figure="NAME"><figcaption>…</figcaption></figure>` block and requires
translated chapters to keep the English figures in order. The reader draws
`figures/<Name>Figure.qml` (such as `BarAnatomyFigure.qml`) on a card above
the caption; the website shows the caption alone. Figures are static drawings in the
Settings palette built from the shared components (picture cards, Control Center
tiles, the Settings sidebar and cards) with thin gold `FigureCallout` labels; they
start no processes, read no live data and ignore clicks. A figure narrower than its
`minimumWidth` is laid out at that width and scaled down to the reading column.

## Control Center

The chat rail button opens an in-memory conversation with the default assistant.
Enter sends, Shift+Enter adds a line, and Escape returns to the pages. Leaving
chat or closing the panel clears it and cancels the headless request. The helper
sends an allowlisted system summary only on the first turn and never saves chats.

Native panel headings share a small theme-accent rune seal (PanelHeading), and
horizontal section dividers carry a subtle carved diamond (PanelDivider). The
seal replaces a heading's old leading glyph, and a status line under a title is
the heading's subtitle; the Handbook, like Settings, shows the Eitr logo in its sidebar header instead.
Compact recording controls use only the seal; Calendar retains its date typography.
Weather carries a small seal before the city instead of a heading row, Hardware's
sections show a CPU, GPU, RAM or Storage icon before their titles, and the
workspace style menu has no heading. Decorations follow the
current theme and stay static, with no background animation.

SUPER+I toggles the native control center. Its icon rail selects General,
Plugins and Tools; sections fold from their titles (remembered for the
session). The gear button below them, All settings, closes the Control Center and
calls `host.showSettings("")` directly, without starting a process; appearance,
bar, device, keyboard, display and system choices live in the Settings window.
`controlCenter show style` opens Settings at Appearance, and `controlCenter show
settings` (or `system`) at its System overview. Buttons that match a Walker menu row run that row's own command through
`scripts/menu-action.py`, so the two never drift apart. Closing resets it to General. It uses the same DockPanel,
PanelSurface, 320 ms unfolding/folding, padding, and live Blur/Theme Color as the
bar panels. It attaches to the current bar edge (top, bottom, left, or right),
with scrolling when content exceeds the screen. Escape and outside clicks close
it; switching to an existing detail panel closes it before opening that panel.
In full-bar mode it leaves Hyprland's live outer window gap at the opposite
screen edge. On vertical bars it starts flush at the top and uses the screen
height, with the shared surface padding keeping content inset on every side.

General includes WiFi/Bluetooth power toggles using the bar's WiFi indicator,
Airplane mode, Idle Lock, Do Not Disturb and Game Mode.
Controls are grouped into Connectivity, Focus & Privacy, Sound, Display, Media,
and Power. Idle Lock, Do Not Disturb and Game Mode share Focus & Privacy. Night Light controls
remain under Settings > Display & Night Light. Media is hidden without a player.
Audio controls share the current PipeWire devices; brightness and power profiles reuse Display's
backend. Airplane mode blocks WiFi/Bluetooth through rfkill and remembers which
radios were originally enabled in a private runtime file. Turning it off restores
only those radios, not Bluetooth that was already disabled. Hardware blocks and
external blocks are never silently overridden. Opening the panel never changes
radio state or starts scanning/audio capture.

Notifications remain exclusively in the dedicated notification panel.
Style groups its settings into Theme & Wallpaper, Corners, Bar,
Workspaces, Lockscreen, Cursor and Terminal folds. Each open fold encloses its
header and padded options in one subtle surface. Bar groups Layout, Position,
Appearance, Show on, Clock, Media style, Media width and Behavior; Behavior holds Auto-hide,
Dock and Reduce motion. Theme & Wallpaper opens the carousels, font picker and the
Eitr Store catalog;
Workspaces includes marker previews. Settings contains
inline keyboard and display/night-light configuration. Keyboard rows include
removal controls, disabled when only one layout remains. General ends
with icon-only Lock, Logout, Suspend, Reboot, and Shutdown actions with tooltips.
Capture launches the existing screenshot, OCR, QR, color-picker, and OBS tools;
selection/capture commands wait for the panel to finish closing first.
Control Center > Tools keeps a compact Timer & Focus summary that starts a 5-minute countdown or focus session and opens the Clock window (`clock/ClockWindow.qml`: Timers, Stopwatch and Focus use the chronograph dial in `clock/ChronoDial.qml`). Alarms uses the reminder store and user timers for one-time and weekly alarms, snooze and expiry. The shared `ClockAlarms` service watches that state and loops the selected event sound during ringing. `AlarmOverlay` shows one surface per unlocked display, using `AlarmEffect` for the pulse.

DesktopFonts reads the machine-local `~/.config/eitr/font.json` and updates bar
and panel text when it changes. Nerd Font icons retain their dedicated fallback.

Clicking the bar's animated indicator (or Media icon on vertical bars) opens the Media
panel (`media/MediaMenu.qml`, sharing `media/MediaPage.qml` with Drop's Media page): the
circular cover ringed by bars that follow the music with a blurred glow behind them,
the song and its synced or plain lyrics beside it, and playback controls with a
held-note progress bar along the bottom (plain when paused, live or with Reduce motion;
seeking is enabled only when the player supports it). `media/MediaCard.qml` is the
Control Center's compact card, showing the player's name, title • artist (scrolling when
too long), a spectrum-hill seek bar, elapsed/total time and previous/play/next over the
darkened cover (reading the shared analyzer with no more bands than the bar's indicator,
so opening the card never restarts it; buttons press in with a spreading light and
play/pause morphs its icon, instant with Reduce motion). Between songs a player may
vanish briefly (Chromium re-registers it), so the strip and panel keep the last song for
3 s. Player selection retains the bar's existing meeting exclusions and playing-player
preference. Right-click the equalizer or Drop’s note to preview styles, choose a width
or open Music Visualizer. Settings > Desktop Bar > Look shares the same choices
(**Media style** and **Media width**). In `bar-settings.json`, `mediaStyle` selects ten
bars (`bars`, default), a smooth wave (`line`), symmetrical pairs separated by a centre
gap (`mirror`) or seven dots that move vertically (`dots`). `mediaSize` sets the width
and the number of bars at a fixed 14 px drawing height: `small` (Narrow) is 18 px with
6 bars, 4 dots or a 10-point wave, `medium` (default) 30 px with 10 bars, 7 dots or 16
points, and `large` (Wide) 48 px with 16 bars, 11 dots or 26 points, all in a 24 px
slot. Side bars reserve the rotated slot. Drop keeps its note. The indicator reads the
shared spectrum at 30 fps and rests when frames stop. Previews animate sample levels
without opening audio, and freeze with Reduce motion.

The battery icon and Power section appear only with a present system battery,
never for wireless mice/headsets. Battery displays charge/state, an estimated
remaining/charging time when telemetry is available, and health in its popup.
Saver/Balanced/Performance use the existing laptop-only power-profiles-daemon;
unsupported profiles are disabled. The distro already installs/enables that
daemon on laptops; no desktop power service is added.

OBS controls share compact icon backgrounds and show loading until actions and
the resulting status refresh finish. Starting capture first prepares OBS in
the background, then closes the panel before recording or streaming starts.
The recording dot (just left of the clock while OBS records or streams, where dictation
also shows its level bars) opens RecordingMenu: elapsed
time and size from the shared broker capture details, Pause/Resume, Chapter and Stop, a LIVE
row with Stop for streams, OBS microphone and camera toggles and the scene list.
Stopping a recording sends an Open folder / Copy path notification. During
SUPER+D dictation the dot becomes a red waveform fed by the default microphone's
PipeWire peak (metered only while listening), then pulses while Whisper transcribes.
OBS ships its WebSocket off; the first control turns it on while OBS is closed
(authentication stays required, and a password is generated if OBS has none),
or asks to close OBS once when it is open, since OBS rewrites that file on exit.
The OBS WebSocket password is handed to `obs-cmd` through its
`OBS_WEBSOCKET_URL` environment variable, never on the command line.
Recording options persist in `obs-recording.json`; audio and microphone
switches affect OBS inputs, not system volume. Webcam requires a configured
OBS camera source. The active scene must include visible full-screen monitor
capture. When Eitr starts OBS for a recording or stream, `scripts/obs_screen.py` makes
it capture the focused display (Eitr's share picker answers OBS's screen request, see
`distro/CONFIG-LAYOUT.md`) and sizes the canvas to it; an OBS already open keeps its capture.

Double-left-click empty bar space to cycle the opaque theme color, the transparent
background with blur, and Website: the Eitr website's palette (`SiteStyle`, light or
dark by the theme) for the bar, panels and popups, with the site's gold on heading
runes and Control Center labels. Double-right-click empty space to switch
through Full, Centered, Tabs, Islands, Dynamic and Drop layouts. Both cycles, the Control Center buttons and
Walker's menus read the layout and appearance lists from `tools/choice-lists.json`,
through the generated `ChoiceLists.js` (and its Python and Lua twins). Centered mode shows only the clock
until hovered, then unfolds both icon groups in their existing order. Centered meets the screen edge with square edge ends and the same softly rounded 45° slopes as Tabs on both sides. These slopes rotate with the bar on all four edges and ignore the corner preference; its detached panels still follow that preference. Each side
packs toward the clock with the same 4 px gap between every item and group.
The surface has equal end padding (12 px horizontally, 8 px vertically), so it can be
asymmetric. The clock
stays screen-centered on all four edges; vertical bars unfold up/down. Leaving
starts a 350 ms collapse delay. A pin between media and the clock keeps it open;
pinning persists across reloads/logins. Open panels and drags also keep it expanded.
Panels in this mode use separate rounded surfaces next to the bar, centered along
its axis, with the same 320 ms opening/closing effect. The gap follows Hyprland's
live inner window spacing (opposing insets added together). Gaps outside the
centered strip pass clicks through. Old split preferences migrate to centered.

Islands gives the logo, Overview/workspaces, AI Usage/Hardware/Idle Lock, clock, weather and status controls separate content-sized pills, preserving their order and Full’s icon spacing. Media and capture indicators get pills only while active. The clock stays exactly screen-centred; weather has its own pill beside it. Pills are always fully rounded, whatever the corner preference, and follow the bar colour/transparency and blur. Pills sit half of Hyprland’s live outer gap from the screen edge, with the full gap between neighbouring pills, on all four edges. The reserved window space includes the pill depth and that half gap; auto-hide reserves none. Gaps and rounded corners pass clicks through. Empty space on each pill supports the usual double-click and drag gestures. Opening a panel grows a card out of its pill (from the pill's free side: weather to the right, media and capture to the left, status toward the centre, the clock both ways), pushing the neighbouring pills aside; the pill hides under the card until it has shrunk back. The status pill includes the chevron when Collapse icons is on.

Island style (`islandStyle` in `bar-settings.json`, Settings > Desktop Bar > Layout and Walker's Desktop Bar > Island style) applies to Islands, Dynamic and Drop. Floating is the default described here. Attached removes the gap before the pills and reserves only their depth: each pill, island and the card a panel grows into is square against the screen edge with straight sides and rounded free corners, drawn with `EdgeSlopes.attached()`. Side style (`sideStyle`) gives Tabs and Centered a similar choice: 45° slopes, or straight sides (`EdgeSlopes.outline(..., straight)`); straight Tabs also drop the strip between the tabs, and Centered's input mask follows the straight body.

Tabs uses a continuous 7 px strip and three content-sized tabs for the left, centre and right groups. Each inner tab end starts right at its outermost item, including when media is hidden; the centre tab is symmetric around the clock when media and weather are hidden. The weather always follows the fixed clock inside the centre tab, along the bar axis on every edge, ending right at the last visible item. Tabs retain the full bar depth (30 px horizontally), fixed trapezoid joins with straight 45° slopes outside the tab padding. The clock stays exactly screen-centred, including with media visible. Panels float beside the bar on detached rounded surfaces, aligned left, centre or right like Full and inset from screen edges by the outer gap, with the live Hyprland inter-window gap and the same 320 ms reveal as Centered. Gaps pass clicks through; the full tab depth is reserved for windows. Double-right-click cycles Full → Centered → Tabs → Islands → Dynamic → Drop → Full. The slopes have subtly softened bends and do not follow the corner preference; screen-edge ends stay square and filled. Tabs always shows all right-side controls without a show/hide arrow.

**Bar moments** (`moments`, a boolean defaulting to true; Settings > Desktop Bar > Behaviour and Walker > Settings > Desktop > Desktop Bar) shares one `bar/BarMoments.qml` queue per bar for notification, volume/microphone/brightness, song, Bluetooth and keyboard moments. Priorities, hover holding, panel deferral and a six-second queue limit apply to every layout; a level outranks a critical notification, which waits without the limit, and levels skip panel deferral outside Drop; Focus suppresses all moments. `BarMomentPlacement` replaces clock content without moving Full/Tabs neighbours, elides to the existing slot, and grows collapsed Centered, Islands and Drop around the fixed screen centre. Song previews replace a visible media strip, falling back to the clock when hidden. Dynamic keeps its media island, hover and clock shift. Vertical bars show icons and levels. Level keys use swayosd only when moments are off or Focus is on; the shell helper publishes level events without Python. Panel sliders (`AudioLevelControl`, `BrightnessMenu`) report through the `LevelMoments` singleton, where each bar's queue registers, and fall back to swayosd when no bar accepts moments.

Dynamic gathers the bar into three islands side by side at the screen centre, always fully rounded whatever the corner preference. At rest they show the Eitr logo, the time (hours and minutes only) exactly screen-centred, and network/battery status; while a player is present, a fourth island with the media controls and equalizer sits between the logo and the clock, and the Media panel grows from it. Hover expands only that island: the left reveals Overview, workspaces, AI Usage, Hardware and Idle Lock; the middle shows the full date, AM/PM when the 12-hour clock is used, and the weather, with the time still screen-centred and the island growing only on the side that gains content; the right reveals capture and every status control without a manual toggle. Opening a panel from an island grows that island into the panel itself, and the other islands slide aside; closing shrinks it back into its pill. Islands grow in 320 ms, instantly with Reduce motion, and collapse 350 ms after the pointer leaves; an open panel or dragging keeps them expanded. All four edges and appearances are supported. Islands float half the live outer gap off the edge and reserve their resting depth plus that gap; empty space passes clicks through. On short edges, scroll inside an expanded island to reach controls that do not fit. ‹ and › on the card step through that island's panels.

Drop (`bar/BarDrop.qml`) shows one full pill with only the time, exactly centred on the bar's edge on all four edges, in the bar colour/transparency and blur; it reuses Dynamic's island and ignores the corner preference. Hover grows the visible pill inward into a centred card with the time, full date, local week with plan dots and available weather. It grows in 320 ms, instantly with Reduce motion, and collapses 350 ms after the pointer leaves. Moments, alerts and activity gestures take precedence, and the open clock card keeps auto-hide revealed. Clicking the time or card grows the island into Drop's dashboard (`panels/DropDashboard.qml`, pages in `drop/`): DynamicIsland morphs into the card, the dashboard draws no surface of its own, and its content fades in place as the card grows and shrinks; right-click opens it on Quick controls, and clicking the weather opens the in-place forecast. On top and bottom Drop bars, the theme and wallpaper carousels grow from the pill into a strip up to 640 × 260 px, with filters and search in the header, one preview row and the selected name beneath it. Auto-hide reveals the pill before opening the strip and retracts it on close. Other layouts and side bars use the desktop overlay. Pages swipe sideways and read their data only once the card has finished growing; Quick controls, Display, Streaming, Hardware, AI Usage and Assistant are the Control Center and the bar's own panels, embedded; `drop/DropRails.qml` adds page shortcuts followed by placed plugin items (Weather aside) on one rail inside the card on its leading side (top on side edges), scrolling when longer than the card, with staggered fully rounded pills, per-pill input regions, and plugin panels opening in place with Back. `bar/DropPillActivity.qml` shows activity around the time (from the bar's `bar/ClockActivityState.qml`, which every layout shares) and the lyric line (`media/LyricLine.qml`, also on the media equalizer); online lyrics come from the bar data service's `lyrics` query (`scripts/lyrics-domain.py`, LRCLIB) only while the `lyrics` bar setting is on. The pill floats half the live outer gap off the edge and reserves its depth plus that gap; only the pill takes clicks. With auto-hide, the rest of the bar does not slide: the pill follows the auto-hide progress instead, a drop in the bar's colour falling out of the edge and swelling into the pill (320 ms, instant with Reduce motion); closing the dashboard retracts the card and the bar together, and a new notification holds the bar out until its popup closes. A small target at the edge centre stays in the input region, so reaching it reveals the bar like the edge sensor.

Drag empty bar space toward top, bottom, left, or right to change its edge; a
preview highlights the destination. The choices persist in `bar-settings.json`.
Walker exposes the same settings under Settings > Desktop > Desktop Bar > Appearance,
Displays, Layout, and Position. Appearance offers Blur, Clear, Theme Color and Website; Blur and Clear choose the bar's text from the wallpaper behind it (`bar/BarInk.qml`, `scripts/wallpaper-domain.py`). Displays
shows the bar on the main display only (default) or on every display; then the
focused display's bar answers IPC and shortcuts, each bar highlights its own
display's workspace. Notification popups show on every display, also those without a
bar, unless Settings > Notifications > Popups on Every Display is off; then only the main
display shows them (`popupDisplays` in `notification-settings.json`).
Learn > Mouse Gestures also lists these gestures and
the desktop wallpaper/theme double clicks. Left/right bars keep the 30 px depth of
top/bottom bars with upright compact controls: the centered clock stacks the hour
over the minutes (with AM/PM for 12-hour time) above a calendar glyph (the date is
in its tooltip), the weather
shows only its icon (the temperature is in its tooltip), and popups open inward.
The `clock` setting in `bar-settings.json` (`12h`, the default, or `24h`), under
Settings > Desktop > Desktop Bar > Clock and the Settings window's Desktop Bar page, picks the time format
for every edge.
The bundled AI Usage and Hardware plugins and Idle Lock sit together after the workspaces by default.
**Collapse icons** under Settings > Desktop Bar > Behaviour and Walker’s Desktop Bar menu
defaults to `"yes"` in `bar-settings.json`. The chevron in Full, Tabs, expanded Centered
and Islands reveals or hides the right-side group. It starts collapsed, with notifications
and battery visible when available. Set `collapseIcons` to `"no"` to show all available
status icons and hide the chevron. Dynamic reveals its status controls on hover. Drop
shows placed plugin items in the dashboard’s plugin rail.
Settings > Desktop Bar > Icons (`BarIconOrder.qml`, persisted as `iconOrder` in `bar-settings.json`, or Reset to default) organizes built-in and active plugin icons across the left, clock-start, clock-end and right zones across every layout and screen edge, with panels opening from the moved icon’s zone. Both side groups share 24 px icon slots
and 4 px spacing, with centered alignment on every bar edge. Active workspace
glyphs use the accent color without a filled background in every style; the
style menus show the same markers.
Horizontal bars inset the left icon group by 12 px and the right group by
13 px; the clock remains exactly screen-centered.
The Idle Lock icon follows AI Usage and Hardware and is a plain switch: a click turns
automatic idle locking on or off, with no panel; its tooltip shows the state.
When on, `hypridle` locks after 15 minutes, turns screens off after 30 and
suspends after 60. Locking now stays in the Control Center, Main > Power and
SUPER+M. Walker's Quick Actions > Idle Lock and the Control Center tile are the same toggle.

The Eitr logo comes first and toggles Control Center beside the bar, using the
same left-side panel placement as Hardware. Centered bars keep panels centered
beside the bar. The Overview icon follows the logo and precedes the workspace
markers on every bar edge. It opens a screen-centered overview of occupied
workspaces only, across monitors, labelled with their visible workspace numbers. Window captures stay in memory and refresh once per second while open;
they are never saved to disk. The workspace layout updates without switching
through desktops. Unsupported captures fall back to application labels. Click
a tile or press 1–9/0 to switch; arrows select a tile and Enter switches to it.
Tiles preserve the workspace monitor's aspect ratio and show its number in the
top-left corner. The current workspace has an accent border around its number;
keyboard selection uses a neutral foreground outline, independent of that marker.
There are no window-count headings. Escape or clicking outside the
tiles dismisses it. Walker's global search for Workspace Overview opens the same view.
SUPER+Tab toggles Overview and is listed in Learn > Shortcuts. The overlay has
no navigation-tip footer; the shortcuts remain available in Learn and this guide.
The overlay always uses the theme-tinted Blur background, even with a Theme
Color bar. Workspace previews enter in order with a 55 ms stagger and a 260 ms
fade/scale/slide; even ten previews finish in about 755 ms. The blurred background
appears before previews. All dismissal paths instantly remove the entire overlay:
workspace selection, Escape, and outside click.
Capture uses Quickshell's
[ScreencopyView](https://quickshell.org/docs/v0.3.0/types/Quickshell.Wayland/ScreencopyView/)
and the compositor's window-export protocol, without additional screenshot tools.

Settings > Windows > Workspaces (also Walker > Settings > Desktop > Windows > Workspaces) selects **Monitors**, **Number of workspaces** (5–10, default 10) and **Always show** (2 up to the count, default 5). **Shared numbers**, the default, gives every monitor its own 1…N: SUPER+k switches all monitors together, and SUPER+Shift+k moves the window on its current monitor. **Split across monitors** divides N evenly, with the main display first and the remainder assigned there first; other displays follow left to right, then by name. SUPER+k focuses the owning display. Keys above N do nothing. The marker floor is relative to each monitor’s range; higher markers appear through the current or highest occupied workspace, then disappear when no longer needed. Connecting or removing displays and changing Main display recomputes assignments without losing windows; windows move to the nearest valid number on their current display. One monitor keeps the same behavior in both modes.

With the default settings, visiting 7 shows markers 1–7 on that monitor.
Leaving an empty higher workspace removes its extra markers. Named/special
workspaces remain separate from the numbered overview.

Right-click a workspace to choose Dots, Glyph, Numbers or Runes (the default), or use Walker's
Settings > Desktop > Windows > Workspaces menu. Both selectors share the same saved preference.
The menu includes examples; the checkmark identifies the current selection.
The choice is saved in `workspace-style.json`. Selected workspace colors follow
the current theme's accent.

Calendar, Weather, and AI Usage use native Quickshell popups and dismiss on an
outside click or Escape, not pointer movement or focus loss. Calendar and Weather
stay centered on horizontal bars; AI Usage opens beside its left-hand icon.
Panels open above bottom bars and inward from vertical bars. All panels
temporarily use the foreground Overlay layer while visible, including during
closing, so application popups cannot cover their surfaces or steal clicks.
While a notification popup is visible, panels use Top instead: notification
popups stay on Overlay, above panels, so their close buttons receive clicks.
Panel focus grabs allow both the bar and visible notification window; they must
not redirect notification clicks to controls underneath. Grabs require a visible,
opened panel with a live anchor. Losing a plugin anchor during registry reload
closes its panel; reviewed plugin terminals release panel/menu grabs and widget
editing before launch. Approval changes also end widget editing for Walker flows.
The bar returns to its normal Top layer once all panels are closed. Start-group panels
sit flush against the left screen edge (top for vertical bars); end-group panels
sit flush against the right edge (bottom for vertical bars), without a curved
gap at the screen boundary. Calendar and Weather remain screen-centered along
the bar's axis in all four positions.
Panels render inside the bar's Wayland surface, joining it with inward-curved
corners and continuous blur. They unfold over 320 ms from the selected edge
and fold back on outside click, Escape, or icon toggle. Content-sized popups
reserve room for vertical joins as well as content padding, so small menus
show every row on side bars without scrolling.
Switching controls finishes the current panel's closing animation before opening
the next panel; rapid clicks select the latest requested panel without overlap.
Content-driven width and height changes use the same 320 ms cubic animation:
AI provider changes, OBS editing, keyboard additions, schedule editing, and
other dynamic panels grow or shrink while staying attached to the bar. Hidden
panels update immediately so resizing does not compete with opening/closing.
Their surface follows the bar's current appearance, including live changes
between the solid theme color, transparency with blur and the website palette.
Calendar retains its fixed six-row
grid, bottom navigation, year progress, and Left/Right/Up/Down/bracket/T keys.
AI Usage is a built-in plugin. Removing or disabling it hides its bar icon, Drop page
and Usage tab in Settings > AI Assistant, releasing their broker observations. Reinstall
it offline from the Store. The other AI Assistant settings are independent. AI Usage
shows pace arrows for active windows with a known duration after the first 5% has elapsed.
When usage is ahead by more than five percentage points, it estimates when the limit
would fill. The plugin uses the shared backend/cache, refresh-on-open and five-minute
updates while open. Accounts with readable usage appear grouped by assistant;
accounts with errors or no usage windows and assistants without readable accounts
are hidden. Claude Code, Codex and Grok readers use each account’s own configuration.
The provider button includes a shared plan when available. Multiple accounts show
labels above their bars, including individual plans when those differ.
Click a section heading to fold or unfold it; all sections start closed at login.
Long lists scroll within the screen. No readable providers shows an empty message.
Opened sections are saved atomically for the session in
`$XDG_RUNTIME_DIR/eitr-ai-usage-open.json` (version 1, `openedProviders`), surviving
bar reloads but cleared at logout or reboot. The old config preference is ignored
and left untouched. Temporary outages do not discard opened-section choices.
Cached usage appears independently of background requests, so opening never waits
for network access. Unreadable cached accounts are hidden too.
The derived cache is private (0600) and reconciles added/deleted account IDs
before displaying cached results.
Grok is not installed by this feature or added to distro defaults. Its optional
reader follows the official Grok Build auth/billing schema for one personal
first-party OAuth login; API-key/enterprise quotas are not supported. The Grok reader is mock-tested, not verified against a live
Grok account. Provider detection never launches sign-in flows or conversations.
The panel shows only the account limits; limit percentages show usage consumed.
Claude's scoped weekly limits, including Fable when returned by the account,
appear alongside Session and Weekly limits.
The popup grows to fit its content up to the available screen height.
Weather retains the 15-minute refresh,
debounced city search, country-based units, and smaller alternate temperature.
City overrides last only until the popup closes; the bar's default is unchanged.
Escape cancels city search first, then closes Weather. Buttons support Tab/Enter.

The first-login welcome is the Handbook's Getting Started chapter, drawn by
`welcome/WelcomePage.qml`: a hero over the current wallpaper (`artSource`, read
from `eitr/appearance.json`), a five-step tour with live drawings in the theme's
colours (auto-advancing every six seconds, paused on hover, Left/Right keys,
instant with Reduce motion), large setup cards, the welcome's switches, and the
rest of the chapter behind "More to read". Its words come from the chapter's
`<!-- eitr-welcome:tour -->` and `<!-- eitr-welcome:setup -->` sections, so the
translated chapters translate it; `chapters.json` names each step and card with
its Settings route and icon, and `tools/handbook-build.py` validates both into
the catalog's `welcome` object. The website shows those sections as plain lists.
A setup card asks `WelcomeSession.qml` to open its Settings page
(`shell.showSettings`), with the welcome still open behind it. The reader itself
runs nothing; the session also saves the welcome state. Walker > Learn > EITR Handbook reopens it.
The Handbook closes only from its close button, Escape or SUPER + F1; a click
beside it does nothing.
It opens automatically about two seconds after the bar starts, at most once per
Quickshell session, when `scripts/welcome-state.py status` reports it pending.
State lives in `${XDG_STATE_HOME:-~/.local/state}/eitr/`, never in this repository.
A user is eligible only when the Eitr installer's `installed-paths` record exists
there, so existing desktops restored from this backup are not interrupted.
Closing the automatic welcome writes `welcome-dismissed`; the chapter's "Show this
welcome at the next login" switch writes `welcome-pending` (or, turned off,
`welcome-dismissed`) right away. No daemon or service is involved.

The same chapter holds "Offer to report problems when something breaks". It
shares the default-on crash-notification preference with Control Center and
Main > Toggle (`~/.config/eitr/crash-help.json`). The user service
`eitr-crash-help.service` watches new coredump journal records for this UID,
rate-limits each program, and offers AI help, report preparation, ignore and mute.
The bar does not run a second crash watcher. Only an explicit action opens an
assistant or the report workflow; nothing is sent automatically.

The theme carousel supports instant type-to-search within the chosen Dark/Light
category. Search text appears above the previews only while nonempty. Arrows and
Tab navigate matches; Enter applies. Backspace edits the search before returning
to categories, and Escape clears a search before closing. Wallpaper browsing is
unchanged.

Bar tooltips follow the current theme's background and foreground colors.

A compact media strip sits left of the clock without moving the clock's center.
It uses native MPRIS players (excluding the duplicate playerctld proxy), prefers
a playing player, and retains a paused player's title.
Meeting apps and recognized meeting-page URLs/titles are excluded, including
Google Meet, Zoom, Teams, and Webex. Previous, play/pause, and
next controls respect the player's capabilities. The animated indicator shows
the song title on hover and opens the Media panel (`media/MediaPage.qml`, also Drop's Media page) when clicked; dragging it left swaps it for one lyric line (`media/LyricLine.qml`) until it is dragged again.
The indicator follows live system audio through the shared spectrum provider
only while visible and playing. The strip hides without an eligible
player or when there is insufficient space beside the hardware indicators.

WiFi and Bluetooth open themed native popups on the right. Outside clicks,
Escape, or hiding the status icons dismiss them; pointer movement does not.
Inactive workspace tooltips list their open applications by display name, with
duplicates omitted. Current and empty workspaces show no tooltip.
Walker System entries use show-panel.sh to open these same bar popups, including
audio, microphone, keyboard, display, calendar, weather, hardware, and AI usage.
Its allowlist accepts exactly the `panels show` kinds; a test keeps them in sync. Hidden
status icons remain hidden; their popups anchor beside the notification icon.
Walker's Settings > Devices > Input > Keyboard menu is the only place to add or
remove layouts: Add Layout lists the installed XKB languages and variants, and
Delete removes the selected layout. Added layouts persist in
hypr/keyboard-layouts.lua and retain Alt+Shift switching.
Up to four layouts can be configured; duplicate and unknown layouts are rejected.
WiFi defaults to iwd and supports NetworkManager through Settings > Devices > Connections > Network Backend.
Selection applies after reboot; the panel uses the running backend's D-Bus API for adapter power,
scanning, connection, and disconnection. The compact panel separates remembered
networks from other networks and shows ping, the current WiFi band, IP address
and gateway. Ping probes use two packets to 1.1.1.1 on opening and every 15
seconds while visible.
Band selection remains managed by iwd; no unsupported band controls are shown.
Passwords are passed through stdin,
not command-line arguments. Enterprise PEAP/MSCHAPv2 and TTLS/PAP credentials,
CA certificate and server-domain validation are configured in the panel;
other methods still need advanced provisioning. See `distro/NETWORKING.md`.
Bluetooth uses Quickshell's BlueZ service
for power, discovery, pairing, connecting, and forgetting devices (with confirmation).
Bluetooth groups connected, known, and scanned devices separately; row actions
stay beside the device, with power and Scan in the panel header. The adapter's
machine name is not displayed. The existing Blueman agent handles any pairing-code confirmation dialogs.
Discovery started by the popup stops after 20 seconds or when it closes.
These popups do not change network services or require new packages.

Quickshell owns the desktop notification server. The bell and SUPER+N open its
grouped notification center using the same DockPanel and PanelSurface as the
other controls. Cards use the notification image as their 28 px header icon,
falling back to the app icon (then a bell) if it is absent or cannot load.
Screenshot tools (including Satty) show a body preview instead, keeping the app
icon in the header. Other non-chat apps use body previews for non-square images;
chat/browser images remain header avatars. Previews preserve native size up to
160×120 px in the center or 128×96 px in popups. Image roles are inferred because
apps do not consistently label avatars versus attachments.
Local notification images are decoded immediately and held in memory for the
notification's lifetime, including during DND, so sender cleanup cannot break
later previews. This does not save clipboard-only screenshots to disk.
Images are never duplicated, and the app name is not repeated. Each
app group shows its count and starts with its newest notification over a visual
stack of up to three cards (one front card and two backing layers). The arrow
or clicking the collapsed front card expands the stack without opening the app.
Once expanded, clicking a card invokes its default action normally. The arrow
reveals the full group and collapses it back to the stack; the three-card limit
does not change card styling: expanded cards share the translucent foreground
fill, while the collapsed front masks the overlapping layers behind it. This
background-only transition keeps text and controls readable in blur mode and
does not discard notification history. Single
notifications remain fully readable. Expansion choices persist while the shell
is running, including when new notifications arrive.
Right-clicking the bell toggles Do Not Disturb; the center also
offers Do Not Disturb and Clear All buttons. Popups and the center follow the
bar's live theme-color or transparent/blur appearance. Notifications include
the local arrival date and time beneath their title, in both popups and history;
timestamps stay in memory and are hidden when unavailable. They also include
image/app icons, action buttons, and inline replies when supplied by
the application. Clicking anywhere on a card invokes the application's default
action, such as opening the corresponding chat message, and closes the center
or hides the popup. Apps without a default action still expose any supplied
action buttons; the shell does not guess an action. Dismiss and reply controls
remain independent. Terminal notifications remain filtered out.
Hiding the desktop bar leaves the notification service and popups running;
opening the center while the bar is hidden shows its attached surface temporarily.

Popups group by application, showing only the newest card over up to two backing
layers. New messages update that front card without replaying an entrance fade.
At most four applications appear at once. Hover pauses expiry for the stack;
dismissing or activating the front card hides its whole popup stack, while older
messages remain in notification history. Transient messages can join popup
stacks but remain excluded from history.

Popup timeout hides ordinary notifications while retaining them in history;
transient notifications expire without entering history. Critical notifications
and explicit no-timeout notifications remain until dismissed. Hovering pauses
popup expiry. Do Not Disturb suppresses popups while retaining history.
History stays in memory and survives Quickshell configuration reloads, but not
process restarts; notification contents are never written to a log. Only Do Not
Disturb is persisted in machine-local `notification-settings.json`. The center
retains up to 100 notifications, pruning bursts immediately once cards are hidden.
Thumbnail decodes are bounded to 160×120 and retained under a 32 MiB RGBA
budget, evicting the oldest hidden images first without removing text. Popup
images and images in the open center are pinned; visible images may exceed
the budget until hidden. Image retention ends at bar reload as before. `notifications` IPC
provides `toggle`, `dnd`, `clear`, `clearApp`, and `status`.

Click the Hardware icon to open the shared CPU/GPU/RAM/Storage/Network popup. It refreshes every
two seconds while any hardware panel is visible and closes on an outside click or Escape. CPU load,
cores, frequency and temperature, GPU usage, VRAM and power, and RAM/swap totals
are read locally. Storage identifies only the drive backing `/`, including
encrypted device stacks, and shows installation used/free space. Other drives
are omitted, and Btrfs subvolume mounts are not counted repeatedly.
GPU telemetry uses `nvidia-smi`; temperatures use `sensors`.
Missing optional telemetry is shown as unavailable. No terminal is launched.

Display opens a themed native panel with brightness, Night Light, and active
monitor names, resolutions, and refresh rates. Clicking a display opens its
settings inside its card; their Main display switch makes it the bar's primary
screen (the choice persists in `~/.config/hypr/primary-display`), and the main
display is the fixed reference the others are arranged around.
If that display is unplugged, the bar uses an available screen until it returns.
Until a choice is saved, the bar uses the first connected output listed in the
machine-local `~/.config/hypr/preferred-outputs`, else the largest active
screen. A monitor's settings edit its mode, scale, position (beside another
monitor, aligned start/center/end; remembered so it follows that monitor; the
main display has none) and mirroring, each a collapsed row that opens its
choices. Changes apply and save at once, except a new resolution, refresh rate or HDR toggle,
which reverts after 15 s unless kept (the Keep bar is pinned below the scrolling
panel). Every monitor is pinned to an explicit position, monitors that move
together are parked aside first so no step overlaps, overlapping layouts are
refused, and settings are saved to
`~/.config/hypr/displays.json`. DDC brightness is read after the panel unfolds
and not polled, because each read takes about half a second. **Edit
layout by hand** opens `~/.config/hypr/local.lua`, seeded from
`hypr/local.lua.template` when missing.
HDR-capable monitors expose an HDR switch and a 1.0–2.0× SDR content brightness slider.
Capability comes from CTA EDID PQ/HLG metadata. Generated `displays.lua` enables
Proton Wayland/HDR and DXVK HDR only with connected HDR hardware; the local loader
refreshes it before loading. New sessions and a restarted Steam inherit these defaults.
`cm_auto_hdr = 2` switches fullscreen HDR games to `hdredid` with desktop HDR off;
browsers use HDR only when desktop HDR is on for their monitor. The browser
`no_auto_hdr` window rule preserves colour management while preventing fullscreen
browser surfaces from switching an SDR desktop into HDR. The desktop switch also uses `hdredid`, so Hyprland applies the EDID's peak and black
levels. Turning HDR off writes `cm = "srgb"` and 8-bit explicitly, because
Hyprland keeps the previous preset when the fields are missing.
The Night Light editor saves valid time changes automatically; its Auto switch
enables or disables the schedule, while the main switch remains a manual override.
Brightness uses the laptop backlight when present and the first DDC monitor
otherwise. The SwayOSD overlay, used for volume and brightness while bar moments are off or Focus is on, is generated from the current theme when styles change.
For an Arch installation image, include `brightnessctl` for direct laptop
backlight control and `ddcutil` for external monitors. The control chooses a
usable native backlight before DDC; chassis type is not used to select it.
On laptops, a Power Profile row below brightness switches power-profiles-daemon
between Power Saver, Balanced, and Performance through `scripts/power-profile.py`
(`powerprofilesctl` in argv form). Profiles the hardware lacks are disabled. The
row is hidden without a system battery (`/sys/class/power_supply/BAT*`) or the
daemon, so desktops never see it; no extra bar icon is added.

Volume and Mic open themed native PipeWire popups with live volume/gain sliders,
mute controls, and default output/input device selection. Volume also lists
playback applications with individual sliders and mute controls. Sliders adjust
up to 100% without changing existing higher values until moved. Moving the mouse
away does not dismiss either popup; outside clicks, Escape, or hiding the status
icons do. Long lists scroll within the available screen height. No settings
application is launched, and opening Mic does not start audio capture.

The keyboard icon sits between OBS and Updates. It appears only with two or more layouts
and shows the active one's short code ("US", "BR"; the variant, such as "INT", when two
share a base), with "Keyboard · <layout name>" on hover. Its panel and
the Control Center switch layouts and link to Walker to add or remove them. They follow
Alt+Shift through Hyprland's activelayout event and reload after config reloads. Weather keeps the city's local temperature unit
as the main reading, with a smaller equivalent in the other unit alongside it.

Install Quickshell:

```sh
sudo pacman -S quickshell
```

Run the preview:

```sh
eitr-shell desktop-bar --daemonize
```

Show or hide the bar, or (with `autohide`, as SUPER + Shift + Space does) switch
auto-hide, bringing a hidden bar back first:

```sh
eitr-run walker/scripts/actions/toggle/desktop-bar.sh [autohide]
```

Stop the bar:

```sh
eitr-shell desktop-bar kill
```

## Panel Style

The Settings window's Appearance page and Walker > Settings > Desktop > Appearance > Corners select Square,
Rounded (1.5× the base radii, halfway to Extra Rounded) or Extra Rounded. The machine-local preference is
`~/.config/eitr/style.json`. The styles, their radius scale and Hyprland window
rounding are defined once in `corner-styles.json`, which `desktop-style.py`,
DesktopStyle, the Walker style generator and `hyprland.lua` read; add or tune a
style there, with its one-line description in `elephant/menus/corners.lua`.
Choosing a style from Walker calls `quickshell ipc … style reload`, so
DesktopStyle updates Eitr bar/panel/card/control corners live without polling;
the bar's theme refresh supplies the critical-notification color. Third-party applications retain their own internal widget
styles; circular indicators and slider thumbs remain circular. Cards get a subtle
inward-fading glow without a hard outline or exterior shadow: the theme accent for
normal urgency, color1 for critical, and none for subdued low-priority cards, in
popups and history.

Attached panel backgrounds retain the fluid bar join. Their inner content uses
twice the live Hyprland outer gaps on all four sides; per-panel content containers do
not add a second outer margin. Bottom bars mirror the same content inset without
detaching the panel from the bar. `DockPanel` supplies screen-edge contact from
placement inputs rather than its resulting geometry. Content-sized panels whose
join insets affect implicit size supply `edgeContactWidth` or `edgeContactHeight`
without the trailing join inset, keeping the contact decision independent of it.
Other surface hosts retain geometric edge detection.

`PanelStyle.js` defines the shared font family, utility heading (16 px),
body/control text (13 px), secondary text and captions (12 px), padding, corner radii
(`controlRadius` for rows, inputs, and buttons), the divider alpha
(`dividerAlpha`), and `surfaceInset`: the 14 px geometry inset of the fluid
bar joins. Content padding follows the live outer gaps; content-sized panels
add `verticalContentInset` around their content instead of duplicate margins.
Bar glyphs and the appearance picker use the same font family.
Calendar dates, weather temperatures, and glyphs retain purpose-specific sizes.
Compact selectors retain their smaller padding; full panels use 18 px.
Notification CSS uses the same font family, with larger text for message content.

## Panel guideline

Every panel follows the same rules, so a new one feels like the others:

- **One number first.** A panel that reports values leads with the one that
  matters, as a large figure (`figureSize`); details unfold on click
  (Hardware shows each component's usage and opens its rows).
- **Readable names.** Show what people recognise, not driver strings, and let
  them rename what they own (audio devices).
- **State by colour.** An on/off tile fills with the theme accent when on
  (`ControlCenterTile` `toggle`); its ink is whichever of foreground or
  background reads better on the accent (`readableInk`). No "On"/"Off" subtitles.
  One-shot actions are compact buttons, not tiles.
- **One primary header control.** Rarer actions go in the `PanelMoreButton`
  "…" menu with their names; session-ending power actions sit behind one
  labelled Power button, with Lock kept one click away.
- **A footer to go further.** When a panel has a fuller place (Walker settings,
  a monitor app), it ends with a `PanelFooterLink` row such as "Network Settings…".
- **Three text sizes.** 16 px headings, 13 px body, 12 px secondary text and
  captions. Dimmed text uses `secondaryTextOpacity` (0.72), which stays above a
  4.5:1 contrast ratio on light themes too. Numbers that change in place use
  `tabularFigures`.
- **Comfortable targets.** Drawn controls may be compact, but every button
  takes clicks over at least `minimumHitTarget` (28 px), and keyboard focus
  shows the same fill as hover.
- **Refresh on open.** Panels load fresh data when they open and on their own
  timers; there are no refresh buttons. `PanelLoadingIndicator` spins in the
  header only while loading (or scanning) and disappears when done.
- **Nothing heavy during the unfold.** Starting helper processes blocks rendering
  for a moment, and rebuilding content re-lays out the panel, so either one during
  the 320 ms unfold makes it jump. Data passed to `updateContent`/`applySnapshot`
  while a panel unfolds waits until it has finished. Panels that start several
  helpers on opening (Control Center, Display) start them on `DockPanel.revealed`
  instead, and fetch once in the background after the bar starts so the first
  opening already has data.
- **Dividers between groups.** A subtle `PanelDivider` separates a panel's
  groups (devices, sections, options); Control Center sections carry a label.
- **Walker descriptions fit.** Row descriptions stay within 72 characters in
  every language; `walker/tests/test_menu_structure.py` enforces it.

## Visual plugins

Plugin bar placements use `start`, `clock`, `clockEnd` and `status`, with independent
limits of 4, 2, 2 and 8. Placement overrides take precedence over manifests. Weather
is a removable bundled plugin in `clockEnd`; its host capability reuses the existing
weather broker and native panel. Drop observes weather only while its home is visible
and the plugin is enabled. See `distro/PLUGINS.md` for layout visibility and migration.


Plugin runtime diagnostics appear in **Control Center > Plugins**: an error state, the first message and **View error details**, with one-click disabling retained. The session list is bounded and de-duplicated; file URLs identify plugin QML warnings and exceptions. Messages without plugin URLs cannot be attributed reliably. Plugins run inside the desktop with its permissions, without a sandbox; install only trusted plugins. The existing installation review shows the full-permissions warning, including for plugins outside the official collection. See `distro/PLUGINS.md` for diagnostic limits.

General ends with a labelled Plugins area for approved schema v2 tile components.
PluginArea queries approved placements; PluginComponent owns checked asynchronous
loading, the style/data API, shared tile rows and inline failure fallback.
Placements prefetch before opening and refresh on registry changes. Panel subviews
use an intrinsic height with scrolling above 360 px; Back and Escape return to tiles.
Three component failures disable a plugin's visual components persistently;
`eitr plugin enable-ui ID` and the Re-enable visuals action reset them. QML runs inside
the bar and is not a sandbox or crash boundary. See `distro/PLUGINS.md` for the
manifest, API contract, review behavior and runtime limitations.


PluginRegistry prefetches approved declarations and opt-in placements once, using
JsonState to avoid rebuilding unchanged entries. PluginArea, PluginDesktop and
PluginBarItems share it. The dedicated Plugins page groups management controls by plugin. PluginManagement uses shared 36 px rows
with inset 24 px actions, declared titles and plugin/monitor display names. It exposes per-copy widget settings,
bar placement and failure reset. PluginDesktop maps each placed widget to a
Bottom-layer window by default, or an opt-in click-through Top-layer window; PluginWidget
adds explicit edit handles. PluginGeometry snaps and clamps logical geometry to
Hyprland's monitor reserved area. Missing monitors retain their saved entries.
`eitr/plugin-placements.json` is an ignored machine-local preference, version 3 (versions 1 and 2 migrate on read),
with widget copies keyed by plugin/id/instance (each with its own monitor and rotation) and bar items by plugin/id. Per-instance widget data is persisted atomically under `$XDG_DATA_HOME/eitr/plugin-data/<plugin>/<id>/<instance>.json` and deleted when that copy is unplaced. Edit mode is
session-only. PluginBarItems uses fixed 24 px slots and 4 px spacing supplied by
the shell's shared metrics, inside the right group on every edge. PluginPanel
uses ThemedPopup/DockPanel for attached or detached surfaces and dismissal.

SpectrumProvider owns one on-demand cava process for media and plugins;
SpectrumConsumer resamples and caps delivery. HardwareConsumer observes DesktopData
`hardware.details` and `throughput.network` on demand for widgets declaring the `hardware`
capability while live and releases subscriptions on hide or teardown. Behind-windows widgets can opt into
temporary `OnDemand` keyboard focus (`api.acceptsKeyboard`/`api.keyboardFocus`/`api.releaseKeyboard()`),
dropping back to `WlrKeyboardFocus.None` on Escape or outside focus loss. PluginComponent supervises declared
line streams through eitr_plugin_stream.py. Placement v2 stores aboveWindows;
Top-layer widgets pass clicks through outside edit mode and hide on fullscreen
monitors. See distro/PLUGINS.md for API limits and trust boundaries.


The Plugins page prefetches installed metadata through PluginRegistry and
JsonState alongside declarations and placements. It offers enable/disable,
reviewed Add/Update/Remove, icon/preview cards and per-plugin visual controls.
Widget copy settings live in one component, PluginWidgetControls, shown by the page's
PluginWidgetCard and the right-click PluginWidgetMenu. A rotated copy's surface and input
region are its rotated bounding box (PluginGeometry.rotatedBox).
PluginWidget uses monitor-local pointer coordinates; PluginDesktop keeps motion
unsnapped until release, raises edit surfaces, and saves fitted geometry through
the locked placement helper. Transparent widgets use a separate unblurred layer
namespace; their edit outline remains visible. Edit widgets toggles all widgets
interactive; Done and Escape end editing. Above-window widgets expose their
options in the Plugins page while click-through.

Plugin appearance belongs to its author. Widgets and panels default to no host surface; panel surfaces and theme helpers are opt-in. Tiles default to the Eitr row, with `look: "custom"` providing a full-slot canvas. See `distro/PLUGINS.md`.

Auto-hide is optional in Settings > Desktop > Desktop Bar and the Settings window's Desktop Bar page. The
strip slides out in 320 ms, retaining a one-pixel edge input region; Drop instead shrinks its pill back into a drop that rises into the edge. Panels,
pending popups, Overview and dragging hold it open (notification toasts do not); a 350 ms leave delay precedes
hiding. A hidden bar reserves no space. The preference is separate from the
Centered pin and applies independently to each displayed bar.

## Edge dock

Touch the screen edge opposite the bar to reveal the application dock. It unfolds from that edge, its straight sides meeting the edge, over windows without moving or resizing them and hides 350 ms after the pointer leaves, with the shared 320 ms motion (instant with Reduce motion). It appears on the main screen, or on every screen when Displays is set to all, and never reveals over a fullscreen window.

The dock shows pinned apps first, followed by other open applications in Hyprland’s window order. Each 36 px icon slot has a 6 px gap and uses the application’s desktop icon, with a glyph fallback; Eitr’s own task and menu terminals share one Eitr logo icon. Dots below an icon count its windows, up to three, and dim when none is on the current workspace of that screen. Hover a closed pin for its name; hover an app with open windows to reveal a preview card beside the icon with a live in-memory `ScreencopyView` preview per window and its title underneath (captured only while the card is open). Click a preview to focus that window or middle-click it to close it. Click the dock icon to focus its most recently used window (including switching workspace); click again to move to its next window. Middle-click the dock icon closes the most recent window. Long lists scroll along the dock. The surface follows Blur/Theme Color and the corner preference, and the preview card respects Reduce motion and stays within the screen.

**Dock** in **Settings > Desktop > Desktop Bar** and the Settings window's **Desktop Bar** page turns it off or on. **Dock previews** (`dockPreviews` in `bar-settings.json`, default `"yes"`) toggles live window previews; when off, the hover card shows window titles only. The `dock` setting in `bar-settings.json` defaults to `"yes"`. There is no dock shortcut.

Pinned apps stay at full opacity with no dots when closed; click one to launch it in its own application scope. Right-click an icon for Keep in Dock / Remove from Dock, New Window (when a desktop entry is available), and Close or Close All Windows. Escape or a click outside dismisses the menu. Apps without a desktop entry cannot be pinned.

Drag icons along the dock to reorder pins. Drag a running app into the pinned section to keep it there, or drag a pin past that section to remove it. Other icons make room with a short animation (instant with Reduce motion); unpinned apps retain Hyprland’s window order. A thin divider separates pins from other running apps only when both sections contain apps. Menus and drags keep the dock revealed.

Pins are desktop-entry IDs stored in order in the machine-local `quickshell/desktop-bar/dock-pins.json` under `$XDG_CONFIG_HOME` (normally `~/.config`), written atomically. Fresh installs have no pins. Window matching uses desktop-entry IDs, StartupWMClass and application classes.


## Motion and panel smoothness audit

Reduce motion is off by default. Settings > Desktop > Desktop Bar > Reduce motion and
the Settings window's Desktop Bar page share `bar-settings.json` (`reduceMotion: yes/no`).
`DesktopStyle.motionDuration()` owns the policy: normal durations/easing are
unchanged, reduced durations are zero. DockPanel unfold/fold/resize, notification
group transitions, Handbook, Overview, carousel, bar expansion/auto-hide, markers,
button effects and meters use it. Infinite indicators stop under reduced motion;
loading state remains visible. Realm screenshot flashes and Fenrir are suppressed.
Data refresh, focus, notification-expiry and pointer-leave timers are unchanged.

Closed Settings and Store windows retain their small frame and IPC owner, creating
content on first open. WelcomeSession owns Handbook IPC without creating the reader
or loading its catalog until requested or the first-login welcome is due. Beautify
also keeps only its IPC owner until requested; the Time and Appearance pickers defer their visual content. Loaded content stays alive across closes.
BarPanels creates Notification Center, Control Center, media, battery, plugin and Drop
content on request, and asynchronously prewarms them one at a time after 3.5 seconds.
Notification popups and polkit registration stay eager. Special layout surfaces use
conditional Loaders; their exported items are nullable outside their active layout.
Horizontal bars also defer the vertical placement tree. The horizontal placement
remains present on vertical bars because it owns shared media/weather and menu state.

`shell.qml` owns shared state and service wiring. Each `bar/BarWindow.qml` owns one
screen's frame, input regions, bar sections and panel routing, receiving its shell
host and service dependencies explicitly. `BarPanels` retains the panel instances
and IPC handlers; `BarInputMask`, `BarTabs`, `BarIslands`, `BarDynamic` and `BarCenteredOutline`
provide the layout surfaces and input regions. Horizontal and vertical placement
components retain the existing centre/status sections. Control Center keeps its
query lifecycle in `ControlCenter.qml` and passes its controller explicitly to
navigation, connectivity, sliders, style, settings, tools and power views.

Inventory: `bar/BarWindow.qml`'s `dockPanels`, `BarPanels.showKind()`/`panels` IPC, Control Center
page routing, `qmldir`, and auxiliary popup/overlay types. `brightness`/`display`
and `volume`/`mic` are aliases of the same panels. Walker uses these same IPC
kinds; it does not instantiate another copy.

Models stay warm through background status prefetch and `JsonState.changed` guards.
Opening starts fresh queries immediately. Panels with asynchronous data wait for
the first result and a layout turn, capped at 100 ms, before their single 320 ms
unfold. Retained/static panels begin on the next layout turn. `applySnapshot`
applies changed data immediately and signals readiness; `updateContent` does the
same for parsers updating scalar or native identity-guarded properties. There is
no after-reveal data queue or geometry latch. A size target received during the
unfold animates from the current size over the remaining reveal time, so both
finish together. Ordinary size changes after opening retain the 320 ms resize.
Native QObject lists compare identities rather than serializing service objects.

Every entry below **needs live check** on all four edges, Full/Centered/Tabs/Islands/Dynamic/Drop,
both palettes, cold/warm cache and slow providers. Offscreen checks cannot prove
compositor blur, D-Bus, GPU capture, DDC or real hardware performance.

| Panel / popup and routes | Opening work found | Fix / audited decision | Status |
| --- | --- | --- | --- |
| Control Center — General (`center`) | Multiple status processes and plugin activation | Warm prefetch; immediate open queries/results; guarded snapshots; plugins activate before reveal | needs live check |
| Control Center — Tools | Static action rows; recording routes | Retained content; no open-time model query; actions still run only on click | needs live check |
| Control Center — Plugins and details | Installed registry model, icon/preview decoding | Registry already prefetches and guards changes; fixed icon slots now decode asynchronously; source URL/folder shown | needs live check |
| Control Center — Quick chat | Assistant status; conversation delegates | Status query immediate and guarded; no request until Send; closing still clears memory | needs live check |
| AI Usage (`ai`) | Cache + fresh query replaced provider model on every open | Startup cache; immediate fresh query/results; guarded usage assignment | needs live check |
| Hardware (`hardware`) | Shared broker telemetry snapshot | Subscribe on open; immediate refresh; guarded section snapshot | needs live check |
| WiFi (`wifi`) | Status process replaced devices; ping could follow during reveal | Shared cached status; refresh on open and visible-only ping; guarded device snapshot; QR generated only after explicit Share | needs live check |
| Bluetooth (`bluetooth`) | Service-backed section arrays recreated when devices changed | Apply sections immediately and compare device identities; scan remains explicit and stops on close | needs live check |
| Display (`brightness`, `display`) and monitor editor | Status/monitor/settings/nightlight/power JSON; slow DDC read | Existing prefetch/JsonState retained; immediate query parsers and open DDC read; shared size retargeting | needs live check |
| Audio (`volume`, `mic`) and device picker | PipeWire node list, scroll positioning, microphone peak monitor | Apply node-list identity changes and initial scroll immediately; peak monitor activates after reveal; no recording is started | needs live check |
| Tailscale (`tailscale`) | Shared remote-status process and facts/actions model | Prefetch shared status; guard equality; panel snapshots and refresh apply before/during reveal | needs live check |
| Streaming (`streaming`) | Same remote-status process and facts/actions model | Same shared owner and immediate guarded panel snapshot; no connection action on open | needs live check |
| Keyboard (`keyboard`) | Layout process recreated all rows | Existing startup query retained; immediate open refresh/parse; guarded layout snapshot | needs live check |
| OBS (`obs`) | Status/options query replaced controls; periodic poll | Existing startup/poll retained; immediate parsers and open refresh; guarded status/options | needs live check |
| Recording / Streaming status (`recording`) | Details query rebuilt scenes and device controls | Warm background details; immediate open refresh/parse; guarded details; elapsed clock remains live | needs live check |
| Calendar (`calendar`) | Watched reminder/event files reparsed; subscription sync on open | Immediate parsing and guards on both lists; retain six fixed calendar weeks; sync runs outside GUI and watched results apply immediately | needs live check |
| Weather (`weather`) and city search | Weather JSON replaced forecast model; async city search | Warm background weather; immediate request and parsing; guard weather snapshot; city search remains explicit/debounced; shared size retargeting | needs live check |
| Notifications center (`notifications`) | Already-retained service groups and in-memory images | No open-time process; fixed panel height; shared reveal and group duration policy | needs live check |
| Notification toasts / grouped cards | Arrival-driven delegates and image loading | Existing decoded-image cache and async fixed image slots retained; group transitions use central motion policy | needs live check |
| Workspace style (`workspace`) | Static choices and font metrics | Retained delegates/TextMetrics; shared size retargeting during reveal; marker animations honor motion policy | needs live check |
| Media (`media`) | MPRIS seek timer and cover art | Existing async fixed-size cover retained; no process/model load on open | needs live check |
| Battery / Power (`battery`) | Power-profile refresh | Immediate refresh; existing shared power data and fixed control metrics | needs live check |
| Plugin panels (`PluginPanel`) and General subviews | Author QML/data loader activates on opening | Asynchronous PluginComponent retained; host activates before reveal and reports implicit-height readiness; arbitrary author code still requires profiling | needs live check |
| Overview (`overview`) | Synchronous grid Loader, toplevel refresh and capture on open | Retain grid with asynchronous construction; defer refresh and captures until entrances finish; async sized wallpaper; dismissal remains instant | needs live check |
| Theme / Wallpaper carousel | Re-query, model clear and image cache disabled | Reuse per-mode catalog; guard equal results; async bounded image placeholders; preserve uncached artwork across theme changes; motion policy covers navigation | needs live check |
| Handbook / first-login welcome | Reload/parse complete catalog on every open | Reader and catalog created on first open or when welcome is due; retained while closed; catalog watches and async figures remain | needs live check |
| Time picker (`timepicker`) | Fixed controls; writer only on confirmation | No open-time process or image load; already instant | needs live check |
| Header More actions, widget options, device/layout choices, power confirmation rows | Retained small action lists | No background load on open; shared button images async; existing instant popup behavior retained | needs live check |
| Bar/tool/workspace tooltips | Text-only popup and font metrics | Fixed font roles, bounded width; existing delay and instant display retained; no open-time process | needs live check |
| Reload-error popup | Lazy text-only error surface | Deliberately lazy to survive shell errors; no heavy model or image work, already instant | needs live check |

Offscreen regression: `PanelMotionTests` supplies a result before revealing and
a size-changing result during the unfold, then repeats equivalent snapshots every
20 ms. It requires one continuous motion, guarded equal-model assignments, final
size at reveal completion, and no second size animation afterwards. Reduced
motion applies both results immediately without animation. Assertions in frame
callbacks are retained and cause a nonzero exit, rather than merely logging QML
exceptions. The late-result fixture reaches final size in about 342 ms including
its 20 ms preparation, with one motion.

Run `EITR_PANEL_REVIEW_RENDERS=OUTPUT bash tools/check.sh python-tests` for the
shared regression captures. Run
`EITR_PANEL_REVIEW_RENDERS=OUTPUT python3 quickshell/desktop-bar/tests/render_panel_motion.py`
for isolated per-panel measurements and dark/light captures. This harness loads
actual panel components with mock services and no live helper scripts or D-Bus.
It samples every 16 ms and fails on a second motion or size change after reveal.
The review renders are outside the checkout in `../panels-shots/`.

Per-panel results below include preparation and the first sampled final frame;
the configured unfold duration is 320 ms. These are software-renderer fixture
measurements, not live provider/hardware latency claims.

| Panel / route | Time to final size, dark / light (ms) | Motions |
| --- | --- | --- |
| AiUsageMenu | 321 / 322 | 1 |
| SystemMonitorMenu | 330 / 329 | 1 |
| WifiMenu | 329 / 329 | 1 |
| BluetoothMenu | 321 / 321 | 1 |
| BrightnessMenu | 330 / 330 | 1 |
| AudioMenu | 321 / 321 | 1 |
| KeyboardLayoutMenu | 329 / 328 | 1 |
| ObsMenu | 328 / 329 | 1 |
| RecordingMenu | 330 / 331 | 1 |
| WeatherMenu | 322 / 322 | 1 |
| CalendarMenu | 322 / 322 | 1 |
| RemoteAccessMenu | 421 / 421 | 1 |
| BatteryMenu | 322 / 321 | 1 |
| WorkspaceStyleMenu | 320 / 321 | 1 |
| NotificationCenter | 321 / 321 | 1 |
| PluginPanel | 322 / 322 | 1 |
| ControlCenter-plugins | 329 / 330 | 1 |
| ControlCenter-plugin-details | 331 / 330 | 1 |
| MediaMenu | 322 / 321 | 1 |
| AudioMenu-mic | 321 / 322 | 1 |
| RemoteAccessMenu-streaming | 422 / 422 | 1 |
| ControlCenter-general | 332 / 340 | 1 |
| ControlCenter-tools | 336 / 337 | 1 |

## Focus preset

Settings > Desktop > Focus, the Settings window's Focus page and `eitr focus on|off|status`
share a machine-local preference. Focus uses native Hyprland groups with up to
four panes per monitor and a thin Quickshell tab strip. Turning it off restores
the normal bar and effects, spreading windows two per workspace. See the
[Focus Handbook chapter](handbook/content/focus.md) for keys, monitor behavior and recovery.

### Windowed snapping

The version-matched title bar plugin forwards actual move drags to
`hypr/windowed-snap.lua`. The compositor computes hit targets, placements and
free zones with `hypr/snap-geometry.lua`. Only changed previews and invitations
go over Hyprland socket2 (`eitrsnap`) to the shell's single `SnapOverlay`.
The overlay follows the pointer output even when that screen has no bar.
Drag previews take no input. Assist uses the existing Hyprland toplevel model,
one in-memory frame per visible card and a one-shot, revalidated choice through
`hyprctl eval`. There is no background reader or cursor timer.

### Desktop data ownership

One `NetworkService` in the shell supplies every screen, bar layout and Focus
strip. The registered `DesktopData` singleton owns one `scripts/bar-data.py` child
for the entire shell. The broker imports the existing WiFi CLI adapters once into a pool of at most three
threads and schedules the summary at startup and every
10 seconds. WiFi menus and Control Center hold detail observer tokens while
open; one shared reader refreshes on opening and every 2 seconds. Only visible
WiFi menus hold latency tokens, for one probe on opening/connection and every
15 seconds. Closing or destroying a consumer releases its tokens idempotently;
zero demand stops the corresponding reader and timer. Reads waiting for domain
capacity or a pool worker recheck demand and the subscription generation before
calling an adapter. An already-running read retains its deadline and discards a
result from a closed generation. Shell update observers also release on owner
destruction. Cached details appear
immediately, with fresh panel content applied through the popup reveal guard.
Refreshes coalesce to one running read and one pending refresh. Each topic keeps
its last good data, timestamp, and loading/ready/unavailable/stale/error status.
Network actions share a busy guard across screens. QR generation has its own
guard; credentials and QR results go only to the requesting panel and are not
part of shared snapshots. The existing iwd and NetworkManager readers and action
helpers remain the backend authority.

The version 1 transport uses bounded newline-delimited JSON on stdin/stdout;
Adapter logs never enter protocol stdout. Requests use `subscribe`/`unsubscribe`
with a topic and unique observer token, or `refresh` with a request ID. Topics are
`network.summary`, `network.details`, `network.latency`, `capture.summary`,
`capture.details`, `capture.options`, `power.battery`, `power.profile`,
`power.radios`, `display.topology`, `display.settings`, `display.brightness`,
`display.nightlight`, `hardware.details`, `remote.availability`, `remote.status`,
`weather.default`, `ai.usage`, `updates.status` and `account.picture`. State snapshots carry
`v`, `op`, `topic`, `token`, `id`, `epoch`, per-topic `seq`, `status`, `data`, and
`ageMs` (null before a successful read). A `hello` establishes the epoch; reconnect
replays current tokens and sends full snapshots. Old epoch/sequence results are
ignored. Reads have deadlines and D-Bus calls time out within 5 seconds. A timed-out
read keeps its topic occupied until its thread returns. Scheduling sleeps until
the next due read or a demand change. Output retains only the newest queued
snapshot per topic/token and domain. Reliable replies retain their order; input
pauses at the output high-water mark and yields between frames so startup and
restart subscription bursts cannot starve the writer. Already-admitted actions
and queries are bounded, keeping queued output bounded while stdout is stalled.
Domain busy/name frames are emitted initially and only when those values change.

Broker exit retains good data as stale and retries with capped exponential delay
and jitter, stopping after six retries. `eitr-shell desktop-bar ipc call -- data retry`
allows explicit recovery; `eitr-shell desktop-bar ipc call -- data status` returns topic
ages, error codes, in-flight/pending counts, observers and restart count, without
network identities or raw data. Each status call requests diagnostics once and
returns the diagnostics received from the previous call; there is no status polling. Native desktop controls remain independent.
Network actions use request IDs and a bounded ordered broker queue and share serialization with power/radio writes. Busy state is shared across screens; results and error codes return only to the originating panel. Each helper receives credentials on stdin and is killed and reaped at its operation deadline (enterprise: 120 s). Timeout or broker death means outcome unknown: reconcile state and retry explicitly. Writes are never replayed. QR remains an ephemeral helper outside the broker.

Subscription regression checks execute production panel and Control Center lifetime
handlers against the protocol client for 20 open/close or destroy cycles, including
reconnection and pending queries. An offscreen QML harness exercises the production
plugin Loader, spectrum consumer and update observer through unload, asynchronous
load cancellation and owner destruction. Broker tests cover every topic at zero
demand and closing while queued for a domain slot or executor worker. These tests
use isolated view dependencies and fake transports/adapters; they do not verify
physical monitor hotplug, complete rendered Control Center navigation or plugin
installation/removal on a running desktop.

### Capture data ownership

The singleton `ObsStatus` adapts `capture.summary`, `capture.details`, and
`capture.options` from the same `DesktopData` broker. Imported OBS reads run in
the bounded worker pool; they do not launch Python per refresh. Summary checks
run at startup, on window changes and explicit refresh, then every 2 seconds
only while an OBS window or process is known to exist. Recording panels share
one 2-second details reader while open; details also update the summary, so no
parallel summary check runs. Options refresh on open or after writes, without
periodic polling. Unavailable reads retain last-good data with controls disabled;
unknown status never becomes a confirmed stopped state.

Capture actions, including option writes and preparation, use request IDs and
one bounded ordered domain queue. Busy state is shared across screens; results
return to the requesting controller. The existing prepare/close/reveal delay
before starting capture is preserved. The OBS stop command keeps its 30-second
deadline, within a 45-second total budget for notification and idle cleanup.
Timeouts and broker death leave an unknown outcome, require state reconciliation,
and never replay writes. `obs-control.py` remains the standalone CLI for Walker,
screenshots and shortcuts, with the same output and translation behavior.
`eitr-shell desktop-bar ipc call -- data status` includes capture topic diagnostics
without recording paths, scene names or raw OBS data.

### Shared battery, power and radios

`PowerService` consumes `power.battery`, `power.profile` and `power.radios` from
DesktopData. Imported adapters share the bounded worker pool and per-call deadlines;
the standalone battery, power-profile and airplane CLIs retain their output.
The broker derives system-battery capability once with `eitr_battery`; peripheral
batteries do not enable laptop controls. Battery reads retain the 30-second cadence.
Profile reads run every 3 seconds while Brightness is open, otherwise every 5 seconds
while Battery or Control Center is open. Radio reads run every 5 seconds only while
Control Center is open. Multiple screens share these reads and release demand on
close/destruction. One shared read preserves the existing 8-second startup warmup. The shell alone presents the existing low-battery hook at 15%
and warnings at 10% and 5%, including after suspend gaps.
Profile and airplane writes have request IDs, ordered serialization with network
writes and originating-panel results. They keep the existing helpers and privilege
boundaries. Unknown outcomes require a successful refresh and explicit retry;
writes are never replayed. Data status includes all three power topics.


`DisplayService` shares `display.topology`, `display.settings`,
`display.brightness` and `display.nightlight` through the same broker. The display
domain loads on first demand inside the bounded worker pool; import and read
failures affect the requested topic without preventing other domains from starting. Hyprland
monitor/configuration events and the watched primary/preferred output files
refresh topology; shell geometry, desktop widgets and display controls use one
monitor snapshot, including reserved edges. The saved main display, preferred
connected output and largest-display fallback order is unchanged.
Brightness and night-light reads retain their three-second interval only while
observed; startup warms each once. DDC brightness is never periodically polled.
Brightness reads share the CLI fallback for missing backlight/DDC controls:
`ready` with `available: false`, without a broker error.
Slider writes keep the latest pending value and suspend read demand until the
write queue drains. Panel actions and display trials still use their existing
helpers; the independent trial rollback survives bar or broker exit. The
standalone display and hypridle brightness commands remain available. Settings
can initialize the shared monitor snapshot with a bounded read when topology has
not arrived yet; a gaps-query failure does not invalidate usable monitor data.


Hardware read ownership
-----------------------

`hardware.details` owns the hardware sampler and session identity in the broker.
The Hardware popup, including Control Center's Hardware entry, subscribes on open
and releases on close or destruction. Opening refreshes immediately; multiple
screens share one 2-second sampler, with no periodic sampling after the last
observer closes. An already-admitted read may finish; a closed generation cannot
publish its result. Identity discovery is retained across opens, including failed or timed-out
GPU probes. The popup keeps its last good sections on failure and uses the existing
translated unavailable message. `system-details.py` remains an independent CLI with
its existing JSON and optional stdin identity contract.

Audio port ownership
--------------------

A sound card plays through one profile at a time, so PipeWire only has devices for
that profile's ports. The `audio` query (`scripts/audio-domain.py`) lists the other
available ports of ALSA cards from `pactl` (`ports`) and switches a card's profile to
one of them (`select`, accepted only for a port that read offers). `services/AudioDevices.qml`
reads it while an audio picker (the Audio panel, Settings > Sound, Drop's sound page) is
on screen and when PipeWire's devices change meanwhile, never on a timer; after a switch
it makes the new device the default once PipeWire has it. USB devices offer only ports
known to be connected, and Bluetooth cards are left out (their other profile is the
call mode). Renames of monitor audio are keyed by the monitor's name, since a graphics
card's ports can trade places.

Network throughput
------------------

`throughput.network` (`scripts/throughput-domain.py`) turns the byte counters of the
physical network adapters in `/sys/class/net` into download and upload speeds, from the
difference since its previous read; it is read every 2 seconds only while Settings >
Overview observes it, and the first read after a pause reports no speed.

All domain adapters load lazily on demand inside the bounded worker pool, under
the read deadline. Each domain can occupy at most two of the three pool
workers, so one slow domain cannot fill the pool with sibling topics. A failed or slow import marks only that topic unavailable;
it cannot prevent broker startup or another domain's reads. Capture's ordered
action controller belongs to the broker, separate from its lazy read adapter.
`eitr-shell desktop-bar ipc call -- data status` includes hardware demand,
freshness and read errors without scheduling periodic diagnostics.

### Weather and AI data ownership

`weather.default` shares the weather calculation and compatible disk cache with
`weather-status.sh` and `weather-popup.py`. All bar screens and default-location
panels consume it; the broker schedules one 15-minute reader. Opening a panel
checks the same 15-minute cache. City search and alternate forecasts use bounded
`query`/`reply` requests addressed to the requesting panel, cancelled on close or
replacement. They never replace the default forecast or its disk cache. Alternate
cities remain session-only. HTTP calls have five-second limits within a total
17-second budget; provider 429 responses establish cooldowns.

`ai.usage` refreshes on opening and every five minutes only while observed.
The shared adapter reconciles cached accounts before refreshing; at most two
account jobs use the three-thread broker pool, leaving room for other domains.
Closing the last menu prevents queued accounts from starting; active calls drain
under their existing command/HTTP timeouts. The AI adapter is then released, so
its provider implementation is not retained at idle. Account cooldown deadlines
survive adapter release without retaining provider payloads. `ai-popup.py` and
`ai-usage.py` retain their standalone interfaces and compatible cache; the popup's
session selection file is unchanged. Diagnostics expose only topic-level codes
and counters, never account identifiers or provider responses. Adapter imports
and reads run lazily in the bounded pool; an import failure affects only its domain.

### Update data ownership

The broker lazily imports `updates.py` in its bounded worker pool. It checks
45 seconds after startup, every six hours, and on the `updates refresh` IPC after a
partial (pacman or AUR) update or a manual check. A successful System Update sends
`updates updated` instead: the icon shows up to date without a fresh check until the
next successful scheduled one. Concurrent refreshes coalesce into one
follow-up check. Each external command retains its 120-second timeout; the read
budget is 365 seconds for the three sequential commands. Private checkupdates
package databases remain separate from the system database. Successful zero,
offline and unreadable results are distinct; failed checks never report up to date.
The shell retains presentation, count-based notification deduplication and task
terminal launching. A silent `yay -Qua` exit 1 is a successful empty AUR query, so it does not
discard repository updates. The standalone CLI retains its output and updater actions
remain outside the broker. All domains initialize lazily inside the worker pool;
an import failure remains local to its domain. Screen/VM acceptance is pending.

### Password prompt ownership

`panels/PolkitPrompt.qml` is the session's polkit authentication agent (Quickshell's
`PolkitAgent`). Quickshell queues concurrent requests and exposes one `AuthFlow` at a
time; the prompt covers the screen focused when the request arrived with an Overlay
layer holding exclusive keyboard focus, and `panels/PolkitDialog.qml` draws the card
(message, identity or identity choice, password field, error line, Details with the
action id, Cancel and Authenticate). Enter answers, Escape or Cancel cancels, and clicks
beside the card do nothing. The typed answer goes straight to `AuthFlow.submit()`; the
field is cleared on submit, identity change and close, and is never logged or stored.
Request text is plain text, never markup. `eitr-shell desktop-bar ipc call -- polkit
status` prints `registered` or `unregistered`, which the login fallback reads.

### CLI result contracts

`scripts/bar_data_topics.py` owns the pure topic registry: names, domains, refresh
intervals, read budgets and result validators. It imports no domain adapters;
`bar-data.py` retains transport, demand scheduling and lazy domain initialization.

`tests/fixtures/domain-results.json` covers every topic's CLI shape. Validation
preserves nullable fields and optional keys, rejects incorrect field types,
non-finite numbers and oversized results, and runs before publishing AI cache data.
An invalid AI cache never prevents fresh collection. Installed assistants without
a usage reader are omitted from cached usage just as fresh CLI collection omits them.

| Domain | Valid empty/unavailable results |
| --- | --- |
| Network | Empty devices, offline saved networks with null strength, null ping/loss, ping exit 1 with packet loss |
| Capture | OBS absent (pgrep exit 1), empty scene/source lists; `ready: false` retains the explicit unavailable status |
| Power | No system battery, no profiles/daemon, empty radios; capabilities stay false without a broker error |
| Display | Empty monitors; null mirror/anchor; optional HDR fields; empty modes; absent brightness/night-light capabilities |
| Hardware | Empty sections and rows; null GPU usage when telemetry is missing or a command fails |
| Remote | Policy denied with empty service objects, missing clients/services, empty peers and addresses |
| Weather | Empty forecast days, formatted forecast temperatures as strings, existing cached/unavailable fallback; city search may return no results |
| AI usage | Empty providers/accounts/windows, optional updated/error keys, null plan and reset timestamps; unavailable accounts are omitted |
| Updates | checkupdates exit 2 and silent yay exit 1 are successful empty results; offline/unreadable results remain distinct from zero |

### Catalog data ownership

`SettingsWindow`, `Handbook`, `Catalog` and `ClockWindow` (which draws its own dial instead of the sidebar) are `FamilyWindow`s (`settings/FamilyWindow.qml`):
a `LibraryWindow` whose opaque colour and roles come from `SettingsPalette`, so they
follow the theme or, when Settings chooses it, the website palette. They share
`FamilySidebar` (the header box with the Eitr logo, a Cinzel title and gold subtitle,
search field, rune group captions, rows with a rune that turns gold when selected and the
sliding gold marker; entries are `{id, title, rune, group, groupRune}`),
`FamilyPageHeader` (gold rune breadcrumb, Cinzel title and description), `ControlCard`,
`ControlRow` and `PanelButton`. `SettingsWindow` uses the bar's `eitr-catalog` app id
and a translated Settings title. SUPER+comma toggles it; SUPER+I toggles Control
Center. Its opaque theme canvas has no blur. Like the Handbook and Eitr Store,
it opens at its default size every time; a resize lasts until it closes. Outside clicks leave it
open. `settings toggle`, `settings show <page/tab>` and `settings close` control it.
Eitr Store has its own application window in the same family. The registry in
`distro/store-kinds.json` drives kind tabs under Discover and Installed. The pinned sidebar footer opens
Updates across kinds for selection and inspection. Discover
merges source lists and shows Official/Community badges with a provenance filter;
the search field stays in the selected section and kind. The filter menu groups Source, theme Appearance and plugin capabilities. Ctrl+1–4 switches kinds.
`store show [kind] [tab]`, `store toggle`, SUPER+Alt+S and the desktop launcher open it.
The `catalog` target remains an IPC alias, as do `panels show catalog` and
`host.showCatalog()`. Appearance's **More themes** opens Themes / Discover.
Plugin permission review and lockscreen administrator authentication remain in
their existing backend owners. See [Store architecture](../../distro/STORE.md).

`settings/SettingsIndex.js` owns sidebar groups, page IDs, descriptions, search
keywords and tab routes. System is the first page and includes the profile
and system overview; `settings show you` remains an alias. Its nine palette swatches
match the theme cards: background, foreground, accent and color1 through color6.
Eitr Store is absent from Settings navigation and search.

Settings uses bundled Cinzel titles, Elder Futhark group captions,
Noto Sans Runic page marks and the light/dark `SiteStyle.bronze` ink owned by
`SettingsInk`. The canvas stays opaque. `SettingsPalette` owns its theme or website colours and watches the machine-local `eitr/settings-app.json` (version 1, palette theme/website); `settings palette theme|website` changes that preference.
`SettingsPageHeader`, `ControlCard` and `ControlRow` share headings, borders,
descriptions and spacing. Cards enter with a short fade/slide; the gold sidebar
marker slides between rows. Both follow `DesktopStyle.motionDuration`.
`ChoiceDropdown` provides keyboard navigation and a checked current option;
`ChoiceSegmented` groups short choices. Booleans use `PanelSwitch`; sizes and
levels use `PanelSlider`; wallpapers retain their thumbnail grid.
Connections (legacy alias `network`) separates Wi-Fi/backend and Bluetooth with `TabStrip`; Displays separates monitor controls and Night Light, and Appearance separates theme/wallpaper, fonts/cursor and terminal. Search and IPC resolve page/tab destinations.
Desktop Bar uses reusable picture cards for layout, position, appearance and media; window gaps and corners use real catalog values. Lockscreens use shipped preview images (Hyprlock falls back to a drawn clock/password sketch); cursor summary supplies a sample when installed theme files can be decoded. Workspace, display and clock choices retain their controls. Settings helpers and
embedded device panels retain ownership of their reads and writes.

Desktop pages use `SettingsStyleState` for helper
summaries and guarded writes. `SettingsAppearanceModel` supplies both the carousel
and inline theme/wallpaper selection. Event sound controls are shared through
`EventSoundSettings`. Displays embed the existing display panel through
`DockPanel.inlineParent`, without focus grabs or detached surfaces; closing its Loader
releases the panel's observer owners. Sound, Wi-Fi and Bluetooth are Settings pages
built on the panels' services: `ConnectionRow` rows connect when clicked and show
progress and errors inline, `ControlCard.headerActions` holds each tab's single Scan
action, and `BluetoothDiscovery` is the scan run shared with the Bluetooth panel. Input uses
`KeyboardLayoutRow` and the keyboard helper for selecting, adding, removing and
ordering layouts. Streaming sits beside Connections in Devices, reuses remote.status and the shared Sunshine controls, and gives Moonlight its own install/open row. Git, Cloud and Security expose direct helper actions inside Settings; interactive forms retain task terminals. AI Assistants manages installation, accounts and collaboration without opening Walker. Panel footer links open Settings directly through the owning shell. Embedded panels hide return links and ignore popup focus/review dismissal.

Window gaps share `eitr/style.json` with Corners. `tools/choice-lists.json` owns
None (0/0), Small (3/6), Default (6/12) and Large (12/24); the generator supplies
QML, Python and Lua choices. The helper parses the saved JSON and atomically
generates `eitr/window-gaps.lua`, read by Hyprland on reload.
Window layout uses the same preference, generation and reload path through
`eitr/window-layout.lua`. Tiling (dwindle) is the default; Scrolling exposes direction,
column width, focus fit, follow focus and single-column fullscreen on Settings > Windows.
Walker > Settings > Desktop > Windows > Window layout also offers direction and width submenus.
The scrolling-only SUPER+ALT+arrows focus windows; add Shift with Left/Right to swap
columns. SUPER+ALT+Equal/Minus cycle the configured widths. Their helper checks the
active layout before dispatching a native layout message.
Changing gaps uses the same config reload path as Corners. DisplayService refreshes
live topology and gaps on `configreloaded`, including existing island/panel spacing.

`store/StoreContent.qml` composes the sidebar, grid, cards, detail, data review,
plugin review and removal sheets. `StoreState.qml` owns transactions and view
state; `StoreKeyboard.qml` owns keyboard navigation. `panels/CatalogContent.qml`
is a compatibility type. Store source sizes are checked against the repository baseline.

Store queries retain the `catalog` domain through DesktopData. `catalog-domain.py`
owns transport, deadlines and cancellation; `eitr_store_backends.py` dispatches
registry backend IDs to the existing theme, plugin and lockscreen owners and the
wallpaper backend. Two persistent workers share the bounded broker pool.
One serves update checks and their history. The other serves listings and
actions. Actions wait for active checks before taking the listing transport.
Opening loads the visible catalog and refreshes the shared community feed on its first use. Other catalogs load when their kind is opened or when a search spans kinds. Updates still checks every updatable kind and loads Installed metadata for the kinds with results. Card previews can retry when revisited, up to three attempts per opening. Reads have a 60-second deadline and actions a 300-second deadline. Closing
cancels owned queries and interrupted actions are never replayed. Refresh
Installed after an unknown outcome. Index, artwork and review
caches keep their machine-local names. The plugin index remains metadata-only;
code and permission review stay in the existing prepare/confirm path.

Settings, the Handbook and the catalog share `LibraryWindow` focus, sizing and Hyprland rules
through `FamilyWindow`. The Handbook groups chapters by their `group` in `handbook/chapters.json`
(translated with the chapter titles) and gives each group and chapter a rune from
`HandbookModel.js`; search results keep their ranking under one Results caption. The page
header shows the group, chapter title and summary, so the chapter's own first heading is
not repeated; headings are carved, level 3 in gold small caps, and code blocks and tables
sit in cards. Catalog backend queries and review
flows retain their existing ownership and cancellation behavior. Offscreen tests
render Settings with dark and light theme fixtures and no live services.

### Profile pictures

Settings > User shows the avatar, the name and **Change picture** (plus **Remove** when a
picture exists); the Settings System overview's avatar opens that page, as do
`panels show picture`, `settings show user` and Walker's Users > Profile Picture.
Change picture runs `eitr_avatar.py choose`, which asks the desktop portal's file chooser
(`org.freedesktop.portal.FileChooser`, served by xdg-desktop-portal-gtk) for one image and
waits for the person without a deadline, so it runs from Settings rather than the data
broker. The chosen file opens in `panels/ProfilePicture.qml`, the one crop editor, shown
as a modal sheet centred over the Settings window: drag or use arrow keys to move; wheel,
slider and +/− zoom from 1× to 4×. Enter saves; Escape or Cancel discards the pending crop.
Control Center's navigation shows the picture for display only (no button, hover or
tooltip) and shows nothing when there is none. The shared `Eitr.Avatar` draws a circular
image or an accent-filled initial; the Control Center and lockscreen designs set
`showInitial: false`. `account.picture` reads on observation and after actions, without a timer.
The lazy account domain uses `distro/lib/eitr_avatar.py`; preview/save/remove
actions run as bounded helpers (25 seconds each), are killed and reaped on timeout, and
are never replayed. Failures retain `.face` when AccountsService cannot update SDDM.
Snapshots carry the file mtime so replacing the image reloads the navigation avatar.
Official and offline installation both consume `distro/packages.txt`, including AccountsService.

Shared choices live only in `components/`: `ChoiceSegmented`, `ChoiceDropdown`,
`PictureChoices`, `TabStrip`, `ChoiceLevel`, `ControlCard`, `ControlRow` and
`ToggleRow`. Their foreground, background, accent, gold/ink and surface parameters
keep Settings’ palette independent of panel colours. Carved labels are opt-in.
`BarPreview`, `PositionPreview`, `AppearancePreview`, `MediaPreview`, `GapsPreview`,
`CornersPreview`, `LockscreenPreview` and `PalettePreview` draw reusable examples;
workspace pictures reuse `WorkspaceMarker`. Compact picture cards wrap at panel width. Bar pictures use larger cards, at most
three per row, with upright edge-specific content and a screen-centred clock.
`ChoiceDropdown` is the one selector for a list of choices, always in its outlined form
(`floatingLabel` on the border, `helperText` below): Settings pages, the Display
editor, the OBS scene, the Audio panel's output and input devices (with a per-row Rename
action) and Settings > Input's Add Layout. Its list is a `Popup` in the window's overlay,
directly under the row at the row's width, scrolling past eight rows and opening upward
when there is more room above; opening it never resizes its card or panel. Inside a bar
panel it stays within that panel's surface, the only part of the layer-shell window that
takes input; elsewhere (Settings, panels embedded there) it stays within the window.
Outside clicks, Escape and choosing close it; Up/Down/Enter work from the row.

`MonitorMap` shares `MonitorGeometry.js` between Displays and the Display editor.
`DisplayService.topology` supplies coordinates, models and the primary output;
`display.settings` supplies mode, scale, transform and position, and the panel’s
pending trial result overrides that monitor until kept or reverted. Logical
sizes swap for odd transforms before division by scale. The fitted map preserves
negative offsets, centres a single monitor and emits selection without dragging.
It displays disabled monitors if supplied, and uses dashed trial outlines.
`tests/test_shared_choices.py` renders changed panels in isolated dark/light
fixtures; `test_monitor_geometry.js` checks placement, rotation, scaling and bounds.

ChoiceDropdown lists use the window bounds and register their background with the
bar window's choicePopups while open. BarInputMask includes those surfaces in
all layouts; closing removes them. Typing highlights a case/accent-insensitive
prefix without applying it; Enter applies. Dynamic navigation reserves a 40 px
band on the bar side and adds that space to the panel's requested dimensions.

The profile-picture chooser uses the GTK portal's `xdg-desktop-portal-gtk` app ID
and a stable ` · Eitr` title suffix to select its floating, centred Hyprland rule.
The installed Quickshell QML window API has no xdg-foreign handle export, so the
portal receives an empty parent identifier and placement relies on that rule.
The portal creates its dialog from the caller's title (see upstream
[src/filechooser.c](https://github.com/flatpak/xdg-desktop-portal-gtk/blob/main/src/filechooser.c));
GTK3 derives its Wayland app ID from the program name in
[gdkwindow-wayland.c](https://github.com/GNOME/gtk/blob/gtk-3-24/gdk/wayland/gdkwindow-wayland.c).
