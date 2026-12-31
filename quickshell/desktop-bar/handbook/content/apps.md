# Apps and installation

Before installing official packages, the terminal shows that it is checking for pending system updates. This check may take a while before the administrator password is requested. Flatpak installations also announce their preparation stage. If updates are waiting, it explains why: Arch installs apps only on an up-to-date system, and installing now would also upgrade part of the system without a recovery snapshot. Enter runs System Update with its snapshot and then installs; Esc cancels without changing anything.

**SUPER + Space** and Main > Apps open the same app list. Enter launches an app.
Delete is available in Apps and asks for uninstall confirmation. Global search
from **SUPER + F** launches apps but does not expose uninstall actions.
There is no separate pin-based app menu.

Typing in the main menu searches installed apps and actions from all submenus. Typing inside a submenu, such as System or Install, searches that submenu and
everything below it. Keyboard layouts and what lies below a cloud account
(services, resources, logs) are searched only inside their own menu; the cloud
account lists stay in search.

Live menus also search loaded child actions, such
as an action inside an installed plugin or Git account. Typing reuses what the
menu loaded; open a resource picker or Visuals to search choices that need another
provider read. Submenu rows end with **>**; **Shift + Backspace**
returns to the parent.

## Choose default apps

Open Settings > Default apps to choose installed handlers for web links, files, text, images, video, music, mail and PDFs. Its Terminal choice is shared with Appearance > Terminal. Music files open in Decibels unless you choose another player; GNOME Music, if installed, only plays songs from its own library and cannot open a file.

## Install

Press Delete on an installed entry in the named Install lists to uninstall it after confirmation. Web Apps retain their removal action. Packages (Pacman and Yay) use Ctrl+D to remove the highlighted installed package after confirmation. Ctrl+F toggles installed packages only or all packages. Eitr packages stay installed. Required system dependencies are never removed recursively; pacman refuses removals that would break another package.

Managed language bundles show their full removal warning in a terminal before asking for confirmation: Enter continues and Esc cancels. Node removal includes all NVM-managed versions and their global npm tools. Python removal affects uv-managed versions and uv, not system Python. Java removes the current SDKMAN Java and Maven versions; Rust removes only its stable toolchain. Rails and Laravel remove their framework tools while retaining Ruby, PHP and Composer. Projects, settings and credentials are kept, but dependent tools and environments may stop working. Native assistant removal keeps cached versions and settings.

Apps already on the system show **Installed** under their name; choosing one
says so instead of installing it again. This also recognizes tools installed by
their own managers, such as Java from SDKMAN or Node.js from NVM. Packages that
need a runtime, such as DBeaver's Java, bring a small one only when no package
provides it yet.

- **AI CLIs:** optional AI command-line clients.
- **Browsers:** supported browser choices.
- **Databases:** optional tools such as DBeaver, database clients and Valkey
  (the Redis-compatible server Arch ships instead of Redis).
- **Development Languages:** optional language toolchains; Java/Flutter are
  not mandatory desktop dependencies.
- **JavaScript Tools:** optional JavaScript runtimes and tooling.
- **Packages > Pacman** and **Packages > Yay (AUR):** search the official Arch
  packages or the community AUR packages, each labeled with where it comes from
  and whether it is installed. The search is on top, the packages under it and
  the selected package's details below; **Ctrl+B** shows its build file
  (PKGBUILD) instead and back, **Ctrl+O** opens its page in the browser, **Tab**
  selects several and **Enter** installs them. AUR packages are built on this
  computer from their build file, so read it first; they are not official Arch
  packages.

Installation/update/setup terminals show the themed EITR banner. Successful
tasks normally close; failures stay visible. Reports such as Cleanup stay open
so you can read them. Ordinary terminals and About do not show the task banner.

Press **Esc** to close waiting task, account, report and About terminals. Enter remains for answers and confirmations, including acknowledging a recovery key and powering off the installer.

Use `eitr package install NAME` for one official package, `eitr package install --aur NAME` for AUR, or `eitr package remove NAME`. A terminal is required. The themed review shows the package and source: Enter confirms and Esc cancels. For AUR, Ctrl+B reads the build file (q returns) and Ctrl+O opens the build repository. Community AUR packages are not reviewed by Eitr or Arch Linux. Already installed packages exit successfully. Failed tasks stay open until Esc. Plugins can use `kitty --class eitr-menu-terminal -e eitr package install --aur lowfi`.

## Tools

