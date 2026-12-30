-- All rectangles are output-local logical pixels, including the title bar.
local geometry = {}
local layouts = {
    {{0,0,3,2}, {3,0,6,2}},
    {{0,0,4,2}, {4,0,6,2}},
    {{0,0,2,2}, {2,0,4,2}, {4,0,6,2}},
    {{0,0,3,1}, {3,0,6,1}, {0,1,3,2}, {3,1,6,2}},
    {{0,0,3,2}, {3,0,6,1}, {3,1,6,2}},
    {{0,0,6,1}, {0,1,6,2}}, -- bottom edge
}

local function dimensions(monitor)
    local width, height = monitor.width, monitor.height
    if monitor.transform % 2 == 1 then width, height = height, width end
    return math.floor(width / monitor.scale), math.floor(height / monitor.scale)
end

local function gap(value, side, index)
    if type(value) == "number" then return value end
    return value[side] or value[index] or 0
end

function geometry.workarea(monitor)
    local width, height = dimensions(monitor)
    local edges = monitor.reserved
    local left, top = gap(edges, "left", 1), gap(edges, "top", 2)
    return monitor.x + left, monitor.y + top,
        width - left - gap(edges, "right", 3), height - top - gap(edges, "bottom", 4)
end

local function fraction(total, numerator, denominator)
    return math.floor(total * numerator / denominator)
end

function geometry.build(monitor, outer, inner, title)
    local left, top, width, height = geometry.workarea(monitor)
    local screenWidth, screenHeight = dimensions(monitor)
    local x = left - monitor.x + gap(outer, "left", 1)
    local y = top - monitor.y + gap(outer, "top", 2)
    width = left - monitor.x + width - gap(outer, "right", 3) - x
    height = top - monitor.y + height - gap(outer, "bottom", 4) - y
    if width < 1 or height <= title then return end
    local unit = math.min(96, math.floor((width - 24) / 5))
    local bar = {x + math.floor((width - 5 * unit - 12) / 2), y, 5 * unit + 12, 76}
    local plan = {width = screenWidth, height = screenHeight, bar = bar, zones = {}, icons = {}}
    for layout, cells in ipairs(layouts) do
        local zones, icons, fits = {}, {}, true
        for index, cell in ipairs(cells) do
            local first, row, last, bottom = table.unpack(cell)
            local x1 = fraction(width, first, 6) + (first > 0 and gap(inner, "left", 1) or 0)
            local y1 = fraction(height, row, 2) + (row > 0 and gap(inner, "top", 2) or 0)
            local x2 = fraction(width, last, 6) - (last < 6 and gap(inner, "right", 3) or 0)
            local y2 = fraction(height, bottom, 2) - (bottom < 2 and gap(inner, "bottom", 4) or 0)
            if x2 <= x1 or y2 <= y1 + title then fits = false end
            zones[index] = {x + x1, y + y1, x2 - x1, y2 - y1}
            local iconWidth = unit - 12
            local start = fraction(iconWidth, first, 6)
            icons[index] = {12 + (layout - 1) * unit + start, 12 + row * 26,
                fraction(iconWidth, last, 6) - start, (bottom - row) * 26, layout, index}
        end
        if fits then
            plan.zones[layout] = zones
            if layout <= 5 and unit >= 30 and height >= bar[4] then
                for _, icon in ipairs(icons) do table.insert(plan.icons, icon) end
            end
        end
    end
    return plan
end

function geometry.hit(plan, x, y, layoutsEnabled, open)
    local right, bottom = plan.width - x, plan.height - y
    local side = x < 3 and 1 or right <= 3 and 2
    local corner = x < 28 and 1 or right <= 28 and 2
    if corner and (y < 3 or side and y < 28) then return 4, corner end
    if corner and (bottom <= 3 or side and bottom <= 28) then return 4, corner + 2 end
    if side then return 1, side end
    if bottom <= 3 then return 6, 2 end
    local bar = plan.bar
    if layoutsEnabled and #plan.icons > 0 and (y < 12 or open and y <= bar[2] + bar[4] + 16
        and x >= bar[1] - 24 and x <= bar[1] + bar[3] + 24) then
        x, y = x - bar[1], y - bar[2]
        for _, icon in ipairs(plan.icons) do
            if x >= icon[1] and x < icon[1] + icon[3] and y >= icon[2] and y < icon[2] + icon[4] then
                return icon[5], icon[6], true
            end
        end
        return nil, nil, true
    end
end

function geometry.client(monitor, box, title)
    return {monitor.x + box[1], monitor.y + box[2] + title, box[3], box[4] - title}
end

function geometry.free(zones, occupied)
    for index, zone in ipairs(zones) do
        local free = true
        for _, box in ipairs(occupied) do
            if zone[1] < box[1] + box[3] and box[1] < zone[1] + zone[3]
                and zone[2] < box[2] + box[4] and box[2] < zone[2] + zone[4] then
                free = false
                break
            end
        end
        if free then return index end
    end
end

return geometry
