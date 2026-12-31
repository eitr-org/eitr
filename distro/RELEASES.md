# Releases

Right-click the bar’s equalizer or Drop’s music note to preview Bars, Line, Mirrored
and Dots, choose Narrow, Medium or Wide for fewer or more bars at the same height,
or open Music Visualizer. Settings > Desktop Bar > Look offers the same styles and
widths. Ten bars at Medium remain the default. While playback is paused the equalizer
draws nothing and keeps its space. In the Media panel, scroll the timed lyrics to read
ahead (they return to the sung line while playing, and stay put while paused) and click
a line to jump the song there. The sung line is italic in the accent colour instead of
larger and bold, so lines no longer rewrap and jump, and the glow around the cover
swells with the bars. The controls and progress bar now run along the panel's bottom, and
while a song plays the progress bar is a held note: two glowing strands twisting round each other, with a few
small sparks at the knob.

Docker containers reach the internet again with the default iwd backend: the Ethernet
network file now matches real network cards only, so Docker's virtual links stay on their
bridge. This is what kept the Windows VM from downloading Windows. Updated systems apply it
at the next boot.

A Windows installation is easy to follow: setup opens it in the browser when it finishes,
the Windows window and Settings > Windows VM show its progress with a Watch Installation
button, and opening Windows before it is ready shows the installation instead. Removing or
reinstalling Windows forgets the old Windows' RDP certificate, so the new one no longer
triggers FreeRDP's "certificate has changed" warning.

A connected cable now carries traffic before WiFi with the default iwd backend too, and
every bar layout shows a plug and "Ethernet" while it does; unplugging returns to WiFi.

Windows apps follow the workspace layout even when their title arrives late. Eitr’s
FreeRDP client identifies dialogs and popups by window style so they can float immediately.

Windows apps maximize within the focused monitor’s usable area and request a repaint
after Windows confirms a move or resize. On Windowed workspaces, drag a border to
resize any window, including Windows apps; tiling and scrolling layouts keep SUPER + right drag.

Windows apps use Eitr’s FreeRDP X11 client to send one move after a drag settles,
compensate for invisible Windows borders and request a repaint when reconnecting.
The full Windows desktop keeps its existing client.

The Eitr lockscreen shows the time, in its Norse numerals, inside the turning gold
rune ring in place of the EITR wordmark; the password card moves up beneath it.

Settings > Desktop > Windows offers a third window layout, Windowed, beside Tiling
and Scrolling: windows float with title bars in the desktop bar's colours, with
close, minimize and maximize on the chosen side, for the whole desktop or chosen
workspaces. Apps with their own frames, such as Chrome, get the same title bar and
show no buttons of their own in any layout. The welcome tour shows the three layouts.

In Windowed, drag to an edge or corner to snap a window or to the top to choose a
layout. Snap Assist offers other windows on that workspace for each free zone.
SUPER + Left, Right or Down fills a half. SUPER + Up maximizes or restores.

Guided installation extracts a prebuilt system image from the ISO and uses
the supplemental pool for machine-specific and selected optional packages.
Each installation creates its own pacman keyring, built while the image is
extracted, and its own initramfs. In the release VM an installation takes about
70 s instead of 2 minutes, on a 6.4 GB ISO; installing beside Windows 11 keeps
every Windows partition and both systems start from Eitr's boot menu.

Login starts Elephant and session preparation independently of the bar, bounds
renderer and IPC probes, and shares saved-setting, plugin and keyboard reads.
The polkit watchdog starts with the session; machine-local milestones record
startup readiness for diagnosis.

Plugins may place up to two bar items immediately before the screen-centred clock,
with status-group overflow. The optional official World clock plugin uses this slot
for offline city times; clock-slot items follow weather visibility in each layout.

Walker opens menus while their descendant index prepares in the background.
Typing reuses one policy snapshot per query; English skips the full translation
catalog, Apps uses one directory scan, and backend readiness no longer waits
for the full search warm-up.

Eitr Light adds the light Primordial Venom palette, local light Neovim and VS Code
themes, and four still wallpapers led by Dusk Fjord. Eitr starts with Aurora
Fjord, then Dusk Fjord, Rune Seal and the animated Runestone. The fjords use
flat ink cel shading with separately generated panoramas. Eitr and Eitr Light
are the built-in pair. Afterglow and the ten realm themes are official Store
packages. Upgrades carry forward themes referenced by existing settings offline.
On the first login of a newly set up account, Eitr waits for connectivity and
installs Kanagawa, Muspelheim, Star Wars, Pokemon and Cyberpunk 2077 through
the Store. The active theme stays the same. Upgrading existing accounts does
not enroll them.