**Calculator** in Apps (or the keyboard's calculator key) opens Eitr's
calculator in the current theme's colors. Type or click: `+ − × ÷`, `^` for
powers, `%` for percent (`200×15%`), `√` and brackets; a number before a
bracket multiplies (`2(3+4)`). Enter shows the result, Backspace removes a
character, Escape clears (twice closes) and Ctrl+C or **Copy** copies the result.
It works out the expression itself rather than running it as code.

**Offline dictation** is speech-to-text that never leaves the computer. Hold
**SUPER + D**, speak, and release: the words are
typed where the cursor is, in the language you spoke. You can also tap **SUPER + D**, speak, and tap it again. While it listens, the red
dot just left of the clock becomes a small waveform that moves with your voice, so
you can see it hears you; after release it pulses until the words are typed.

The first use downloads the
speech model once (148 MB, checked against its published checksum) to
`~/.local/share/eitr/whisper/`; after that it works offline. Transcribing takes a
moment after release, longer on older processors. Recording stops when D is released, even if SUPER was released first, or after 120 seconds; the words are then transcribed as usual.

**Main > Tools > Reminders > New Reminder** asks when (a delay such as `10m` or `1h30m`, or a
time of day such as `18:30`) and what about, then shows a notification at that
time with snooze and dismiss buttons. **Upcoming Reminders** lists the waiting
ones; pick one to cancel it. Reminders survive a restart, and any that came due
while the computer was off appear at the next login. From a terminal:
`eitr remind 25m Take the tea out`, and `eitr remind` alone lists them.

## Games

Open **Games** with SUPER+Space or choose a game from **Main > Games**. Each game shows its rules on first use. Choose **How to play** to see them again. Esc closes the card, returns to the grid, then closes the window. Games, results and best times stay on this computer. Select an in-progress game to resume it. Snake and Falling blocks return paused. The sidebar shows status, setup and actions. Confirm with Enter before replacing a game or cancel with Esc. Moves, cards, dice and results make short sounds at the system volume. The speaker button or M turns them off, and they stay quiet during Do Not Disturb and Game Mode.

<!-- game-rules -->

## Gaming

Main > Gaming lists **GeForce NOW**, **RetroArch** and **Steam**. Choosing one
opens it when it is installed, and installs it otherwise. RetroArch comes from
Arch's official packages with cores for the classic consoles: NES, SNES, Game
Boy and Game Boy Advance, Mega Drive/Genesis, PlayStation, Nintendo 64, Nintendo
DS, PSP and Dreamcast. Add your own games and, where a console needs one, its
BIOS files; Eitr ships neither. GeForce NOW installs from Flatpak.

**Quick Actions > Game Mode** gets the desktop out of the way while you play: window
animations, blur and shadows turn off, notification popups wait (do not
disturb), and the power profile switches to performance where the computer has
one. Turning it off restores exactly what it changed. Steam installs with
**GameMode** and **MangoHud**: add `gamemoderun mangohud %command%` to a game's
launch options in Steam to boost the CPU during play and show the FPS overlay.

LocalSend's packaged app includes its runtime requirements: you do not need
the Flutter SDK just to run it. Developer tools remain optional.

Use [Updates & Cleanup](handbook:maintenance) for upgrading; installing one
package is not the same as the snapshot-protected System Update workflow.

Main > Tools > Fun holds Music Visualizer and Rune Rain.

**Music Visualizer** opens cava in theme colours. Right-click the equalizer or Drop’s music note, then choose **Music Visualizer**. Press **q** or **Esc** to close it. If cava is missing, Eitr installs it first.

**Rune Rain** fills the screen with Elder Futhark runes falling in the theme's colours, now and then spelling ᛖᛁᛏᚱ. Any key closes it. In a terminal, `eitr matrix` runs it in place; `--speed slow|normal|fast` and `--seconds N` change its pace and length.

When a connected monitor reports HDR support, Eitr defaults Steam Proton games to Wayland and HDR with `PROTON_ENABLE_WAYLAND=1`, `PROTON_ENABLE_HDR=1` and `DXVK_HDR=1`. Machines without an HDR monitor keep their existing defaults. Hardware detection refreshes the generated display configuration when displays are listed or changed, and before that configuration loads at login or reload.

Start a new desktop session and restart Steam to inherit changed defaults; an already running Steam process keeps its environment. Enable HDR in the game itself; fullscreen games can switch the monitor automatically even with desktop HDR off. A few games lose the Steam overlay in Wayland mode. To opt out for one game, set its Steam launch options to `PROTON_ENABLE_WAYLAND=0 %command%`.

To calibrate a game, set its maximum or peak brightness to your monitor's HDR peak from its specifications (a DisplayHDR 400 monitor peaks around 400 nits), then adjust paper white or overall brightness to taste. If highlights lose detail, lower the peak; if the image looks dull, raise paper white.

Browsers use HDR only when desktop HDR is on for their monitor; they never switch it on automatically. Fullscreen HDR games still switch automatically when desktop HDR is off. Browser HDR playback also depends on browser support and settings.

## Voice reminders

Hold **SUPER + Shift + D**, speak and release, or open Main > Tools > Reminders > Tell the assistant… to type. Eitr transcribes locally using the same offline model as dictation, then asks your Development > AI > Default Assistant to interpret the request. Only the transcript and reminder context go to that assistant's provider; audio stays local and is deleted after transcription.

The assistant runs headless through Eitr's read-only path; Eitr validates its JSON and executes reminder actions itself, without giving the assistant tools to change anything. With Ollama (Development > AI > Default Assistant), the transcript never leaves this PC.

Say “Remind me tomorrow at 15:00 to call” or “Dentist on October 30 at 15:00, alert 30 minutes before”. Appointments alert one hour before by default (or your chosen lead) and at the event; plain reminders alert at their time. A date without a time opens the clock, with any assistant. Other missing details or ambiguity open a terminal with full numbered choices. Type a number or your own answer, or dictate it with SUPER + D; Esc cancels. A notification reports the result. Ask to list or cancel reminders as well.

New Reminder also accepts `tomorrow 15:00`, weekday names, `2026-10-30 09:00`, `Oct 30 15:00`, `9am`, `in 5 minutes` and `every 29th`. Quote multiword dates in the CLI. Each alert has its own timer; cancelling removes all alerts. Missed alerts appear at the next login. A date without a time, typed or spoken, opens a small clock: type a 24-hour time in the HH:MM field; Backspace removes the last digit and arrow keys adjust hours or minutes; Enter sets the time and Esc cancels.

Reminder alerts play a short sound, except during Do Not Disturb. The calendar marks event days; click a day to see its reminder times and titles, updated immediately. Each listed reminder has a trash button: click it twice to delete a one-time reminder, or choose This one (only the next occurrence) or All for a repeating one.

Escape, a click elsewhere or a few seconds without input keeps the reminder.

Repeating reminders accept `every day 08:00`, `every Monday 09:30`, `weekdays 07:00`, `every Monday and Thursday 09:30`, `every week`, `every month on the 15th` and `every year` (with a time). Quote the whole phrase in `eitr remind "every day 08:00" Stretch`. The assistant also supports intervals and an end date or occurrence count. Monthly dates such as the 31st and yearly February 29 fall back to the month’s last day. Local wall-clock time and relative alerts are preserved.

Only the next occurrence has timers; after downtime, one missed occurrence is shown and elapsed occurrences are skipped, counting toward the limit. Upcoming Reminders shows the next time and rule. Choose This occurrence or All future occurrences to cancel; the CLI uses `eitr remind cancel ID occurrence` or `eitr remind cancel ID series`. The calendar marks occurrence days with dots and repeating entries with ↻, keeping its height fixed.

Reminder notifications, including missed alerts, offer **Snooze 5 min**, **Snooze 10 min**, **Snooze 1 hour** and **Dismiss** in the popup and notification history. Snoozing schedules a separate one-time reminder with the same text from the time you click; repeating reminders keep their schedule. Dismiss closes the alert. Actions remain available for up to 24 hours, then the notification expires.

**Main > Tools > Reminders > Calendar Sources > Add Calendar…** shows a Google, Outlook or other iCal calendar in the calendar panel, read-only and without signing in. Choose the provider: Google and Outlook open their settings in the browser. In Google, copy Settings for my calendars > Integrate calendar > Secret address in iCal format; in Outlook, publish a calendar under Settings > Calendar > Shared calendars and copy its ICS link.

Paste the address (`https://` or `webcal://`), then name the calendar. Anyone with that address can read the calendar, so Eitr keeps it in a private file and never shows it in menus, notifications or logs; reset the secret address at the provider if it leaks. Calendars refresh at login, every 15 minutes and when you open the calendar panel (at most once a minute).

Events from the last week to the next 60 days appear beside reminders with the calendar's name and no trash button: change them in Google or Outlook. Timed events alert at their start with the reminder sound; all-day events do not alert. Daily, weekly, monthly (a day number or a weekday such as the last Friday) and yearly repeats are shown; rarer rules show only their first event.

In the Calendar Sources menu, Enter on a calendar refreshes it now and Delete removes it after you confirm. Two-way sync (creating or editing provider events) is not supported. The terminal stays open while you copy the link in your browser; Enter on the review adds it and Esc cancels.

## Clock

Open Clock from Apps (**SUPER + Space**), Walker (Main > Tools > Clock), Control Center > Tools > Open Clock, or by clicking a running timer ring beside the desktop clock. It is a small chronograph: one turn of the dial is an hour, and the switch at the bottom changes between Timers, Stopwatch, Focus and Alarms. Escape closes it (or first leaves a new timer being set), and it remembers your last page during the session. State is saved atomically in `$XDG_STATE_HOME/eitr/clock.json` so timers, the stopwatch and focus sessions survive bar restarts; timers that expire while the bar is closed appear as ended and notify once on launch.

- **Timers:** Drag the hand round the dial to set a length (each extra turn adds an hour), or scroll on the dial, use the arrow keys (a minute) and Page Up/Down (ten minutes), or press 1, 5, 10 or 25 min; add an optional name and press Start or Enter. Each timer is then a ring on the dial, ordered by time left; click one in the list to show it in the centre with pause/resume, restart and remove. **New timer** sets another. Finished timers chime once (unless Do Not Disturb is on) and post a critical notification with a **Restart** button.
- **Stopwatch:** Start, pause, resume, lap and reset with tenths accuracy. The hand sweeps once a minute and each lap leaves a dot on the dial's edge; laps list newest first with each lap's difference from the previous one.
- **Focus:** Run alternating work and break intervals with a round counter, pause/resume, break skipping and transition notifications. The focus time and the break are arcs on the dial, and the hand shows where the session is. Focus and break durations follow Settings > Focus.

- **Alarms:** Add an alarm with a time, name and sound. Choose repeat days or leave them clear for a one-time alarm, which switches off when it fires. Saving an alarm switches it on, and the list switch turns it on or off. When deleting, press Enter to confirm or Esc to cancel. The sound plays even in Do Not Disturb, Focus and while the session is locked. The full-screen controls appear on every display once the session is unlocked. Press Enter or Esc to stop, or Space or S to snooze for ten minutes. After ten minutes of ringing, Clock stops the sound and leaves a Missed alarm notification. A suspended PC does not wake for an alarm.

## Plugins

A plugin is a Git repository containing scripts, Walker rows, optional visual pieces (tiles, panels, desktop widgets and bar items) and optionally one user service; one repository can hold several plugins. A plugin runs as you, with your account’s full permissions: it can read your files, SSH keys and browser data, send them anywhere and keep itself running.

Eitr has not reviewed its code; the code belongs to its author, not to Eitr, and every plugin row says so, for example Plugin by Ada · not reviewed by Eitr. Only add plugins from people and repositories you trust.

Plugins may declare `packages`: up to 32 unique plain package names from enabled official Arch repositories or `[eitr]`, never AUR, URLs or local files. The review lists packages already installed and those missing; unknown packages refuse installation. After approval, Eitr requests the administrator password through the system polkit dialog and installs only missing packages. Updates adding packages require review too. Removal offers optional cleanup of the packages installed for the plugin and the dependencies they pulled in, listed in full first and only while nothing else requires or optionally uses them; packages installed explicitly or needed by another plugin are kept.

Main > Install > Plugins > Add Plugins asks for an HTTPS Git URL, or an SSH one such as `git@github.com:you/plugin.git` for a private repository (it uses your SSH keys through the agent). Adding takes two confirmations, and both default to No. First, before anything is downloaded, a safety page explains these risks; press Enter to download the plugin for review.

Then the review starts with the trust warning and any warnings (a background service that starts at every login, binary files), followed by the manifest author, repository, exact commit, Git author and date, version, the number of executable files and the rows. Press Enter to install; Esc cancels at either step.

Nothing from the plugin runs before approval. `eitr plugin add URL` asks the same two questions (Enter continues, Esc cancels) and refuses to run without a terminal. Main > Install > Plugins > Installed Plugins lists installed plugin folders; each installed plugin has a folder for its actions, visuals, removal and available updates.

In the install review, press A to ask your default assistant to check a temporary copy of the repository as text, without tools. Ollama and Claude can check plugins; an unsupported default is named in the review. Claude sends the text to its provider; Ollama keeps it on this PC.

Scroll the report with PgUp/PgDn. AI can miss things: this is advice, not approval, and the full-permissions warning still applies. Enter installs and Esc cancels, including while the check runs. Errors, empty answers and a 180-second timeout leave the normal review available. Nothing is installed automatically. The catalog also supports data-only Git theme packages.

The Eitr Store catalog also installs and updates plugins without opening a
terminal. Official and Community cards open details with pictures, videos and
component information; Install opens the native commit review. Installed > Add
from a Git address accepts HTTPS or SSH. Review includes files, commands, QML
source, author and update changes, with optional text-only AI advice.

Enter
confirms and Escape cancels. The staged candidate is checked against its exact
reviewed commit; Community uses the index's pin. Tokens expire after 15 minutes
and closing the catalog discards them. Videos start muted and stop on dismissal.

The card at the bottom of the Eitr Store sidebar shows when the Store is checking, how many updates it found, or when it last checked. Open it to see available updates across kinds. All rows start selected. Expand a row to see version changes, recent commits and any new plugin permissions, packages, services or hooks. Choose **Update selected** for the checked rows or “Update” for one item. Each plugin opens its own commit review before installation. Use Up and Down to move between rows, Space to toggle selection and Right or Enter to expand. Back or Escape returns to the previous Store view.

System Update only checks for new plugin commits, even when system packages are current, and prints a count and where to update. It never reviews or updates plugins; network errors are silently ignored. Run **Update Plugins** from **Control Center > Plugins** (next to Add Plugins) or **Plugins > Update Plugins**, or use `eitr plugin update`.

The Update Plugins button and row appear only when the last check found an update. A small ↑ mark in the plugin row and “Update available” in its details reflect the last check for its approved commit. The separate action keeps the existing per-plugin diffs, risk flags and confirmations.

Each update starts with a summary: old and new commit, commit subjects, changed files with added and removed lines, and RISK flags for a background service that was added, changed or removed, any manifest change, new or changed executable files, binary files, and commits by another author than the approved commit’s.

Press `d` to read the full diff in a pager (`delta` when it is installed, otherwise `less -R`), Enter to update, or Esc to keep the current version. When the history was rewritten, so the approved commit is not part of the new one, Eitr does not update automatically and says why; remove the plugin and add it again if you still trust it.

Non-interactive updates skip plugins. Plugins > Installed Plugins > the plugin offers Update and Remove; removal asks for confirmation and removes its files, rows and service. When the plugin saved data in `~/.local/share/eitr/plugin-data/<id>/` (such as downloaded models), removal shows its size and asks whether to delete it too; Esc, or leaving the Store's switch off, keeps it for a later reinstall. The same flows are available through `eitr plugin list`, `eitr plugin add URL`, `eitr plugin update [ID]` and `eitr plugin remove ID`.

Eitr ships a plugin blocklist inside the signed `eitr-desktop` package, so pacman’s package signature protects it. Each entry names a repository, a commit or a plugin id, with a reason. Adding or updating a blocked plugin is refused. An installed plugin that becomes blocked stops: its rows leave Plugins > Installed Plugins, it cannot be launched, its service is stopped and disabled, and one notification names it and the reason, with a Remove button.

Plugins > Installed Plugins marks it as blocked, and selecting it removes it. Its files are never deleted automatically. To report a harmful plugin, open `https://github.com/eitr-org/eitr/issues/new?template=malicious-plugin.yml`; never paste passwords, tokens or keys into the report. An organization profile can also turn plugins off or allow only listed repositories (see Organization profiles).

Plugins live only in `$XDG_DATA_HOME/eitr/plugins/<id>/` (default `~/.local/share/eitr/plugins/`); approvals are in `$XDG_STATE_HOME/eitr/plugins.json`. Services use `$XDG_CONFIG_HOME/systemd/user/eitr-plugin-<id>.service` with `NoNewPrivileges=yes`, so they cannot gain privileges through programs such as sudo. Never use sudo. Updates validate a separate candidate and retain the previous approved commit on refusal or failure. A plugin can modify your files while running; removing it cannot undo those changes.

### Manifest reference

Version 1: The repository root contains `eitr-plugin.json`. Only these keys are accepted: `id` (lowercase letters/digits separated by single hyphens), `name`, `description` (up to 72 characters), `author`, `version`, `rows` (1–20; 0–20 when it declares `ui`), and optional `service`, `schemaVersion`, `packages` and `hooks`. Each row requires `title`, `description` (both up to 72 characters) and `run`; optional keys are `icon` and `arguments` (an array of fixed strings).

A service accepts only `run` and optional `arguments`. Commands use argv, never shell strings. `run` must name an executable inside the repository: absolute paths and `..` are refused, and so is a symlink anywhere in the plugin. Unknown or duplicate JSON keys are refused. Submodules are not initialized.

The tiny example in `distro/plugins/example/` contains a manifest and `notify.sh`, one notification action, a theme hook and no service. Copy it into your own Git repository, commit it and publish an HTTPS Git URL to try the complete installation flow. The example is shipped as documentation; it is not installed automatically. For desktop widgets and visual plugins, the official collection at `https://github.com/eitr-org/eitr-plugins` holds Visualizer, Notes, and Hardware.

Declare `schemaVersion: 1` for script-only manifests or `schemaVersion: 2` for the optional `ui` section below. Older manifests without a version still work as v1, with a reminder in review; versions above 2 need a newer Eitr. The author guide `distro/PLUGINS.md` (packaged as `PLUGINS.md`) defines the stable version 1 contract.

Plugins can declare `theme-changed`, `wallpaper-changed`, `after-update` and `login` hooks. System Update waits for its hooks before releasing the bar reload. The other events run their hooks in the background, with login once per desktop session. Each hook has a 30-second timeout. Failures are logged in `$XDG_STATE_HOME/eitr/plugin-hooks.log` and never fail the action. Review lists hooks; added or changed hooks raise update RISK flags. Blocklist and organization policy apply to hooks too.

### Visual plugins

Schema version 2 can add tiles to **Control Center > General > Plugins** and
panels opened from those tiles. They may follow Eitr’s colors, fonts and corners;
bar items go on the bar when the plugin is installed, and widgets appear after you add them. Review lists every QML file and its full source before
installation. Updates show a scrollable diff and the candidate QML before
approval; QML changes raise RISK flags. QML is not a sandbox: it runs inside the
bar with your full permissions. Trust the author; a loop or native crash cannot
be isolated by the loader.

After a plugin is installed, updated or removed, the bar reloads automatically
when idle. It waits for you to close the Store.

A component load error shows an inline error instead of its content and is
logged in `$XDG_STATE_HOME/eitr/plugin-ui.log`. After three load or reported
errors, that plugin's visual components are disabled, including across updates. Choose **Re-enable** in Control Center > Plugins, or run `eitr plugin enable-ui ID`. Before
the threshold, close and reopen General to retry.

Rows, hooks and services are
independent. Plugins appear after the existing General sections. Panels replace
the tiles with a title and back chevron; Back or Escape returns to tiles before
another Escape closes Control Center. Tall panels scroll inside the subview. The schema v2
example has a Hello tile and status panel.

Schema v1 plugins remain supported
unchanged. Authoring details and the narrow style/data API are in
`distro/PLUGINS.md`; the API is a supported interface, not a security boundary.

### Plugins manager and widget options

**Control Center > Plugins** lists every installed plugin with its icon, author, version, description and enabled status. Expand Preview for its screenshot. Enable/Disable preserves placements and stops or restores services, Walker rows, hooks and visuals; the CLI is `eitr plugin enable ID` or `eitr plugin disable ID`. Add Plugins, Update and Remove open the reviewed terminal flows; removal asks for confirmation. General keeps only plugin tiles. Visual failures have an independent Re-enable action.

Add a widget to a display as often as you like: each copy keeps its own display, position, size, rotation and settings. With several displays, Add asks which one, listing the focused display first. Remove hides a bar item, and updates keep it hidden. Edit position temporarily raises the copy above windows: drag its title or resize grip, then Done or Escape. Motion is continuous; release snaps to the desktop gap and saves. Each copy's card in the Plugins page and its right-click menu (on a behind-window widget, or any widget in edit mode) offer the same settings: Edit position, Duplicate (a new copy at the display's top left), size steps (90% / 110%, preserving aspect and centre within screen limits), Full width, Rotation (a slider that snaps to quarter turns within 3°, 45° turns and Reset), Display (moving keeps size and settings), Panel/Transparent background, Show above windows, plugin options and Remove from desktop.

