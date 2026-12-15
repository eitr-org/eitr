# Eitr Store

The Store is a dedicated Quickshell window and application launcher entry.
`eitr-shell desktop-bar ipc call -- store show [kind] [tab]` opens it; omitted
arguments keep the selected view. The launcher supplies empty strings for omitted
arguments to the typed Quickshell handler. Raw Quickshell callers pass both strings. The second argument selects `installed`, `discover` or `updates`; kind names and argument order remain compatible.
The `catalog` IPC target remains an alias for existing shortcuts and callers.
Machine-local catalog caches and review paths retain their names.

`distro/store-kinds.json` is the single kind registry. It owns the ID, translated
label, rune, icon, Installed/Discover descriptions, sources, backend ID and
filter groups (ID, label, multiple, options with dotted metadata paths and optional boolean comparisons) and capabilities: use on click, removal, updates and administrator authentication.
`python3 tools/store-kinds.py` projects it to `StoreKinds.js`; `--check` checks
synchronization. Translation extraction reads the same registry.

Discover and Installed are sidebar sections, with registry-ordered kind tabs.
The pinned sidebar footer shows the update check status and opens Updates.
The page lists pending items across kinds with selection controls, expandable
details and individual or batch updates. Back and Escape return to the previous
view. Discover and Installed remain available during update checks.
A grid with no listing yet shows Loading… and displays its empty message
after a successful listing yields no matches. Searches stay within the
selected section and kind.
Ctrl+1–4 switches kinds there. Closing saves the section and kind to the
machine-local `eitr/store.json` preference, tagged with the boot it was saved in: it
survives bar reloads, and a new boot opens at Discover / Themes. The filter menu uses dropdowns for
Sort, Source and theme Appearance. The Adds checklist can combine several plugin
capabilities. A dot marks active filters. Sort defaults to Name A–Z and also
offers Name Z–A and Creation date.

Creation date shows the newest items first. For catalog themes and plugins,
it is the timestamp of the first commit adding the package folder in its
source repository. Discover reads the history already fetched for the catalog
and caches the date by repository and folder. Installed packages share that
cache. Own themes use the creation time of their local metadata file. Built-in
themes and items without a known date follow the dated results in name order.
Eitr and Eitr Light ship with the desktop and stay locked in Installed. The
other official themes, including Afterglow and the realm collection, are
available from Discover. Once installed, they can be updated or removed.
Switch away from the current theme before removing it.

Theme Appearance is single-select; plugin Adds requires every selected capability.
Plugin catalog and installed rows expose `components` from manifest `ui`, `rows`,
`service` and `packages`. Community discovery already reads pinned manifests;
no optional index fields or schema change is needed. Unknown metadata fails a
selected capability filter. Wallpaper list rows do not expose image dimensions,
so no Aspect filter is offered; detail sizes are byte counts, not dimensions.
The read-only `changes` request uses the installed and last checked Git revisions.
It reads a bounded list of commits scoped to the package folder and compares
versions and plugin declarations from local metadata. The theme check makes
the version available from the partial clone. Plugin checks record the fetched
commit alongside the installed base and count, honoring matching Community pins. Lockscreens and wallpaper packs
currently have no independent Store update check. Each check uses up to six
parallel repository jobs. Plugins that share a Git snapshot check it in
sequence, and themes that share an upstream reuse one fetched revision. Theme
checks keep their own cached partial clones so Discover can fetch the same
upstream while a check runs.

Plugin install and update always use the existing
prepare/confirm permission review; lockscreen changes use the existing signed
package helper and administrator password. Official labels are presentation,
never permission grants or substitutes for backend source verification.

The Store reads schema 2 at
`https://raw.githubusercontent.com/eitr-org/eitr-store/HEAD/index.json`.
It also accepts schema 1. Cached names remain stable. A malformed index is refused;
it does not fall back to older metadata.

## Community content

The community index lists entries; each theme, wallpaper pack or plugin lives in its
author's own repository, and the Store installs it from there. Fan content (game, film
or anime art shared for desktops) is welcome there under these rules, also published in
the `eitr-store` README:

- The author hosts it and answers for it. Its license is an SPDX ID, or `LicenseRef-`
  plus a short name (for example `LicenseRef-Fan-Content`) for art that belongs to
  someone else; the entry's README names the owner.
- Nothing pretends to be official, no paid or ripped assets, nothing illegal or adult.
- A rights holder's request removes the entry from the index (the `removed` list).
- Eitr's own work stays original: built-in themes and wallpapers, the website, the
  Handbook, screenshots and videos never use someone else's art.

## Wallpaper packs

A pack contains `eitr-wallpapers.json` with `id`, `name`, `description`, and
`images` (unique flat filenames), plus exactly those images. JPEG, PNG and WebP
are accepted after full decoding, with the own-picture decoder's dimensions
and the theme package's aggregate byte and file limits. No symlinks, executable
blobs, subdirectories, scripts or unlisted files are accepted.

Verified images are installed with `store-<pack-id>-` prefixes directly in the
person's own wallpapers directory. The picker and carousel discover them using
their existing code. Separate private ownership records track only those files;
removing a pack leaves unrelated pictures alone. A pack used by a saved wallpaper selection cannot be removed until another image is chosen. Installed shows shipped theme
wallpapers, personal images and pack management cards. Clicking an image uses
the existing wallpaper apply helper; clicking a pack uses its first image.

## Adding a kind (screensavers are not implemented)

1. Add a registry entry with the fields above; choose only supported sources and
   declare its capabilities truthfully.
2. Add its backend function to `distro/lib/eitr_store_backends.py` and `BACKENDS`
   under the registry's backend ID. The small operation interface returns
   `{'items': [...]}` for `installed` and `index`, `{'result': ...}` for `install`,
   `remove`, `update`, `apply`, and `{'image': ...}` for `preview`. Unsupported
   operations must fail explicitly. Reviewable executable content additionally
   uses `prepare`, `confirm`, `discard`, `detail`, `artwork` and source inspection.
3. Validate its requests and content before any mutation, preserve bounded reads,
   deadlines and atomic installation, and test it in a temporary home without
   network. Extend the Store index schema only when the kind uses community data.
4. Regenerate the registry projection, translations and Handbook, classify new
   runtime files, and render both palettes. The sidebar, provenance filter and
   grid need no new page. Kind-specific detail controls belong in small components.
