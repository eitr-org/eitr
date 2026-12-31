local paths = dofile((os.getenv("EITR_LIBRARY_ROOT") or "/usr/share/eitr/lib") .. "/paths.lua")
local i18n = dofile(paths.code("elephant/i18n.lua"))
Name = "bar-media"
NamePretty = i18n.tr("Media style")
Parent = "bar"
Icon = "󰍜"
FixedOrder = true
local entries = dofile(paths.code("elephant/bar-settings-entries.lua"))
local styles = dofile(paths.code("elephant/choice-lists.lua")).media_styles
function GetEntries()
    local options = {}
    for _, style in ipairs(styles) do
        table.insert(options, {style.label, style.id, Icon, style.description})
    end
    return entries("mediaStyle", options)
end
dofile(paths.code("walker/scripts/menus/alphabetical.lua"))

GetEntries = dofile(paths.code("elephant/live-menu.lua"))(Name, GetEntries)