Full width fits the largest size with the same aspect ratio. Above-window widgets are click-through; use their options in the Plugins page. Edit widgets in that page or Walker Visuals toggles all widgets interactive until Done or Escape (`plugin-widgets edit` / `done` IPC). Missing monitors keep their saved placements.

Transparent backgrounds have no host color, border or blur; edit handles remain visible. New schema v2 plugins require a square PNG/SVG icon (up to 512 KiB, PNG 64–1024 px); optional previews are PNG/JPEG up to 2 MiB and 3840 px per axis, and homepage is HTTPS. Existing iconless plugins use a generic icon and a review note. The author API adds `api.setMenu([{id, text, checked, group}])` and `api.menuTriggered(id)` for options such as Wave/Bars. See `distro/PLUGINS.md` for validation and API details.

A schema v2 plugin can request `audio-spectrum`. Review says it reads system
audio levels only: no audio is recorded or sent, and the host never captures the
microphone. Adding this capability raises a RISK flag. All visible consumers
share one playback spectrum provider; plugins request 8–128 bars and up to
60 frames per second.

A schema v2 plugin can also request `hardware` to read CPU, GPU, RAM, root
storage and network metrics from Eitr's existing broker only while visible,
raising a RISK flag during installation review. Placed desktop widgets can save
per-instance state (such as note colors and text in Notes or Compact/Detailed
layout in Hardware, removed when that copy is unplaced) and opt into on-demand
keyboard focus on click, releasing it on Escape or clicking outside.

