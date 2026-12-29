local paths = dofile((os.getenv("EITR_LIBRARY_ROOT") or "/usr/share/eitr/lib") .. "/paths.lua")
local i18n = dofile(paths.code("elephant/i18n.lua"))
Name = "bar-dock"
NamePretty = i18n.tr("Dock")
Parent = "bar"
Icon = "󰍜"
FixedOrder = true
local entries = dofile(paths.code("elephant/bar-settings-entries.lua"))
local windowed = dofile(paths.code("elephant/windowed-state.lua"))
function GetEntries()
    if windowed().enabled then
        return i18n.entries({{Text = i18n.mark("Dock"), Subtext = i18n.mark("Required by Windowed"),
            Icon = "\239\128\140", State = {"current"}, Actions = {open = "true"}}}, false)
    end
    return entries("dock", {
        {i18n.mark("Disabled"), "no", "󰍜", i18n.mark("Hide the application dock")},
        {i18n.mark("Dock"), "yes", "󰍜", i18n.mark("Reveal open apps at the opposite edge")},
    })
end
dofile(paths.code("walker/scripts/menus/alphabetical.lua"))

GetEntries = dofile(paths.code("elephant/live-menu.lua"))(Name, GetEntries, function() return windowed().context end)
