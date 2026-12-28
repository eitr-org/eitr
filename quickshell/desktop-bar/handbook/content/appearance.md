# Themes, wallpapers and style

Settings (**SUPER + ,**) includes Appearance controls; **More themes** opens
the separate Eitr Store catalog window (**SUPER + Alt + S**).

On a top or bottom Drop bar, theme and wallpaper carousels unfold from the time pill into a compact strip, with filters in the header, a row of previews and the selected name underneath. With auto-hide, the pill appears first and retracts after closing. Other layouts, side bars and displays without the bar use the desktop overlay.

## Window layout

Choose **Tiling** (the default, Hyprland dwindle) or **Scrolling** in **Settings > Windows > Window layout** or **Walker > Settings > Desktop > Windows > Window layout**. Scrolling places windows in columns on a moving tape. Choices are saved locally and survive theme changes, config reloads and reboots; selection reloads the compositor configuration without restarting the session.

Scrolling reveals Direction (Right, Left, Down, Up), Default column width (One third, Half, Two thirds, Full), and Focus fit. Center centres the focused column; Fit brings it into view with minimal movement. Follow focus allows the tape to move when focus changes, including clicks. Fullscreen when one column lets a lone column fill the screen; it does not put the application into fullscreen. Defaults are Right, Half, Fit, and both switches on. These options stay saved when returning to Tiling. Walker's Window layout menu offers each of them as a submenu.

Only while Scrolling is selected: **SUPER + ALT + arrows** focuses windows; **SUPER + ALT + SHIFT + Left/Right** swaps columns; **SUPER + ALT + Equal/Minus** cycles column width through one third, half, two thirds and full. Width cycles resize the focused column; Default column width controls new columns. See the generated [keyboard reference](handbook:shortcuts).


## Eitr Store

Open Eitr Store from the app launcher, SUPER + Alt + S, Walker’s Desktop menu or More themes in Settings. It is a separate movable, resizable window in the Settings palette, with the EITR / STORE header. The close button, Escape and the normal close shortcut dismiss it. Closing clears temporary selections and reviews.

You can browse Discover and Installed while update checks run.

Choose Discover or Installed in the sidebar, then Themes, Plugins, Lockscreens or Wallpapers in the tabs. Ctrl+1–4 switches kinds. The last section and kind are remembered on this PC. Updates in the sidebar shows the status of the check. Eitr Store checks all supported kinds before showing the result and reports any failures. On the Updates page, open a row with its chevron to see changes and new permissions. Use Update selected to apply the checked rows. Each plugin update requires its own review. The filter button groups Sort (Name A–Z (default) / Name Z–A / Creation date), Source (All / Official / Community) and kind-specific options: Appearance for themes, and Adds for plugins. Plugin filters require every selected capability: Bar item, Widget, Control Center tile, Panel, Walker rows, Runs a background service or Installs packages. Unknown metadata does not match a selected capability. A dot marks active filters. Escape or the clear button clears search. Up/Down selects a sidebar row; Right or Tab enters the grid; Left from the first column returns. Ctrl+F focuses search. Sort, Source and Appearance use dropdowns. Adds is a checklist. Creation date puts the newest items first, followed by undated items in name order.

Discover and Installed load the selected kind first. Start typing to search across kinds. If a card preview could not load, revisit the card to retry.

Click a Store card, in Discover or Installed, for details, provenance, artwork and its rating; installed items have Apply there. Your own pictures and theme wallpapers are used on click. Select themes or wallpaper packs and choose Review & install; nothing installs before confirmation. Remote artwork loads on demand. Installed cards show update badges; removal always asks for confirmation. Eitr and Eitr Light are locked. Switch away from the current theme or lockscreen before removing it.

Plugins run with your account’s full permissions. Installing or updating always shows the source, pinned commit, author, files, commands, required packages and warnings. Review code and any optional AI advice before confirming. Community plugin commits are pinned by the index. Reviews expire after 15 minutes and are discarded on close. Installed > Add accepts HTTPS or SSH Git addresses for themes and plugins; multiple plugins are reviewed one after another. Installed plugin cards open management, including settings, enable/disable, updates and removal. Unused plugin-installed packages can be removed when offered.

Lockscreens remain official signed packages. Installing and removing require the administrator password. Eitr stays built in; designs used by the session or login cannot be removed. Your own lockscreens remain on disk if their design is removed and return when reinstalled.