It stops when no consumer is visible. A declared
`dataStream` command delivers live text lines while its component is visible,
limited to 60 lines per second and 4096 bytes per line. Review lists it and
changes raise RISK flags. Hidden components stop their streams and child
process groups; failures retry with backoff.

Authoring details are in
`distro/PLUGINS.md`.

Plugin authors choose their own colors, images, shaders and animation. Theme helpers (`api.palette`, color0–15 and named roles, fonts, sizes, radius and `themeChanged`) are optional. Widgets and panels default to `surface: "none"`; `"panel"` opts into Eitr’s background. Explicit saved widget backgrounds override declarations; otherwise the declaration applies. Control Center keeps its outer page frame, without adding decoration inside the plugin canvas.

Panels keep a navigation header unless `header: false`; Back/Escape still work. Tiles default to `look: "eitr"`; `"custom"` draws the whole fixed slot, with only host activation and a focus ring. Bar slots add no hover fill or tint. Relative QML images resolve in the plugin directory. Bounds, centred clock, reviews, capabilities and failure handling remain unchanged.

The example demonstrates both tile styles.

## Keybinds and window rules

Settings > Keybinds changes keyboard shortcuts. Search by action or key, choose Edit,
and press a combination. Escape cancels; Backspace asks before disabling. A clash offers
Swap or Cancel. Changed rows show the default and Reset; Reset all restores all defaults.
SUPER + M (lock) and D / SUPER + D / SUPER + SHIFT + D (dictation release) are reserved. Mouse shortcuts stay unchanged.
Learn > Shortcuts shows effective keys; the Handbook tables show defaults.

