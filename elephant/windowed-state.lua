local paths = dofile((os.getenv("EITR_LIBRARY_ROOT") or "/usr/share/eitr/lib") .. "/paths.lua")
local state = os.getenv("XDG_STATE_HOME")
if not state or state:sub(1, 1) ~= "/" then state = os.getenv("HOME") .. "/.local/state" end
local function read(path)
    local reader = io.open(path, "r")
    if not reader then return "" end
    local value = reader:read("*a")
    reader:close()
    return value
end
local function decode(raw)
    local valid, result = pcall(jsonDecode, raw)
    return valid and type(result) == "table" and result or {}
end
return function()
    local raw = read(paths.config .. "/eitr/windowed.json")
    local plan = read(state .. "/eitr/workspaces.json")
    local saved = decode(raw)
    local exceptions, numbers = {}, {}
    for _, row in ipairs(decode(plan).rows or {}) do numbers[row.id] = true end
    if not next(numbers) then
        for number = 1, 10 do numbers[number] = true end
    end
    for _, number in ipairs(saved.exceptions or {}) do
        exceptions[number], numbers[number] = true, true
    end
    return {desktop = saved.desktop == true, enabled = saved.desktop == true or next(exceptions) ~= nil,
        mac = saved.buttons == "mac", autoHide = saved.autoHide == true, exceptions = exceptions,
        snap = saved.snap ~= false, snapLayouts = saved.snapLayouts ~= false, snapAssist = saved.snapAssist ~= false,
        numbers = numbers, context = raw .. "\n" .. plan}
end
