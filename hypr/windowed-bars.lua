-- The config projection reads the current palette on every theme reload.
return function(settings, rounding)
    if not settings.verified then return 0 end
    hl.plugin.load("/usr/lib/eitr/hyprbars/hyprbars.so")
    -- Config plugins register their API after parsing and trigger a second pass.
    local height = 30
    if not hl.plugin.hyprbars then return height end
    local maximize = [[hyprctl dispatch 'hl.dsp.window.fullscreen({mode="maximized", action="toggle"})']]
    local function color(hex, alpha) return "rgba(" .. hex .. (alpha or "ff") .. ")" end
    hl.config({plugin = {hyprbars = {
        enabled = true, bar_height = height, bar_color = color(settings.background, settings.blur and "bb" or "ff"),
        col = {text = color(settings.foreground)}, bar_text_font = settings.font, bar_text_size = 13,
        bar_text_align = "center", bar_title_enabled = true, bar_blur = settings.blur,
        bar_part_of_window = true, bar_padding = math.max(10, rounding or 0), bar_button_padding = 8,
        bar_buttons_alignment = settings.buttons == "mac" and "left" or "right",
        -- Small coloured dots show their glyph on hover; unfocused windows dim them.
        icon_on_hover = true, buttons_on_hover = false, on_double_click = maximize,
        inactive_button_color = color(settings.foreground, "40"),
    }}})
    local function button(background, icon, action)
        hl.plugin.hyprbars.add_button({bg_color = color(background), fg_color = color(settings.background),
            size = 14, icon = icon, action = action})
    end
    -- The plugin counts from the aligned edge, so the right side mirrors the left.
    button(settings.color1, "", "hyprctl dispatch 'hl.dsp.window.close()'")
    button(settings.color3, "", "hyprctl eval 'eitr_windowed.minimize()'")
    button(settings.color2, "", maximize)
    button(settings.accent, "", "hyprctl eval 'eitr_windowed.tile()'")
    local function rule(name, match, hidden)
        hl.window_rule({name = "eitr-bars-" .. name, match = match, ["hyprbars:no_bar"] = hidden})
    end
    -- Hyprland rules cannot negate a tag and a later "false" never clears an earlier
    -- "true", so bars are hidden by what a window is: tiled windows, browsers and the shell's
    -- surfaces, and floating windows hypr/windowed.lua marks bare off Windowed workspaces.
    rule("browser", {class = "(?i)^((google-)?chrom(e|ium)|brave-browser|microsoft-edge|vivaldi-stable)(-.*)?$"}, true)
    rule("shell", {class = "(?i)^(org[.]quickshell[.]quickshell|quickshell)$"}, true)
    rule("tiled", {float = false}, true)
    rule("bare", {tag = "eitr-bare"}, true)
    return height
end