Settings > Window Rules adds rules for open windows or installed apps with a known class.
The app picker shows desktop-entry icons, with a generic window icon as fallback. App classes appear below names only when they differ.
Choose an app, then floating, workspace (1–10, `name:NAME` or `special:NAME`), size
(two positive pixel values or percentages up to 100%) and opacity (0.2–1.0). Class and
optional title match exactly. Edit changes a rule; Remove asks for confirmation.
Personal rules follow Eitr rules. Reopen an app to check initial placement.

Choices stay on this PC in `~/.config/eitr/keybinds.json` and `window-rules.json`
(or `$XDG_CONFIG_HOME/eitr`). Helpers generate `hypr/keybinds.lua` and
`hypr/window-rules.lua` and reload Hyprland after each change. Updates preserve them.
Missing or broken Lua projections use defaults. Removing all changes removes the projection.

## Windows on Eitr

Eitr can run a local Windows virtual machine inside a `dockur/windows` QEMU/KVM container and display the full Windows desktop in a FreeRDP 3 window with dynamic resolution, clipboard sharing, sound and a shared folder (`~/Windows` — **File Explorer > This PC > Windows on &lt;computer name&gt;**, `\\tsclient\Windows`). Windows can open, change and delete everything in that folder, so setup shows it in the review with how many items it already holds, and refuses a `~/Windows` that is a link.

