-- The compositor owns the drop decision. Quickshell only paints changes of
-- target and sends back the chosen window from the current invitation.
local function saved(window)
    for _, value in ipairs(window.tags or {}) do
        local width, height = value:match("^eitr%-snapped%-(%d+)%-(%d+)$")
        if width then return value, tonumber(width), tonumber(height) end
    end
end

local function box(window)
    local at, size = window.at, window.size
    return at.x or at[1], at.y or at[2], size.x or size[1], size.y or size[2]
end

local function array(values)
    local parts = {}
    for index, value in ipairs(values) do
        parts[index] = type(value) == "table" and array(value) or tostring(value)
    end
    return "[" .. table.concat(parts, ",") .. "]"
end

return function(geometry, settings, title, api)
    local plugin = hl.plugin.hyprbars
    local drag, assist, previous
    local sequence = 0

    local function show(payload)
        if previous ~= payload then
            previous = payload
            -- Socket2 truncates event bodies at 1024 bytes. A long list of
            -- addresses can span several events on a busy workspace.
            local body = payload or "[]"
            while #body > 1024 do
                plugin.snap_overlay("+" .. body:sub(1, 1023))
                body = body:sub(1024)
            end
            plugin.snap_overlay(body)
        end
    end

    -- Every float on a Windowed workspace has a title bar, including windows a rule floats
    -- before Windowed sees them (Settings, the Handbook), so all of them snap.
    local function eligible(window)
        return window and window.mapped and not window.hidden and window.floating and not window.pinned
            and (window.fullscreen or 0) == 0 and window.monitor and window.workspace
            and (window.workspace.id or 0) > 0 and api.enabled(window.workspace.id)
    end

    local function plan(monitor)
        return geometry.build(monitor, hl.get_config("general.gaps_out"), hl.get_config("general.gaps_in"), title)
    end

    local function restore(window, pointer)
        local value, width, height = saved(window)
        local maximized = api.maximized(window)
        if maximized then
            api.tag(window, "-" .. maximized)
            if not value then width, height = maximized:match("%-(%d+)%-(%d+)$") end
        end
        if not width or not height then return end
        local x, y, oldWidth, oldHeight = box(window)
        local dx, dy = pointer.x - x, pointer.y - y
        if value then api.tag(window, "-" .. value) end
        api.place(window, {math.floor(pointer.x - dx * width / oldWidth),
            math.floor(pointer.y - (dy < 0 and dy or dy * height / oldHeight)), width, height})
        plugin.snap_rebase()
    end

    local function dismiss()
        assist = nil
        show(nil)
    end

    local function suggest(session)
        local candidates, occupied, allowed = {}, {}, {}
        local monitor = session.monitor
        for _, window in ipairs(hl.get_windows()) do
            if eligible(window) and window.workspace.id == session.workspace and window.monitor.id == monitor.id then
                local placed = session.placed[window.address]
                if placed then
                    table.insert(occupied, placed)
                elseif saved(window) then
                    local x, y, width, height = box(window)
                    table.insert(occupied, {x - monitor.x, y - monitor.y - title, width, height + title})
                elseif window.address:match("^0x%x+$") then
                    allowed[window.address] = true
                    table.insert(candidates, '"' .. window.address .. '"')
                end
            end
        end
        local free = geometry.free(session.zones, occupied)
        if not free or #candidates == 0 then return dismiss() end
        sequence = sequence + 1
        session.index, session.allowed, session.token = free, allowed, sequence
        assist = session
        show(array({monitor.id, session.zones[free], sequence, candidates}))
    end

    local function snap(window, session, index)
        local zone = session.zones[index]
        if not zone then return dismiss() end
        local _, _, width, height = box(window)
        local maximized = api.maximized(window)
        if maximized then
            api.tag(window, "-" .. maximized)
            local originalWidth, originalHeight = maximized:match("%-(%d+)%-(%d+)$")
            if originalWidth then width, height = originalWidth, originalHeight end
        end
        if not saved(window) then
            api.tag(window, string.format("+eitr-snapped-%d-%d", math.floor(width), math.floor(height)))
        end
        if window.workspace.id ~= session.workspace then
            hl.dispatch(hl.dsp.window.move({window = window, workspace = session.workspace, follow = false}))
        end
        api.place(window, geometry.client(session.monitor, zone, title))
        hl.dispatch(hl.dsp.window.alter_zorder({window = window, mode = "top"}))
        session.placed[window.address] = zone
        if settings.snapAssist then suggest(session) else dismiss() end
    end

    local function choose(token, address)
        local session = assist
        if not session or token ~= session.token then return end
        if not session.allowed[address] then return dismiss() end
        local window = hl.get_window("address:" .. address)
        local workspace = session.monitor.active_workspace
        if not eligible(window) or saved(window) or window.workspace.id ~= session.workspace
            or not workspace or workspace.id ~= session.workspace or window.monitor.id ~= session.monitor.id then
            return dismiss()
        end
        hl.dispatch(hl.dsp.focus({window = window}))
        snap(window, session, session.index)
    end

    -- The snapped window filling one half of the output, so a third window dropped on that
    -- side splits it into quarters instead of covering it.
    local function occupant(window, monitor, workspace, half)
        if not half then return end
        local expected = geometry.client(monitor, half, title)
        for _, other in ipairs(hl.get_windows()) do
            if other.address ~= window.address and eligible(other) and saved(other)
                and other.workspace.id == workspace and other.monitor.id == monitor.id then
                local bounds, match = {box(other)}, true
                for index = 1, 4 do
                    if math.abs(bounds[index] - expected[index]) > 4 then match = false end
                end
                if match then return other end
            end
        end
    end

    local function start(monitor, zones)
        return {monitor = monitor, workspace = monitor.active_workspace.id, zones = zones, placed = {}}
    end

    local function key(direction)
        local window = hl.get_active_window()
        if not eligible(window) then return {pass_event = true} end
        local monitor = window.monitor
        if not monitor.active_workspace or monitor.active_workspace.id ~= window.workspace.id then return {pass_event = true} end
        dismiss()
        if direction == "Up" then return api.maximize() end
        local layout = plan(monitor)
        local zones = layout and layout.zones[direction == "Down" and 6 or 1]
        if zones then snap(window, start(monitor, zones), direction == "Left" and 1 or 2) end
    end

    hl.on("eitr.drag", function(window, ended)
        local state = drag
        if ended then drag = nil end
        if not eligible(window) then
            if state then state.cancelled = true end
            return dismiss()
        end
        local pointer = hl.get_cursor_pos()
        if not pointer then return dismiss() end
        if not state or state.address ~= window.address then
            if ended then return dismiss() end
            dismiss()
            state = {address = window.address}
            drag = state
            restore(window, pointer)
        end
        if state.cancelled or not settings.snap then return end
        local monitor = hl.get_monitor_at_cursor()
        local workspace = monitor and monitor.active_workspace
        if not workspace or (workspace.id or 0) <= 0 or not api.enabled(workspace.id) or monitor.active_special_workspace then
            state.open, state.zone = false, nil
            return dismiss()
        end
        if monitor.id ~= state.output or workspace.id ~= state.workspace then
            state.output, state.workspace, state.plan, state.open, state.holders = monitor.id, workspace.id, plan(monitor), false, nil
        end
        local layout = state.plan
        if not layout then return dismiss() end
        local choice, index, open = geometry.hit(layout, pointer.x - monitor.x, pointer.y - monitor.y, settings.snapLayouts, state.open)
        local holder
        if (choice == 1 or choice == 4) and layout.zones[1] and layout.zones[4] then
            local side = choice == 1 and index or (index - 1) % 2 + 1
            if ended then
                holder = occupant(window, monitor, workspace.id, layout.zones[1][side])
            else
                state.holders = state.holders or {}
                if state.holders[side] == nil then
                    state.holders[side] = occupant(window, monitor, workspace.id, layout.zones[1][side]) or false
                end
                holder = state.holders[side] or nil
            end
            if holder and choice == 1 then
                local half = layout.zones[1][side]
                choice, index = 4, side + (pointer.y - monitor.y >= half[2] + half[4] / 2 and 2 or 0)
            end
        end
        local zones = layout.zones[choice]
        local zone = zones and zones[index]
        if ended then
            if not zone then return dismiss() end
            local session = start(monitor, zones)
            if holder then
                local sibling = index <= 2 and index + 2 or index - 2
                api.place(holder, geometry.client(monitor, zones[sibling], title))
                session.placed[holder.address] = zones[sibling]
            end
            return snap(window, session, index)
        end
        if state.open == open and state.zone == zone then return end
        state.open, state.zone = open, zone
        if not open and not zone then return show(nil) end
        show(array({monitor.id, zone or {}, 0, open and layout.bar or {}, open and layout.icons or {}, choice or 0, index or 0}))
    end)
    hl.on("input.keyboard.key", function(code, _, pressed)
        if code == 9 and pressed == 1 and drag then
            drag.cancelled = true
            dismiss()
        end
    end)
    hl.on("window.close", function(window)
        if drag and drag.address == window.address then
            drag = nil
            dismiss()
        elseif drag and drag.holders then
            for side, holder in pairs(drag.holders) do
                if holder and holder.address == window.address then
                    drag.holders[side] = nil
                    drag.zone = nil
                end
            end
        end
        if assist and assist.placed[window.address] then dismiss() end
    end)
    local function reset()
        drag = nil
        dismiss()
    end
    local function invalidate_holders()
        if drag then drag.holders, drag.workspace, drag.zone = nil, nil, nil end
        if assist then dismiss() end
    end
    hl.on("workspace.active", invalidate_holders)
    hl.on("workspace.special_active", invalidate_holders)
    hl.on("monitor.layout_changed", reset)
    hl.on("config.unload", reset)
    return {key = key, choose = choose}
end