Walker groups desktop preferences under Settings, with System information and
maintenance inside Settings > System. Main includes Quick Actions and Plugins;
plugin installation, updates and installed actions now share the Plugins menu.
Remote access separates Setup from everyday connection and sharing actions.
Battery Charge Limit is hidden without a system battery; choice menus describe
and check their current selections.


Settings > Style > Terminal and Control Center > Style offer Kitty (unchanged default) or
optional Ghostty. Theme/font generation and user terminal launchers follow the
choice; missing Ghostty offers the normal official-package install and keeps Kitty
until successful. Eitr utility terminals retain Kitty-specific options and rules.
Ghostty is excluded from the ISO payload. Terminal settings also offer opacity,
padding and a blur toggle for both terminals, keeping 75% opacity, no padding and
blur enabled by default. Gentle, Medium and Strong blur strength is shared with
Desktop Bar settings because Hyprland uses one global strength; Medium preserves
the existing compositor settings. Personal terminal overrides remain last.
Live package verification is pending.

Settings > Style > Lockscreen adds Eitr, the new default for fresh installations: the EITR
wordmark in the theme's accent inside the boot splash's gold rune ring, a starry
sky with the Milky Way, shooting stars and the desktop's aurora on black, Norse
clock numerals and runes carved into the password field. Authentication unlocks
immediately, and previews close instantly. Only Backspace and Delete crumble
runes; submission, failed login and account changes clear them instantly. Reduce
motion holds it still. PAM is unchanged; existing lockscreen choices are kept.