Start setup from **Walker > Install > Windows VM > Set Up Windows** or run `eitr-windows install`. After checking your PC, the wizard downloads Windows from Microsoft (several GB) and installs it in the background (usually 20–40 minutes). When setup finishes, the installation opens in your browser. To watch it again later, choose **Watch Installation** in the Windows window or in **Settings > Windows VM**, which also show its progress, or run `eitr-windows watch`; `eitr-windows status` prints it in a terminal. Windows appears in `SUPER+Space` when installation starts, and opening it before installation finishes shows the installation instead. **Remove Windows** removes the entry.

Choose Windows in `SUPER+Space` to open the Windows window. It shows whether Windows is running and the memory, CPU cores and disk it uses. Enter opens Windows, S stops it and Esc closes the window. **Change Resources** (R, or `eitr-windows resources`) changes memory, cores and disk with a review first; the disk can only grow, and afterwards you extend drive `C:` in Windows Disk Management. A running Windows restarts only after you confirm. **Reinstall Windows** (`eitr-windows reinstall`) removes Windows with the same warnings as Remove and then starts setup again. Walker > Install > Windows VM offers the same actions.

- While Windows has focus, Eitr shortcuts keep working. In FreeRDP’s SDL client, `Ctrl+Shift+G` hands every key to Windows, SUPER included, and gives them back to Eitr when pressed again; `Ctrl+Shift+Enter` toggles fullscreen and `Ctrl+Shift+D` disconnects.
- New installs use Eitr’s time zone when recognized. For existing installs or unknown zones, open Windows Settings > Time & language > Date & time, turn off automatic time zone selection and choose your time zone.
- FreeRDP logs to `$XDG_STATE_HOME/eitr/windows-rdp.log` (default `~/.local/state/eitr/windows-rdp.log`).

