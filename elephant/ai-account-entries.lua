local paths = dofile((os.getenv("EITR_LIBRARY_ROOT") or "/usr/share/eitr/lib") .. "/paths.lua")
local i18n = dofile(paths.code("elephant/i18n.lua"))
local quote = dofile(paths.code("elephant/shell-quote.lua"))
local command = "python3 " .. quote(paths.code("walker/scripts/actions/ai-accounts.py"))
local terminal = "kitty --class eitr-software -e python3 " .. quote(paths.code("walker/scripts/actions/task-terminal.py")) .. " "

return function(identifier, parent)
    local function run(action, account)
        return command .. " " .. action .. " " .. quote(identifier) .. " " .. quote(account or "")
    end
    local function actions(account)
        local entries = {
            {Text = "Make Default", Subtext = "Use it in folders without their own account", Icon = "󰄬",
             Actions = {open = run("switch", account.id)}},
            {Text = "Use in Folder…", Subtext = "Use this account in a folder and its subfolders", Icon = "󰉗",
             Actions = {open = run("use-folder", account.id)}},
        }
        if #(account.folders or {}) > 0 then
            table.insert(entries, {Text = "Remove Folder", Subtext = "Stop using it in a folder", Icon = "󰉘",
                Actions = {open = run("remove-folder", account.id)}})
        end
        if account.id ~= "default" then
            table.insert(entries, {Text = "Copy settings from Default", Subtext = "Review files before copying", Icon = "󰆏",
                Actions = {open = terminal .. run("copy", account.id)}})
            table.insert(entries, {Text = "Delete", Subtext = "Remove this account and its local configuration", Icon = "󰆴",
                Actions = {open = terminal .. run("delete", account.id)}})
        end
        for _, entry in ipairs(entries) do entry.Value = account.id .. ":" .. entry.Text end
        return i18n.entries(entries, false)
    end
    return function()
        local reader = io.popen(run("list"))
        if not reader then return {} end
        local ok, data = pcall(jsonDecode, reader:read("*a"))
        reader:close()
        if not ok then return {} end
        local entries, descendants = {}, {}
        for _, account in ipairs(data.accounts or {}) do
            if parent then
                if account.id == lastMenuValue(parent) then return actions(account) end
            else
                local entry = {
                    Text = account.label, Subtext = account.detail, Translate = false, Value = account.id,
                    Icon = account.current and "\239\128\140" or "󰀄",
                    State = account.current and {"current"} or {}, Actions = {},
                }
                if data.supported then
                    entry.SubMenu = "ai-" .. identifier .. "-account"
                    table.insert(entry.State, "submenu")
                    table.insert(descendants, {parent = account.label, entries = actions(account)})
                    if account.id ~= "default" then entry.Actions.ai_account_delete = terminal .. run("delete", account.id) end
                end
                table.insert(entries, entry)
            end
        end
        if parent then return {} end
        if data.supported then
            table.insert(entries, {Text = "Add Account…", Subtext = "Sign in to a separate account",
                Icon = "󰀔", Actions = {open = terminal .. run("add")}})
        else
            table.insert(entries, {Text = "Separate accounts unavailable",
                Subtext = "This CLI has no supported isolated account folder", Icon = "󰋽", Actions = {}})
        end
        return i18n.entries(entries, false), descendants
    end
end