Wallpapers lists shipped theme pictures, your own pictures and installed pack cards. Clicking a pack uses its first image; individual images are also available. Community packs are data-only verified JPEG, PNG or WebP images. Installation adds them to your own wallpapers for the existing picker and carousel; removing a pack deletes only its files. Screensavers are not included.

Choose another wallpaper before removing a pack used by a saved wallpaper selection.

Theme repository: `eitr-org/eitr-themes`.

### Store ratings

Open a Store item’s details to see its rating. For installed plugins, use the details
button on the card. The average appears once at least three votes are recorded.
For an installed Store item, choose one to five stars to add or change your
rating, or choose Remove rating. The public average updates periodically.

Voting sends the item, star value and a random voter ID created on the first
vote. The server stores a keyed hash of that ID and the rating. It does not
store raw IP addresses. A separate keyed hash of the IP address and UTC day
enforces daily limits, and those counters expire after two UTC days. This
computer keeps the ID and your own ratings locally. To reset the local voting
identity, delete `$XDG_STATE_HOME/eitr/store-voter-id` (normally
`~/.local/state/eitr/store-voter-id`). Remove any votes you want withdrawn
before resetting. Resetting the ID leaves your previous votes in the totals.

## Choose a theme and wallpaper

Choose your theme and wallpaper in Settings > Appearance > Theme & Wallpaper. For Walker’s Dark/Light theme menus, use **Walker > Settings > Desktop > Appearance > Theme** or **SUPER + Ctrl + Shift + N**. Double-right-click empty desktop space to open the theme carousel. The Sun filters light themes, the Moon dark themes; click the active filter again for all themes. The + opens the separate catalog with the same filter. Ctrl+Tab cycles filters, typing searches, arrows/Tab move and Enter applies. Backspace edits the search, even down to empty; Escape clears it before closing.

**SUPER + Ctrl + N** opens wallpapers, and **SUPER + Shift + N** advances to
the next one. A checkmark marks the active choice in Walker. Theme/wallpaper
changes stay quiet: they do not send success notifications. Ultrawide monitors
(at least twice as wide as tall) show each wallpaper's 21:9 version, so less of
the picture is cut away; other monitors show the 4K 16:9 one.

The Eitr theme has four wallpapers: Aurora Fjord (the default), Dusk Fjord,
Rune Seal and Runestone. Select them through the same wallpaper controls;
the palette stays the same. The fourth wallpaper, Runestone, is live: northern
lights drift slowly behind the rune ring, update more slowly behind ordinary
windows, pause behind fullscreen apps, and remain still on the lockscreen.

Software rendering (for example, a VM without 3D acceleration) uses the selected
still wallpaper; the same fallback applies if the renderer cannot be detected. Graphite has been retired; saved Graphite
selections switch to Eitr and its default wallpaper.

Eitr Light is the light counterpart of Primordial Venom, with pale green surfaces, dark green text, venom yellow-green accents and jade/emerald highlights. Its four still wallpapers are Dusk Fjord (default), The Gates of Yggdrasil, Rune Seal and Primordial Drop, each with a separate panoramic composition. Select it in the Light category; Eitr remains the default. Theme Wallpaper uses the selected still image on the lockscreen.

Eitr and Eitr Light come built in and remain available offline. Install Afterglow, the realm themes and other official themes from Discover. An upgrade keeps any former built-in theme referenced by your saved settings, even offline.

The official Store offers ten dark realm palettes: Alfheim, Asgard, Helheim,
Jotunheim, Midgard, Muspelheim, Niflheim, Ragnarök, Svartalfheim and Vanaheim.
Each realm theme has two to five original wallpapers in varied ink,
gouache, cel-shaded and painted styles, in both aspect ratios. Built-in, official Store and custom theme previews show the default wallpaper above a palette strip.

If Hyprpaper cannot display the selected wallpaper, the bar draws the same still image on each affected screen, including ultrawide variants. Wallpaper and theme choices still apply in Focus mode; the fallback switches without the wallpaper reveal animation.

## Your own wallpapers, themes and lockscreens

Your own pictures, themes and lockscreens stay on this computer, in
`~/.local/share/eitr/` (`wallpapers`, `themes` and `lockscreens`). Eitr never
uploads or shares them, and updates never change them. They appear beside the
shipped ones, marked **Yours**, and only they can be deleted: select one and
press **Delete**, then Enter to confirm or Escape to keep it.