### Windows apps

Single Windows programs (such as Microsoft Excel, Word or Character Map) can run as their own windows on the Eitr desktop through RDP RemoteApp on the same VM, sharing clipboard, sound, dynamic resolution and `~/Windows`.

- **Enabling:** new installs enable RemoteApp automatically during setup. For an existing install, open **Settings > Windows VM** and choose **Enable Windows apps** (or run `eitr-windows apps enable`), then open **File Explorer > This PC > Windows on &lt;computer name&gt;**, double-click `Enable Windows Apps.cmd` and accept the Administrator prompt. Save your work first. The script disables automatic sign-in and signs you out 15 seconds after enabling RemoteApp. Apps open only when no one is signed in to the Windows desktop.
- If an app connects but no window appears, sign out of the Windows desktop (Start > account > Sign out) and try again.
- Store apps such as the new Notepad appear greyed out in individual windows. Classic desktop programs such as Character Map, PowerShell ISE and Edge work.
- Windows apps share one connection. Opening another app leaves existing windows in place.
- **Discovering and showing apps:** while Windows is running, choose **Refresh apps** in **Settings > Windows VM** (or run `eitr-windows apps refresh`) to scan installed programs and extract icons. Flip each app’s switch to add or remove a `Windows · <App>` entry in `SUPER+Space`. Hiding an app or removing Windows removes its launcher entries; uninstall actions are not offered for Windows app rows.
- **Launching and opening files:** launching a Windows app starts the VM if needed and opens it directly (`eitr-windows app <id> [file...]`). Linux files inside `~/Windows` map to `\\tsclient\Windows\...`; files outside `~/Windows` are refused rather than copied behind your back. Active RemoteApp windows keep the idle-stop timer from shutting Windows down.
- **Desktop vs. app sessions:** several Windows apps can run together in one RemoteApp session, while the full Windows desktop and RemoteApp sessions conflict for the same account. Close one before opening the other, or pass `--close-desktop` / `--close-apps`.

