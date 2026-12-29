local paths = dofile((os.getenv("EITR_LIBRARY_ROOT") or "/usr/share/eitr/lib") .. "/paths.lua")
local policies = dofile(paths.code("elephant/policies.lua"))
-- Rows from the prepared search index. scope "main" (or nil) offers every menu's
-- rows; another menu name offers only the rows of the menus below it. The menu's
-- own rows are left out: its definition already lists them.
local quote = dofile(paths.code("elephant/shell-quote.lua"))
local helper = quote(paths.code("walker/scripts/menus/search-index.py"))
local row_entry = dofile(paths.code("elephant/row-entry.lua"))
local runtime = os.getenv("XDG_RUNTIME_DIR")

local function in_scope(row, scope)
    if row.provider == "menus:" .. scope then return false end
    if scope == "main" then return true end
    for _, menu in ipairs(row.menus or {}) do
        if menu == scope then return true end
    end
    return false
end

-- Only live rows carry a path. Their immediate folder names may repeat under
-- different assistants/accounts; fixed rows retain their prepared descriptions.
local function live_description(row, scope)
    if not row.path or #row.path == 0 or row.path[#row.path].title == "" then return row.subtext end
    local titles, below = {}, scope == "main"
    for _, folder in ipairs(row.path) do
        if folder.menu == scope then
            below = true
            titles = {}
        elseif below and folder.title ~= "" then
            table.insert(titles, folder.title)
        end
    end
    if #titles < 2 then return row.subtext end
    local description = row.subtext or ""
    local parent = titles[#titles] .. ": "
    if description:sub(1, #parent) == parent then description = description:sub(#parent + 1) end
    local breadcrumb = table.concat(titles, " › ")
    return description ~= "" and breadcrumb .. ": " .. description or breadcrumb
end

return function(scope)
    scope = scope or "main"
    if not runtime then return {} end
    local handle = io.open(runtime .. "/eitr-search/index.json", "r")
    if not handle then return {} end
    local raw = handle:read("*a")
    handle:close()
    local ok, index = pcall(jsonDecode, raw)
    if not ok or not index.rows then return {} end
    local entries = {}
    -- The index records battery presence when it is built; typing starts no helper.
    local battery_state = dofile(paths.code("elephant/battery-state.lua"))
    local battery = index.battery ~= nil and {available = index.battery} or battery_state()
    for _, row in ipairs(index.rows) do
        if in_scope(row, scope)
                and (row.submenu ~= "windowed" or dofile(paths.code("elephant/windowed-state.lua"))().desktop)
                and (battery.available or (not battery_state.menus[row.submenu or ""]
                and not battery_state.menus[row.provider:gsub("^menus:", "")])) then
            local entry = row_entry(row)
            if row.subtext ~= ">" then entry.Subtext = live_description(row, scope) end
            entry.Value = row.key
            entry.Provider = row.provider
            if row.submenu then
                -- Walker opens it like any submenu row, so Shift+Backspace leads to its parent.
                entry.SubMenu = row.submenu
            else
                local actions = {}
                for _, action in ipairs(row.actions or {}) do
                    if row.provider ~= "menus:apps" or action == "open" then
                        local binding = row.provider == "menus:apps" and "app_launch" or action
                        actions[binding] = "python3 " .. helper .. " activate " .. quote(row.key) .. " " .. quote(action)
                    end
                end
                entry.Actions = actions
            end
            if policies.row(entry, row.provider:gsub("^menus:", "")) then
                table.insert(entries, entry)
            end
        end
    end
    return entries
end