Eitr is the new default theme (formerly Norse), using the approved Primordial Venom palette and
Eitr’s own palette-driven colorscheme for Neovim. Saved Norse selections and wallpaper paths
migrate to Eitr; the old theme command name remains an alias. Existing artwork
is retained. Boot, shutdown and disk unlock colors stay fixed; setup wizards follow
the current desktop theme (Eitr's palette in the installer).

The Plymouth wordmark flows a left-to-right gradient using the terminal progress
palette and pace, with blended frames. The gold rune ring appears during boot
and shutdown; disk unlock shows only the logo, neutral prompt and password field.
Generated assets retain the existing package refresh hook. VM review is pending.

Optional bar auto-hide reveals at the screen edge, holds open for panels and
dragging, and frees the reserved window space while hidden. It is off by default.

`eitr about` opens or focuses the existing About window through Walker’s action.

Plugin management uses compact rows with a separate detail view. Widget menus
wait for their popup to map before taking focus; editing keeps its Wayland
surface stationary and saves snapped geometry on release. Live Hyprland review
is still required for the reported menu and drag issues. Panel grabs now require
a visible window with a live anchor, and losing a plugin anchor closes its panel.
Reviewed plugin terminals release menus and widget editing before launch;
approval reloads also end editing for installs started through Walker.

The desktop bar reloads in place when idle after an EITR desktop package
upgrade or an approved plugin install, update or removal. System Update waits
for its post-update hooks before releasing one reload. The Store stays open
until you close it.

Settings > Security adds reviewed account creation and read-only human account rows. New accounts initialize their own desktop at first Hyprland login through UWSM; deletion is not offered.

Install > AI CLIs now includes OpenCode from Arch Extra and Pi through NVM/npm.
The managed Eitr skill supplies one source of desktop guidance to Claude Code
through `~/.claude/skills/eitr` and Codex, Gemini CLI and OpenCode through
`~/.agents/skills/eitr`, with user edits preserved during updates. Pi is unavailable in Ask before changes
because it has no built-in permission prompts.

Control Center quick chat includes the localized Handbook overview, Learn shortcuts
and allowlisted installed-tool highlights with connected-monitor HDR capability.
The overview shares the existing bounded Handbook context budget.

Organization profile Flatpaks now install for the desktop user at the first boot
with a network connection, avoiding extra-data sandbox failures in the installer
chroot. Failed installations remain queued for the next boot.

EITR releases use semantic versions with a Norse codename per minor release.
`distro/release.json` is the single source: the package version, About, the
problem report and the ISO name and boot menu all read it.

| Version | Codename | Stage | Milestone |
|---|---|---|---|
| 0.3.0 | Ymir | alpha | Desktop code shipped by the package; offline installer, signed package repository, factory reset, dual boot |
| 0.4.0 | Audhumla | alpha | Updates through System Update, tested from the previous release |
| 0.5.0 | Yggdrasil | beta | Automated VM install, upgrade and reset tests |
| 0.6.0 | Mimir | beta | First public preview: a download for early users |
| 0.6.1 | Mimir | beta | The public preview's everyday features: dictation, package search, Tools menu, display settings, ultrawide wallpapers |
| 0.6.2 | Mimir | beta | Updates served from download.eitr.info |
| 0.6.3 | Mimir | beta | Real-desktop screenshots on the site and smaller downloads |
| 0.6.4 | Mimir | beta | Translations (Portuguese, Spanish, German, French), multi-monitor arrangement, Control Center, AI assistants, crash help, OBS defaults |
| 0.6.5 | Mimir | beta | HDR switch and HDR games, Tabs bar, assistants (SUPER+A, quick chat, accounts), calendars, your own themes, faster disk unlock, stronger disk passphrases |
| 0.7.0 | Huginn | beta | Plugins, the Eitr theme with its own Neovim and VS Code colours, Focus mode and the Islands bar layout |
| 0.7.2 | Huginn | beta | The Settings app, the Themes & Plugins window, a Handbook that opens with a welcome tour, Wi-Fi and Bluetooth in Connections, and new Eitr wallpapers led by the Rune Seal |
| 0.7.3 | Huginn | beta | A scrolling window layout, workspaces shared across or split between monitors, Settings search that finds any setting, outlined fields, tabs and Material sliders and switches across Settings, and herdr for AI coding agents |
| 0.7.4 | Huginn | beta | Japanese, Simplified Chinese and Korean with a Language step in the installer, the Drop bar layout and its dashboard, plugin widgets you can copy and turn, Eitr's own password dialog, a wallpaper per display, and notifications and recording that follow the display you use |
| 0.7.5 | Huginn | beta | The Eitr Store, Backup and Restore, the Clock app, editors for keybinds and window rules, sharing the login screen, Clean My Eitr, window previews in the dock, and typing Japanese, Chinese and Korean |
| 0.7.6 | Huginn | beta | A lighter ISO: only Eitr and Eitr Light inside, with starter themes downloaded at first login; themes removable from the Store, which got faster with sorting; the GitHub plugin; the bar reloads itself after updates |
| 0.7.7 | Huginn | beta | Installation in about a minute from a prebuilt system image, tested beside Windows 11 |
| 0.8.0 | Muninn | beta | Eitr for everyone: the Windowed layout with title bars, Windows in a window, twelve offline games, AI accounts by folder, Store ratings, idle timings in Settings and Restart and Shut Down on every lockscreen |
| 0.8.1 | Muninn | beta | Snap layouts and Snap Assist in Windowed, and Windows apps in their own windows beside Linux apps |
| 0.8.2 | Muninn | beta | A connected cable carries traffic before WiFi and shows a plug in every bar layout |
| 0.9.0 | Sleipnir | release candidate | The exact ISO intended for 1.0: repeated clean installs, upgrades from earlier public releases and destructive recovery tests in isolated environments, until installation, maintenance and recovery are reproducible on the declared supported configurations |
| 1.0.0 | Bifröst | stable | A supported hardware matrix, tested upgrade paths, documented rollback limitations, a security-update process and a clear compatibility policy |

Milestones we can verify ourselves (virtual machines and the owner's desktop)
come first. Anything that needs hardware we do not have, such as laptops, other
GPUs or a real Windows/BitLocker disk, waits for the public preview and lands in
0.7.0 or later; 1.0.0 does not have to come soon.

Later codenames are planned, not promised: a release may move to the next row
when its milestone changes. Patch releases (0.3.1) keep their minor's codename.

## Eitr Games

Main > Games includes Chess, Dama, Minesweeper, Solitaire, Sudoku, Reversi,
Four in a Row, Mahjong Solitaire, Snake, Falling blocks, Backgammon and Go.
GNU Go provides offline computer play on three board sizes. Each game has
four levels and saves results locally. Chess includes Stockfish and a shared
board for two players. Dama also supports English checkers.

Search for Games with SUPER+Space to open the grid. Each game shows its
rules on first use and keeps them in the sidebar alongside the timer,
difficulty, setup and actions. The Handbook has the same rules. Unfinished
games resume locally with their settings and elapsed time. Snake and Falling
blocks return paused. Starting over asks before discarding progress. Moves,
cards, dice and results make short sounds at the system volume; the speaker
button or M turns them off, and Do Not Disturb or Game Mode keeps them quiet.

## Windows window

SUPER+Space > Windows opens a small window with Windows' state and the memory, CPU
cores and disk it uses. Enter opens Windows; Stop, Change Resources, Reinstall and Remove
sit below. Change Resources reviews memory, cores and a grow-only disk before saving and
restarts a running Windows only after confirmation. Walker > Install > Windows VM gains
the same two actions. FreeRDP's shortcuts moved to Ctrl+Shift (G hands every key to
Windows and back, Enter toggles fullscreen, D disconnects) because keyd turns Right Shift
into Left Shift and some keyboards have no Left Alt; FreeRDP needs every listed modifier,
so "either Alt" cannot be set. Its resize, minimize and info shortcuts move to F13-F15 so
Ctrl+Shift+R, M and I stay with Windows apps. FreeRDP reads them only from
`~/.config/freerdp/sdl-freerdp.json` and only with SDL3 names, so opening Windows writes
that file when it is missing or was written by an earlier Eitr (the user's own is kept). Installs made before the launcher existed get it at the next login.

## Windows apps

Single Windows programs (Excel, Word, Character Map and other installed desktop apps) can now
run as ordinary Eitr windows via RDP RemoteApp on the existing `eitr-windows` VM, through
FreeRDP's X11 client. New installs apply the RemoteApp registry keys and turn off automatic
sign-in during unattended setup (`oem/install.bat`); existing
installs get a one-time `Enable Windows Apps.cmd` helper in `~/Windows`
(`File Explorer > This PC > Windows on <computer name>`, `\\tsclient\Windows`).
`eitr-windows apps refresh` scans Start Menu shortcuts and icons inside Windows,
Settings > Windows VM lets you pick which detected apps appear as `Windows · <App>` rows
in `SUPER+Space` (without uninstall actions), and `eitr-windows app <id> [file...]`
translates files inside `~/Windows` to `\\tsclient\Windows\...`, refuses files outside
it, detects desktop vs. RemoteApp session conflicts, and keeps the idle-stop timer active
while RemoteApp windows are open.

## Lockscreen power and wrong-password feedback

Every lockscreen design offers Restart and Shut Down on the lock as well as at login;
on the lock a first click arms the button and a second acts. Clockwork gains Material-style
power tiles. The Eitr design moves to a password card with the account's picture and name
(and the user selector on a multi-account login screen), says when it is checking, shakes
and counts wrong passwords, and shows PAM's reason when too many attempts lock the account.

## Walker follows the Settings app

Walker's Main menu reads Apps, Development, Tools, Quick Actions, Install, Gaming,
Learn, Settings and Power. Its Settings menu uses the Settings app's groups in their
order: Devices (Connections, Input, Language, Streaming, Display, Audio and
Microphone), Desktop (Appearance, Desktop Bar, Windows, Lockscreen and Focus), Apps
& Keys (Default Apps and Keybinds open their Settings pages), Accounts & Security
and System. Plugins moved into Install, and Install > VPN is gone. Tools gathers
Capture, Share, Reminders with Calendar Sources, Fun (Music Visualizer and Rune
Rain) and the one-step capture actions. Development > AI holds Default Assistant
and Assistant Access. Hardware, Weather and AI Usage open from their bar icons only.

## Web app browser profiles

Creating a web app in a terminal offers a browser profile when several exist,
including Productivity recipes. Launchers store only the profile directory and
fall back to normal browser behavior if that profile is removed. Web apps prefer
the supported desktop default browser and also support Vivaldi. If none is
installed, terminal creation and launching offer Chromium installation: Enter
installs through the browser recipe, and Esc skips.

## Task failure help and optional mise

Failed task terminals offer A to ask the default AI assistant using a memory-only,
ANSI-stripped output tail with obvious secret lines hidden. Esc still closes;
cloud assistants send the shared output to their provider. Install > Languages
also offers mise without activating it or replacing existing language managers.

## Realm themes

The official Store offers ten dark realm palettes: Alfheim, Asgard, Helheim,
Jotunheim, Midgard, Muspelheim, Niflheim, Ragnarök, Svartalfheim and Vanaheim.
Each has two to five original wallpapers chosen by the owner, from hand-inked
Norse illustrations to oil, gouache, cel-shaded, ink-wash, graphic and painted
environments, in 4K and ultrawide formats with retained native sources and
reproducible exports. Svartalfheim now starts with the ink cel-shaded Feasting Hall;
Cavern City and Asgard’s Cloud Fortress are retired, and Storm Bridge is Asgard 03.
Theme previews show the default wallpaper above a strip of palette swatches. Approved palette roles
include separate panel surfaces and alerts; dark crimson accents retain readable
text shades.

## Your own wallpapers, themes and lockscreens

Settings > Style > Wallpaper adds a picture from a file or an https address (50 MB at most,
decoded before a copy is kept). Settings > Style > Theme > Create Theme builds a complete
palette from a picture, light or dark, with readable text, applies it and then
lets each main color change live. Settings > Style > Lockscreen > Create Lockscreen puts a
picture, accent and greeting into the Theme Wallpaper or Material design. All
three stay in `~/.local/share/eitr/`, are listed as Yours and can be deleted.
Not yet tried on the owner's live desktop.

## Ollama

Development > AI > Default Assistant offers Ollama, a local, experimental assistant.
Setup downloads `ollama` and the default `qwen3:4b` (Apache-2.0) after confirmation.
The optional Ollama plugin can switch to an installed model or download another
Qwen3 size with progress and cancellation. Only a successful download changes the
selection in `eitr/ai.json`. Switching leaves other downloads intact.
The on-demand user service `eitr-ollama.service` listens on `127.0.0.1` only. Voice
reminders use it with JSON-constrained answers and the same validator; it is never
an assistants-together helper. Delete on the Ollama row confirms with Enter (Esc cancels), then deletes the service, models
and a package setup installed. Not yet tried on real hardware.

## Repeating reminders

Local daily, weekday, weekly, monthly and yearly reminders retain alert offsets,
end by date or count, and skip elapsed occurrences after one missed notification.
Calendar dots include future occurrences; cancellation can skip one or end a series.
Reminder notifications offer 5-minute, 10-minute and 1-hour snoozes plus Dismiss,
in popups and history for up to 24 hours. Snoozes create independent one-off
reminders without shifting a repeating series.
The calendar panel's reminder rows have a trash button with an inline confirmation
(This one or All for a repeating reminder) that runs the same cancel command.

## Calendar subscriptions

Tools > Calendar Sources adds a Google, Outlook or any calendar by its secret iCal
address, without OAuth. The address stays in a private file and never reaches a
command line, notification or log. `eitr-calendars.timer` (enabled with the first
calendar) refreshes at login and every 15 minutes; the calendar panel lists the
events read-only beside reminders, and timed events alert once at their start.
Two-way sync remains planned.

## Organization profiles

Reviewed optional-app exclusions, strict checksum-checked stick profiles, installer
review/countdown, `eitr profile check/apply`, root-owned policies and persistent
update exclusions. The Handbook covers the format and root limitation in every
supported language. Offline and online installs, a refused profile, applying to an
installed machine and System Update passed in a VM (`LINUX-VM-TESTING.md`); the
remaining checks are listed in `PROFILE-VM-TESTING.md` and TODO.md.

## Icons fall back to Breeze

Apps use a small per-user icon theme, `eitr-current`, that inherits the theme's
icons and then Breeze and hicolor. Yaru lacks icons such as play, grid view and
back that KDE-style apps ask for, so their buttons showed empty squares.

## Versions

The package version is `<version>.<UTC commit date>.<time>.g<commit>`, for
example `0.3.0.20261014.041148.gb7c94d8`, so every build of a release sorts
after the previous one and the same commit has the same version in any clone.
The PKGBUILD's `epoch=1` keeps these above the earlier date-only versions.

To start a release, change `version`, `stage` and `codename` in
`distro/release.json` in one commit, rebuild the package and the ISO, upload it
(Downloads below), then tag the commit that updates
`website/src/data/download.json` and adds the release's date to
`website/src/data/release-dates.json` as `v<version>`. That date list feeds
`https://eitr.info/releases.xml`, the RSS feed trackers such as DistroWatch can follow. Until that commit, the site
still offers the previous ISO; CI accepts that on ordinary commits but not on a
release tag.

## Feature plan

Update now offers only System Update and Update Channel. The redundant Advanced
submenu is removed; `eitr update pacman`, `eitr update aur` and `eitr update full`
remain available in a terminal without automatic snapshots.

AWS account discovery excludes credentials-only profiles and config profiles with
custom endpoints, including S3-compatible storage. Remote diagnostic terminals
remain open until Esc, and failed local status commands show unavailable status.

The website presents keyboard-first desktop, development and system workflows
together. Development has a dedicated hub, and the English offline Handbook is
also available as static, linkable web chapters. Included tools, optional installs
and current hardware/remote-service validation remain separate claims.

Audio and microphone controls share one panel. Tailscale and Streaming panels
show local status beside existing remote-access workflows. Shared controls use
compact sizing, hover-only icon backgrounds, centered loading glyphs and pointer
tooltips. Tailscale account actions request administrator authorization.

Cursor is an optional Developer Apps install. Installed entries in the named
Install lists support Delete with confirmation and preserve settings; managed
language bundles show a full terminal warning. The Pacman/Yay package pickers
remain install-only.

Update terminals show the active package check and snapshot stage; an up-to-date
result stays visible for three seconds. Package installations announce their
safety check before the administrator password, and Flatpak preparation is visible.
Noninteractive waiting steps show a spinning rune and flow with Bifröst rainbow text (theme accent without
truecolour support) and translated Norse phrases, then settle
with a check mark; redirected output and terminal opt-outs keep plain progress lines.

The desktop includes cava under Tools > Music Visualizer and on right-click of
the media equalizer. Its four bars follow live system audio through a private cava
process while visible and playing, with a gentle animation fallback. Theme switches
regenerate its colour gradient while keeping
settings outside the colour section. Existing desktops install cava on first use.

Plugins: Main > Plugins > Installed Plugins adds a Git repository whose `eitr-plugin.json`
declares Walker rows (shown under Plugins > Installed Plugins) and optionally a user service.
Installation shows the author, commit and a trust warning before anything runs;
plugins stay per-user, pinned to the approved commit, and System Update shows each
plugin's changes and asks before updating it. `eitr plugin` does the same from a
terminal; `distro/plugins/example/` is a starting point.

Safer plugins: adding one now takes two confirmations that default to No, a plain
safety page before anything is downloaded and the review after it, which lists
warnings such as a background service or binary files. Every plugin row says whose
code it is and that Eitr has not reviewed it. Updates open with a summary (commits,
changed files with line counts, RISK flags for service and manifest changes,
executables, binaries and new authors); `d` shows the full diff, and a rewritten
history is refused. A blocklist shipped in the signed `eitr-desktop` package stops
known-bad plugins (rows hidden, service disabled, one notification with Remove),
organization profiles can turn plugins off or allow listed repositories, symlinks
are refused anywhere in a plugin, and plugin services get `NoNewPrivileges=yes`.
Report a harmful plugin with the Report a plugin issue form.

Plugin manifests now declare schemaVersion 1, with compatibility for existing
manifests. Optional event hooks run after theme and wallpaper changes, successful
System Update and once per desktop session. Reviews list hooks and flag additions
or changes; policy and blocklist checks apply, with detached execution and a
30-second timeout. `distro/PLUGINS.md` documents the stable author contract.

pacman shows colour and the Pac-Man progress bar (`Color` and `ILoveCandy`):
new installs write both, and existing desktops get them once with the next
update; removing them by hand afterwards is kept.

Voice reminders: hold SUPER+SHIFT+D and speak, or use Tools > Reminders > Tell the
assistant…. The default assistant only returns a validated instruction (create,
cancel, list or a numbered question in a terminal); Eitr carries it out, and audio
stays local. Reminders take dates ("tomorrow 15:00", "Friday"), appointments alert
an hour before and at the time, and the bar's calendar marks and lists them.

Background menu indexing skips cloud resource pickers, so opening or searching
Walker does not query those services or flood notifications with their failures.
Notification history coalesces bulk removals before rebuilding its cards.

The translated Secure Boot, factory reset and network backend guides retain
all source commands, paths and numbered steps. Interface terminology checks
keep catalogued Handbook controls aligned with their panel or Walker labels.

Capture, desktop bar and Control Center translations now cover recording paths,
all-display bars and the actual Language picker. Handbook checks retain chapter
sections, commands, product names and the newly documented feature details.
The Apps chapter is translated in full, including gaming, dictation and package
review; Steam, GeForce NOW and RetroArch retain their original names.

The translated Devices and Development Handbook chapters now include the full
monitor arrangement, installer keyboard, Monitoring and cloud account workflows.

Translation review: account setup, recovery notices, installer progress and
capture failures now have reviewed pt_BR, es, de and fr helper messages. The
remaining user-facing snapshot, power, network and update messages are also
translated; shared technical terms and developer diagnostics remain English.

Handbook translations track their English source revision; checks flag source
changes even when the localized catalogs have been regenerated.

Ultrawide artwork uses panoramic expansions or proper crops instead of stretched
edge padding. Moss’s kneeling warrior has corrected hand anatomy.
Catppuccin Latte keeps the owner’s revised wallpaper order. The Dark/Light
carousel now shows resting Hati/Sköll with a glowing full moon/sun on black.

Translations: cloud account setup subtitles and menu search use the session
language; Spanish Install and French Development labels are corrected.

The theme collection contains 25 themes; Graphite, Moonveil and Obsidian have been
removed at the owner’s request. Their generation prompts remain archived in the artwork batches.
Batch 04 replaces the approved Stillwater, Catppuccin Latte, Rose Pine and
Wisteria wallpapers with fresh written-brief illustrations. Wallpapers have 4K
and ultrawide exports. Afterglow and Moss now also have fresh written-brief
Norse artwork in their owner-requested painterly styles. Girl Coffee also has a fresh
written-brief illustration, a 4K background and an updated lockscreen preview.

Agreed on 2026-10-16 and built in 0.6.x: the firewall, Arch news before updates, the boot guard, the `eitr`
command, user hooks, snapshot diffs and home-folder restores, unattended
installs, Game Mode, display settings, reminders, the calculator, laptop fixes
(experimental until early users confirm them), update channels and offline
dictation. Each ships with tests and Handbook updates. Hardware fixes are written
from what each fix solves, not copied; code taken directly from another project
keeps its copyright notice in a NOTICE file.

The **translations** of menus and the Handbook are reviewed and accepted by the
owner for pt_BR, es, de and fr, including commands, links, key names and
consistent forms of address; early users' reports refine the wording.

The **AI agents** feature is implemented: first-use installation for Claude Code,
Codex, Gemini CLI, Grok Build and GitHub Copilot CLI; a machine-local default
assistant and shortcut; supported light/dark theme settings; and opt-in AI help
from crash notifications. Interactive assistants use full access by default; Settings > AI Assistant > Assistant Access restores normal permission prompts. Headless helpers stay read-only.

Translation infrastructure, QML, menus and Handbook catalogs are implemented for
Brazilian Portuguese, Spanish, German and French, with English as source and
fallback. Reviewed helper and installer prompts use one gettext domain.
Unreviewed helper drafts use English; `i18n/pending-helpers.json` lists those
entries explicitly. Complete helper translation review remains open; passing
catalog checks verifies coverage and placeholders, not linguistic approval.

Not planned now: dynamic wallpaper colors, community themes, a separate settings
app, desktop raven tips, browser recoloring, a second compositor.

Assistant sessions use full access by default; Settings > AI Assistant > Assistant Access offers Ask before changes. Headless helpers remain read-only.

## Open work

The current state and the next concrete steps, so anyone (or any AI assistant)
can pick up from the repository alone. Remove items as they ship.

- **Released.** 0.3.0 to 0.7.6 (there is no 0.7.1), each ISO built in the owner's builder VM (outside
  this repository) and passed the automated VM tests below; the packages are
  published in `[eitr]`. `v0.6.4` and later are tagged.
- **History.** On 2026-10-19 the 707 commits up to 0.6.3 were squashed into one, to
  make the repository smaller: the history held 1.14 GB, mostly retired wallpaper
  art and the PNG wallpapers replaced by JPEGs. Tags `v0.3.0`–`v0.6.2` went with it;
  the owner keeps the old history offline. Later that day third-party
  wallpapers, kept only as references, were removed from every commit too.
  On 2026-10-20 the 69 commits since then were squashed into one again before
  0.6.4, and the `v0.6.3` tag went with them. Ordinary commits continue from here.
- **Downloads.** The ISO is public at `https://download.eitr.info/eitr-<version>.iso`
  with its `.sha256` beside it, and `eitr-latest.iso` (and `eitr-latest.iso.sha256`)
  always redirects to the current one, for listings such as DistroWatch (Cloudflare R2 bucket `eitr-downloads`, free tier
  up to 10 GB, no bandwidth charges). The website's button reads
  `website/src/data/download.json`. The bucket holds **one ISO at a time**, so it
  never pays for extra storage. ISO download starts are counted without storing visitor data.
  For each release:
  1. Delete the previous ISO and its `.sha256` from the bucket
     (`aws s3 rm ... --profile eitr-r2` with R2's endpoint; list first, check
     the names, and delete nothing else).
  2. Upload the new ISO and checksum with an S3 multipart upload (the dashboard
     and Wrangler stop near 300 MB).
  3. Download it back through the public address and compare the checksum.
  4. Update `download.json`; `distro/tests/test_website_download.py` fails until
     it names the current release.
  5. Deploy the download counter (`npx wrangler deploy` in
     `website/workers/download-counter`): it bundles `download.json`, so
     `eitr-latest.iso` keeps redirecting to the old file until it is redeployed.

  Between steps 1 and 3 the website's button has no file to serve, so do the
  steps back to back; a short 404 is accepted rather than paying for storage.
  Only if the ISO shrinks to about 4 GB (two of them fit the free 10 GB) may the
  owner choose to upload before deleting instead.
- **Real hardware.** The owner's desktop (Intel, NVIDIA, dual monitor) runs
  Eitr installed from the 0.3.0 ISO and stays current through `[eitr]` with
  System Update; Git Accounts and Cloud accounts were set up through their menus
  there. It is the real-hardware install for each release.
- **Publishing a release.** `distro/repo/release-desktop.py` rebuilds and
  publishes `eitr-desktop` (and `eitr-artwork` when the artwork changed) from the
  pushed HEAD to Cloudflare R2 (`distro/REPOSITORY.md`). It stops while Arch ships
  a newer FreeRDP than `eitr-freerdp-rail`, which links FreeRDP statically and gets
  Arch's security fixes only through a rebuild (`--allow-old-freerdp` overrides).
- **Hardware we do not have (0.7.0).** Windows/BitLocker dual boot is verified
  only in a VM with a fake Windows disk; laptop-only features (battery limit,
  power profiles) and other GPUs need early users' machines.
- **GPL sources.** Each payload build writes the source archives of the AUR and
  local packages it built (`--sources`, `distro/README.md`). The owner keeps
  every release's set offline, outside Cloudflare, for at least three years:
  `NOTICE.md` promises them on request.
- **Release tests.** For every release, after bumping `distro/release.json` and
  publishing: install the previous release's ISO and System Update it to the
  new package, then install the new ISO and run verify, both factory resets and the boot guard
  (`distro/vm-tests/eitr-vm-test`, `distro/LINUX-VM-TESTING.md`). LUKS installs
  need a person to type the passphrase at boot, so they stay a manual test.
- **Smaller packages, if artwork changes become frequent.** Wallpapers ship as
  JPEG, testing takes `eitr-artwork` from stable, and login images are stored
  once (0.6.3). The next step, only if needed: split `eitr-artwork` per theme so
  changing one theme republishes a few MB instead of the whole set.
- **Sponsorship.** GitHub Sponsors is live (`github.com/sponsors/erickbatistaprado`):
  the repository's Sponsor button reads `.github/FUNDING.yml`, and the website
  has a Support section and footer link.
- **Website and email (eitr.info).** The owner owns `eitr.info`. Its DNS, the
  website (a Cloudflare Worker serving the built site, `website/README.md`),
  `reports@eitr.info` for problem reports and `contact@eitr.info` for everything
  else (Cloudflare Email Routing, forwarding to the owner's inbox; the catch-all
  is off) run on Cloudflare's
  free plan; nothing costs money beyond the domain.
- **Publishing checklist.** `PUBLISHING.md` lists what remains: splitting the
  personal overlay from the distro.

## Nearby package mirrors

Maintenance offers Choose Fastest Mirrors with Enter confirmation, a preview of
selected HTTPS servers and restoration of the previous list. Fresh installs try
ranking in the background on up to three boots. Recent mirrors are sorted by
speed, preferring the system timezone's country when known, with the shipped
worldwide servers retained as fallbacks. Read-only `eitr-system mirrors-status`
reports the last successful ranking, current count and fallback/backup flags.

Eitr’s wallpaper collection now starts with Primordial Drop, followed by the
renumbered Runestone, Élivágar and Venom Rootlight, including separate panoramic
compositions. Saved runestone selections follow the rename. Graphite is retired;
its saved selections switch to Eitr’s default through the standard theme command.