### Requirements and Docker access

- **Virtualization:** hardware virtualization (`/dev/kvm`, Intel VT-x or AMD-V/SVM) must be enabled in firmware. Setup refuses to continue when `/dev/kvm` is missing or unreadable.
- **Disk space:** 64 GB for Windows plus a 10 GB free reserve (at least 74 GB free in `~/.local/share/eitr/windows/`).
- **Docker:** Eitr ships `docker` and `docker-compose` but leaves `docker.service` off by default because `docker` group membership is root-equivalent. Before running Windows setup, either set up rootless Docker (`dockerd-rootless-setuptool.sh install`) or enable `docker.service` and add your user to the `docker` group, then log out and back in.
- **Display client:** FreeRDP 3 (`freerdp`) is included in Eitr's desktop packages. Individual Windows apps prefer the X11 client from `eitr-freerdp-rail` and fall back to `xfreerdp3` from `freerdp`. Drag a window border to resize it. Maximizing leaves room for the desktop bar on the monitor focused when you launch the app. Main windows tile like other apps, while dialogs and popups float.

### Licence, RAM use and idle shutdown

- **Editions and licence:** Setup defaults to Windows 11 Pro, not activated (runs without a time limit, with a watermark and locked personalization until you buy and enter a key); Windows 10 Pro is also offered, marked as out of support since October 2025. Using Windows requires a valid licence under Microsoft's terms; Eitr does not supply or bypass one. Microsoft Office and other commercial apps require their own activation.
- **Memory:** a Windows VM holds several GB of RAM while running. Setup defaults to 6 GB and caps both RAM and CPU cores at half of your machine; computers with less than 16 GB of RAM receive a warning during setup.
- **Automatic idle stop:** `eitr-windows-idle.timer` checks every two minutes and stops the container after 15 minutes with no active RDP session so an unused VM does not hold memory.
- **Local bindings and removal:** RDP (`3389`) listens on `127.0.0.1` only, and so does the web viewer (`8006`), which is published only from the start of installation until Windows next stops. Credentials and compose files are stored locally with `0600` permissions and never placed in long-lived process arguments. Removing Windows (`eitr-windows remove`) requires two warnings and a typed confirmation; it deletes the container and `~/.local/share/eitr/windows/` while keeping `~/Windows`.

### Limits

Windows runs with virtual graphics and no GPU passthrough. It is intended for desktop and office software, not 3D games that require hardware GPU acceleration or programs that rely on kernel-level anti-cheat.