- **Walker > Settings > Desktop > Appearance > Wallpaper > Add My Own Wallpaper** takes a picture file or an https
  address. Downloads stop at 50 MB, and Eitr keeps a copy only after checking
  that the file is a JPEG, PNG or WebP picture. A web page's address works when
  the page offers a main picture; otherwise copy the image's own address. The
  picture is applied right away and appears in the wallpaper list, the carousel
  and SUPER + Shift + N. Deleting the wallpaper in
  use first switches to the theme's first wallpaper. Choose whether your wallpaper appears with all themes or only the current theme.
- **Walker > Settings > Desktop > Appearance > Theme > Create Theme** asks for a picture (the current wallpaper,
  one of yours, the theme's, or another file or https address), light or dark
  (Automatic follows the picture's brightness), and a name. After the review,
  Eitr builds a full palette from the picture, keeping text clearly readable on
  the background, and applies the theme to the bar, terminal, launcher, apps and
  icons. A color list follows: choose Accent, Background, Text or one of the six
  terminal colors, type six hex digits, and the change applies at once; Escape
  finishes. **Ctrl + E** on one of your themes opens the list again. Deleting the
  theme in use first returns to the theme you used before creating it.
- **Walker > Settings > Desktop > Lockscreen > Create Lockscreen** uses the Theme Wallpaper or
  Material design with your picture, an optional accent color and an optional
  greeting under the clock, then shows a preview. Select it like any design.
  The login screen cannot read your home folder: it shows the same design, with
  your picture for Theme Wallpaper and the design's own picture for Material.
  Deleting the lockscreen in use first selects its design.

## Change the bar layout

**Settings > Desktop Bar** selects the layout, position and appearance; see [Desktop Bar](handbook:desktop-bar). **Settings > Windows > Corners** selects Square, Rounded or Extra Rounded. Window gaps and Reduce motion are on the same Windows page. Third-party apps may keep their own internal styling.

<!-- eitr-figure: window-style -->

Window gaps and Corners as **Settings > Windows** shows them, with your current choices checked. Default gaps are 6 px between windows and 12 px at the screen edges.

Use **Settings > Windows > Window gaps** or **Walker > Settings > Desktop > Windows > Window gaps** to choose None, Small, Medium (the default) or Large. The choice is saved locally with Corners and survives theme changes and reloads.

## Change fonts

Choose an installed font in Settings > Appearance > Fonts & Cursor. JetBrainsMono Nerd Font is the default. The choice updates supported desktop apps; some apps keep their own font settings. To remove an installed font family, use Walker > Settings > Desktop > Appearance > Fonts and review the packages it belongs to. The last usable family cannot be deleted.

## Change the pointer

Open Settings > Appearance > Fonts & Cursor. Cursor family chooses Bibata Modern, Breeze or Vanilla DMZ. Cursor colour offers Auto, Dark or Light; Auto follows the theme without changing your family. Cursor size adjusts the pointer size. Explicit colour and size choices survive theme changes. The page previews the selected pointer when its assets are available.

## Choose a lockscreen

**Settings > Lockscreen** sets the design of both the lockscreen and the login
screen. Existing preferences survive theme changes. The eye button on a design's
card previews it full screen without choosing it; Escape closes the preview.

Available designs are Clockwork Neo Orbital, Clockwork Tape, Eitr, Girl Coffee,
Girl Pillow, Material Dark, Material Light, Nothing and Theme Wallpaper, followed
by any lockscreens of your own; previews do not lock the session. A selection of a design
that is no longer shipped moves to Clockwork Tape. Fresh installations start with
Eitr.

Eitr shows the EITR wordmark in your theme's accent inside the boot splash's gold rune ring, which ticks once a second, over a starry sky with the Milky Way, now and then a shooting star, and the desktop's aurora on pure black (on an OLED those pixels stay off). The clock shows hours and minutes in Eitr's own Norse numerals and follows the 12- or 24-hour preference.

Each character you type carves a rune into the password field (always the same runes, in order, so only the length shows); arrows, Home and End move the block cursor, and Backspace or Delete crumble the rune beside it. Successful authentication unlocks immediately. Submitting, a failed login and switching accounts clear the runes instantly without crumbling.

Reduce motion holds everything still and skips the carving and crumbling effects. In a preview, Enter and Escape close it immediately without unlocking anything.

The artwork targets 4K (3840×2160, 16:9). Coffee and Pillow keep their
relaxed anime style with Norse clothing; Material and Clockwork use subtle rune
ornaments. Nothing keeps its existing design. QML and SVG remain scalable.

Compare the nine shipped EITR designs using
`bash quickshell/lockscreen/scripts/gallery.sh`. This does not change the selected
lockscreen; authentication and power actions are disabled in the gallery.
Clockwork uses procedural QML; Coffee, Pillow, Material and Nothing retain the
licensed layouts with new artwork and installed JetBrainsMono Nerd Font. No
bundled fonts or videos are required.

**Theme Wallpaper** uses the selected desktop wallpaper with a clock at the top
left and password controls at the bottom right. Its Walker preview shows the
current wallpaper. It follows later wallpaper changes at the next lock or
preview; Ctrl+P previews the full layout without locking. The login screen cannot
read your home folder, so it shows a copy of the wallpaper that Eitr stores when
you choose this design and again whenever you change wallpaper. If the saved image
is unavailable it uses another current-theme wallpaper or the Eitr default.

On PCs with several accounts, the login screen shows the selected user. Click the left or right half of the user picker, or press Ctrl+Left / Ctrl+Right, to choose another account; Enter still submits the password and Escape keeps its existing behavior. With one account the login layout is unchanged.

With several displays, the login screen appears only on the largest one; the others stay black.

The lockscreen shows the locked session’s real name when available and only accepts that account’s password. Switch user (Ctrl+Alt+U) opens SDDM’s login screen while keeping the original session locked. Back in the locked session, click the password field once before typing. It appears only when several eligible accounts exist and SDDM reports that switching is available.

Every design offers Restart and Shut Down on the lockscreen as well as on the login screen; on the lockscreen the first click only arms the button and a second click acts. Each design shows the account's picture when one is set, and on the login screen with several accounts its user selector switches between them (Ctrl+Left / Ctrl+Right). The Eitr design shows the picture and name at the top of its password card; while the password is checked the field says so, a wrong password shakes the field and counts the attempts, and when too many attempts lock the account it shows the system's reason instead.

Previews and the gallery use three fictional accounts and never authenticate.

Every lock and login design includes an eye button inside the password field to show or hide the typed password (resetting to hidden on submit, failure or account switch), Ctrl+Backspace to delete the previous word and Ctrl+U to clear the field. When more than one keyboard layout is configured, the active layout appears beside the password field; click it or press Ctrl+Alt+Space to switch layouts.

## Technical notes

The Limine boot menu shown at power-on uses the current theme's colours, an
EITR title and a larger font. Fresh installations set this up; after a theme
change the menu follows at the next shutdown, and the default theme's colours
are used if yours cannot be read. Boot entries are never changed, and
`limine.conf` is backed up before each change. The style is skipped while
Secure Boot is enabled, because an enrolled Limine config hash would stop the
system booting after an edit.

## Wallpaper previews and assignments

In Settings > Appearance > Theme & Wallpaper, click an image to preview its still frame on the desktop. Apply saves it; Cancel preview, leaving the page, or closing Settings restores the saved choice. The palette does not change. Walker > Settings > Desktop > Appearance > Wallpaper opens the same desktop carousel at the selected image. Arrows preview; Enter applies; Escape or clicking outside cancels.

Above the carousel's wallpapers, **This theme** and **All themes** switch between the current theme's wallpapers and those of every installed theme (Ctrl+Tab switches too). Each wallpaper's name shows below it (with all themes, also the theme it comes from), and typing searches names and themes; your own images come last. Choosing one changes only the wallpaper; the theme's colours stay.

Wallpaper per display in Settings > Appearance > Theme & Wallpaper (or Walker > Settings > Desktop > Appearance > Wallpaper per display) is off by default: choosing or previewing a wallpaper changes all displays. Turn it on to change only the display you are using when you choose the image. A display without its own choice uses the global wallpaper.

Display assignments and the switch stay on this machine. Turning the switch off immediately restores the global wallpaper everywhere while keeping display choices; turning it back on restores them. Login and display reconnects restore each output independently. Changing a theme clears all display choices, keeps the switch setting and uses the new theme’s wallpaper. Choosing a wallpaper alone keeps display choices. Unavailable image files are removed from saved assignments. Runestone animation resumes after preview ends, and software rendering uses the same selected still image.

Hyprpaper uses the saved per-display choices from its first frame at login. Temporary previews leave that startup cache alone.


Hyprpaper uses the saved per-display choices from its first frame at login. Temporary previews leave that startup cache alone.