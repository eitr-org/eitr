-- A tagged float belongs to Windowed. Native floats never enter this set.
local owned, origin, bare = "eitr-windowed", "eitr-minimized-", "eitr-bare"
-- A maximized window keeps its earlier box in a tag, so a reload still restores it.
local maximized = "eitr-maximized-"
local minimized = "special:minimized"
local function has(window, tag)
    for _, value in ipairs(window.tags or {}) do
        if value == tag then return true end
    end
    return false
end

local function tag(window, change)
    hl.dispatch(hl.dsp.window.tag({window = window, tag = change}))
end

local function source(window)
    for _, value in ipairs(window.tags or {}) do
        local number = value:match("^eitr%-minimized%-(%d+)$")
        if number then return tonumber(number) end
    end
end

local workarea

local function maximized_tag(window)
    for _, value in ipairs(window.tags or {}) do
        if value:sub(1, #maximized) == maximized then return value end
    end
end

local function release_tags(window)
    for _, value in ipairs(window.tags or {}) do
        if value:match("^eitr%-snapped%-") or value:match("^eitr%-maximized%-") then tag(window, "-" .. value) end
    end
    tag(window, "-" .. owned)
end

local function geometry(window, fresh, cascade, bar)
    local left, top, width, height = workarea(window.monitor)
    local at, size = window.at, window.size
    local x, y = at.x or at[1], at.y or at[2]
    local w, h = size.x or size.width or size[1], size.y or size.height or size[2]
    if not fresh and w > 20 and h > 20 + bar and not (w > width * .8 and h > height * .8)
        and x >= left and y >= top and x + w <= left + width and y + h <= top + height then
        return {x + 10, y + 10 + bar, w - 20, h - 20 - bar}
    end
    local id = window.workspace.id
    local offset = ((cascade[id] or 0) % 5) * 36
    cascade[id] = (cascade[id] or 0) + 1
    w, h = math.min(1100, math.floor(width * .64)), math.min(760, math.floor(height * .68))
    return {left + math.min(width - w, math.floor((width - w) / 2) + offset),
            top + math.min(height - h, math.max(bar, math.floor((height - h) / 2) + offset)), w, h}
end

local function float(window, desired)
    if window.floating ~= desired then
        hl.dispatch(hl.dsp.window.float({window = window, action = desired and "enable" or "disable"}))
    end
end

local function restore(window, focus)
    local id = source(window)
    if not id or not window.workspace or window.workspace.name ~= minimized then return end
    hl.dispatch(hl.dsp.window.move({window = window, workspace = id, follow = false}))
    if window.workspace and window.workspace.id == id then
        tag(window, "-" .. origin .. id)
        if focus then
            hl.dispatch(hl.dsp.focus({window = window}))
            hl.dispatch(hl.dsp.window.alter_zorder({mode = "top", window = window}))
        end
    end
end

local function active()
    local window = hl.get_active_window()
    if window and window.mapped and not window.pinned and window.workspace
        and (window.workspace.id or 0) > 0 and (has(window, owned) or window.floating and not has(window, bare)) then
        -- Floats a rule opened (Settings) carry the title bar without being tagged.
        return window
    end
end

local function unmaximize(window)
    if window.fullscreen == 1 then
        hl.dispatch(hl.dsp.window.fullscreen({window = window, mode = "maximized", action = "unset"}))
    end
end

local function minimize()
    local window = active()
    if not window or (window.fullscreen or 0) > 1 then return end
    unmaximize(window)
    if window.group then window.group:remove(window) end
    local id = window.workspace.id
    tag(window, "+" .. origin .. id)
    hl.dispatch(hl.dsp.window.move({window = window, workspace = minimized, follow = false}))
    if window.workspace and window.workspace.name ~= minimized then tag(window, "-" .. origin .. id) end
    hl.dispatch(hl.dsp.focus({workspace = id}))
end

local function place(window, box)
    hl.dispatch(hl.dsp.window.resize({window = window, x = box[3], y = box[4], relative = false}))
    hl.dispatch(hl.dsp.window.move({window = window, x = box[1], y = box[2], relative = false}))
end

-- Maximize fills the work area as an ordinary float, unlike Hyprland's maximized state,
-- so other windows can still be focused and raised over it. An app's own maximize button
-- (Chrome's) asks for that state; it is turned into this toggle, so the app never stays maximized.
local function maximize(bar, window)
    window = window or hl.get_active_window()
    if not window or not window.floating or not window.monitor or (window.fullscreen or 0) > 1 then return end
    if window.fullscreen == 1 then
        unmaximize(window)
        window = hl.get_window("address:" .. window.address) or window
    end
    local value = maximized_tag(window)
    if value then
        local box = {}
        for number in value:sub(#maximized + 1):gmatch("m?%d+") do
            table.insert(box, tonumber((number:gsub("^m", "-"))))
        end
        tag(window, "-" .. value)
        if #box == 4 then place(window, box) end
        return
    end
    local at, size = window.at, window.size
    local box = {at.x or at[1], at.y or at[2], size.x or size[1], size.y or size[2]}
    for index, number in ipairs(box) do box[index] = (number < 0 and "m" or "") .. math.floor(math.abs(number)) end
    tag(window, "+" .. maximized .. table.concat(box, "-"))
    local left, top, width, height = workarea(window.monitor)
    place(window, {left, top + bar, width, height - bar})
end

local function install(settings, bar, paths, layout)
    local exceptions, cascade = {}, {}
    -- The title bar marks the window in front, so Windowed windows need no focus border.
    hl.window_rule({name = "eitr-windowed-no-border", match = {tag = owned}, border_size = 0})
    for _, number in pairs(settings.exceptions or {}) do exceptions[number] = true end
    local function enabled(id)
        return settings.enabled and (settings.desktop ~= (exceptions[id] == true))
    end

    -- Floating windows keep a title bar on Windowed workspaces (dialogs can be dragged by
    -- it) and stay bare everywhere else.
    local function mark(window)
        local workspace = window.workspace
        if not workspace or workspace.name == minimized then return end
        local wanted = window.floating and not has(window, owned) and not enabled(workspace.id or 0)
        if wanted ~= has(window, bare) then tag(window, (wanted and "+" or "-") .. bare) end
    end

    local restoring = false
    local function reconcile(fresh, destination)
        if restoring then return end
        local pending, release, hidden = {}, {}, {}
        for _, window in ipairs(hl.get_windows()) do
            local workspace = window.workspace
            local id = workspace and workspace.id or 0
            if not destination and workspace and workspace.name == minimized and source(window) and not enabled(source(window)) then
                table.insert(hidden, window)
            elseif id > 0 and (not destination or destination == id) and window.mapped and not window.pinned and (window.fullscreen or 0) == 0 then
                if not enabled(id) then
                    if has(window, owned) then table.insert(release, window) end
                elseif not window.floating and window.monitor then
                    local box = geometry(window, fresh and window.address == fresh.address, cascade, bar)
                    table.insert(pending, {window = window, box = box})
                end
            end
        end
        -- Group members can all change floating state on the first dispatch.
        for _, item in ipairs(pending) do tag(item.window, "+" .. owned) end
        for _, item in ipairs(pending) do
            local window, box = item.window, item.box
            float(window, true)
            place(window, box)
        end
        for _, window in ipairs(release) do
            release_tags(window)
            float(window, false)
        end
        restoring = true
        for _, window in ipairs(hidden) do
            restore(window, false)
            if window.workspace and (window.workspace.id or 0) > 0 and has(window, owned) then
                release_tags(window)
                float(window, false)
            end
        end
        restoring = false
        for _, window in ipairs(hl.get_windows()) do mark(window) end
    end

    hl.on("config.reloaded", function()
        -- Continue the cascade past floats that survived a theme or settings reload.
        cascade = {}
        for _, window in ipairs(hl.get_windows()) do
            local id = window.workspace and window.workspace.id or 0
            if id > 0 and window.floating and has(window, owned) then
                cascade[id] = (cascade[id] or 0) + 1
            end
        end
        reconcile()
    end)
    hl.on("window.open", function(window)
        local id = window.workspace and window.workspace.id or 0
        if id > 0 and enabled(id) then reconcile(window, id) else mark(window) end
    end)
    hl.on("window.update_state", function(window)
        if window and not restoring then mark(window) end
    end)
    hl.on("window.move_to_workspace", function(window, workspace)
        if workspace and (workspace.id or 0) > 0 then reconcile(nil, workspace.id) elseif window then mark(window) end
    end)
    hl.on("window.fullscreen", function(window)
        if not window or not has(window, owned) then return end
        if window.fullscreen == 1 then maximize(bar, window) elseif (window.fullscreen or 0) == 0 then reconcile() end
    end)
    hl.on("window.pin", function(window)
        if window and has(window, owned) and not window.pinned then reconcile() end
    end)
    -- Borders resize windows only where Windowed floats them; tiled layouts keep SUPER + right drag.
    local border_resize
    local function follow_border_resize()
        local monitor = hl.get_active_monitor()
        local workspace = monitor and monitor.active_workspace
        local wanted = workspace ~= nil and (workspace.id or 0) > 0 and enabled(workspace.id)
        if wanted ~= border_resize then
            border_resize = wanted
            hl.config({general = {resize_on_border = wanted}})
        end
    end
    hl.on("workspace.active", follow_border_resize)
    hl.on("monitor.focused", follow_border_resize)
    follow_border_resize()
    local actions = {minimize = minimize, maximize = function() maximize(bar) end, restore = function(address)
        local window = hl.get_window("address:" .. address)
        if window and window.mapped then restore(window, true) end
    end}
    local bars = hl.plugin.hyprbars
    if settings.enabled and settings.verified and bar > 0 and bars and bars.snap_watch and bars.snap_watch() then
        actions.snap = dofile(paths.code("hypr/windowed-snap.lua"))(layout, settings, bar, {
            enabled = enabled,
            tag = tag, place = place, maximize = actions.maximize, maximized = maximized_tag,
        })
    end
    return actions
end

return function(paths, quote, focus, rounding)
    local helper = "python3 " .. quote((os.getenv("EITR_LIBRARY_ROOT") or "/usr/share/eitr/lib") .. "/eitr_windowed.py")
    -- Apps that draw their own frame show no buttons of their own; runs in the background.
    hl.exec_cmd(helper .. " frames")
    local file = io.open(paths.config .. "/eitr/windowed.json", "r")
    if not file then return end
    file:close()
    local pipe = io.popen(helper .. " config")
    if not pipe then return end
    local projection = pipe:read("*a")
    pipe:close()
    local loader = load(projection, "Windowed settings", "t", {})
    local settings = loader and loader()
    if type(settings) ~= "table" then return end
    if focus then settings.enabled = false end
    local height = 0
    if settings.enabled then
        if settings.probe then hl.exec_cmd(helper .. " probe") end
        local ok, result = pcall(dofile(paths.code("hypr/windowed-bars.lua")), settings, rounding)
        if ok then height = result else print("Windowed title bars: " .. tostring(result)) end
    end
    local layout = dofile(paths.code("hypr/snap-geometry.lua"))
    workarea = layout.workarea
    return install(settings, height, paths, layout)
end
