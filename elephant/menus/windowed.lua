local library = os.getenv("EITR_LIBRARY_ROOT") or "/usr/share/eitr/lib"
local paths = dofile(library .. "/paths.lua")
local i18n = dofile(paths.code("elephant/i18n.lua"))
local quote = dofile(paths.code("elephant/shell-quote.lua"))
local settings = dofile(paths.code("elephant/windowed-state.lua"))
local helper = "python3 " .. quote(library .. "/eitr_windowed.py") .. " "
Name = "windowed"
NamePretty = i18n.tr("Windowed options")
Parent = "window-layout"
Icon = "󰖲"
FixedOrder = true
local function load_entries()
    local current, entries = settings(), {}
    local function row(label, text, checked, action)
        table.insert(entries, {Text = label, Subtext = text, Value = action,
            Icon = checked and "\239\128\140" or Icon, State = checked and {"current"} or {},
            Actions = {open = action}})
    end
    if not current.desktop then return {} end
    row(i18n.mark("Auto-hide dock"), i18n.mark("Toggle edge reveal for the dock"), current.autoHide,
        helper .. "autohide " .. (current.autoHide and "off" or "on"))
    row(i18n.mark("Mac (left)"), i18n.mark("Place title bar buttons on the left"), current.mac, helper .. "buttons mac")
    local function toggle(option, label, description)
        row(label, description, current[option], helper .. option .. (current[option] and " off" or " on"))
    end
    toggle("snapAssist", i18n.mark("Snap Assist"), i18n.mark("Suggest windows to fill the free space"))
    toggle("snapLayouts", i18n.mark("Snap layouts"), i18n.mark("Show snap layouts when dragging to the top"))
    toggle("snap", i18n.mark("Snap windows"), i18n.mark("Drag to an edge or corner"))
    row(i18n.mark("Windows (right)"), i18n.mark("Place title bar buttons on the right"), not current.mac, helper .. "buttons windows")
    for number in pairs(current.numbers) do
        if type(number) == "number" and number > 0 and number % 1 == 0 then
            row(i18n.tr("Workspace {number}", {number = number}), i18n.mark("Keep this workspace tiled"),
                current.exceptions[number] == true, "eitr windowed toggle --workspace " .. number)
        end
    end
    return i18n.entries(entries, false)
end
GetEntries = dofile(paths.code("elephant/live-menu.lua"))(Name, load_entries, function() return settings().context end)
