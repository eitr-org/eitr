"""Drive real Windowed callbacks with in-memory windows and dispatcher stand-ins."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from eitr_paths import write_settings

ROOT = Path(__file__).resolve().parents[2]

HARNESS = r'''
local events, windows, buttons, rules = {}, {}, {}, {}
local active, focused, loaded, style
local monitor = {width=2000,height=1600,scale=2,transform=1,x=-800,y=0,
                 reserved={left=10,right=10,top=40,bottom=10}}
local function add(id,x,y,width,height)
    local win={address="0x"..(#windows+1),mapped=true,monitor=monitor,tags={},floating=false,
        workspace={id=id},at={x=x,y=y},size={x=width,y=height},fullscreen=0}
    table.insert(windows,win)
    return win
end
local function tagged(win,tag)
    for _,value in ipairs(win.tags) do if value==tag then return true end end
end
local first=add(2,-780,50,350,400)
local second=add(2,-420,50,360,400)
local large=add(2,-790,40,780,950)
local dialog=add(2); dialog.floating=true
local pinned=add(2); pinned.pinned=true
local full=add(2); full.fullscreen=2
local special=add(-1)
local normal=add(1)
local function dispatch(kind,args)
    local win=args.window
    if kind=="tag" then
        local value=args.tag:sub(2)
        if args.tag:sub(1,1)=="+" then table.insert(win.tags,value)
        else for index,tag in ipairs(win.tags) do if tag==value then table.remove(win.tags,index); break end end end
    elseif kind=="float" then
        assert(args.action=="enable" or args.action=="disable")
        win.floating=args.action=="enable"
        if win==first and win.floating then
            assert(tagged(second,"eitr-windowed"),"claim the whole group first")
            second.floating=true; second.at.x=-9999
        end
    elseif kind=="move" and args.workspace then
        win.workspace=type(args.workspace)=="number" and {id=args.workspace} or {name=args.workspace,id=-99}
        assert(args.follow==false)
        events["window.move_to_workspace"](win,win.workspace)
    elseif kind=="move" then win.at={x=args.x,y=args.y}
    elseif kind=="resize" then win.size={x=args.x,y=args.y}
    elseif kind=="fullscreen" then win.fullscreen=0
    elseif kind=="focus" then focused=args.workspace or win
    elseif kind=="alter_zorder" then raised=win
    else error(kind) end
end
local function factory(kind) return function(args) return function() dispatch(kind,args) end end end
launched={}
hl={on=function(name,callback) events[name]=callback end,
    get_active_window=function() return active end,
    get_window=function(address) for _,win in ipairs(windows) do if "address:"..win.address==address then return win end end end,
    get_windows=function() return windows end,
    config=function(data) if data.plugin then style=data.plugin.hyprbars end
        if data.general then border_resize=data.general.resize_on_border end end,
    get_active_monitor=function() return {active_workspace=shown} end,
    exec_cmd=function(command) table.insert(launched,command) end,
    plugin={load=function(path) loaded=path end,hyprbars={add_button=function(data) table.insert(buttons,data) end}},
    window_rule=function(data) table.insert(rules,data) end,
    dispatch=function(action) action() end,
    dsp={focus=factory("focus"),window=setmetatable({},{__index=function(_,key) return factory(key) end})}}
local paths=dofile("distro/lib/paths.lua")
local function reload(enabled,verified)
    loaded=nil
    io.popen=function(command)
        assert(command:match("eitr_windowed.py.* config$"))
        return {read=function() return "return {desktop=false,enabled="..tostring(enabled)..",exceptions={2},verified="..
            tostring(verified)..",buttons='mac',background='eeeeee',foreground='111111',color1='aa0000',color2='00aa00',color3='aaaa00',accent='222222'}" end,
            close=function() end}
    end
    local actions=dofile("hypr/windowed.lua")(paths,function(value) return value end,false,9)
    events["config.reloaded"]()
    return actions
end
shown={id=1}
local actions=reload(true,true)
assert(border_resize==false,"tiling workspaces keep border resizing off")
shown={id=2}; events["workspace.active"](shown)
assert(border_resize==true,"Windowed workspaces resize from borders")
shown={id=1}; events["monitor.focused"]()
assert(border_resize==false,"focusing a tiling monitor turns it off again")
assert(launched[1]:match("eitr_windowed.py.* frames$"),"frames run on every load")
assert(loaded and #buttons==3 and style.bar_buttons_alignment=="left")
assert(buttons[1].size==14 and style.icon_on_hover==true and style.inactive_button_color ~= nil)
assert(buttons[2].action:find("minimize") and buttons[3].action:find("maximize"))
-- A rule set to false never clears an earlier true in Hyprland, so every bar rule hides.
local bars, borderless = {}, nil
for _,rule in ipairs(rules) do
    if rule.name:find("^eitr%-bars%-") then table.insert(bars,rule) elseif rule.name=="eitr-windowed-no-border" then borderless=rule end
end
assert(borderless and borderless.border_size==0 and borderless.match.tag=="eitr-windowed")
for _,rule in ipairs(bars) do assert(rule["hyprbars:no_bar"]==true) end
assert(#bars==3 and bars[2].match.float==false and bars[3].match.tag=="eitr-bare")
for _, rule in ipairs(bars) do assert(not tostring(rule.match.class or ""):find("eitr%-catalog"), "Eitr windows keep their bar") end
assert(first.at.x==-770 and first.at.y==90 and first.size.x==330 and first.size.y==350)
assert(second.at.x==-410 and second.floating)
assert(large.size.x==499 and large.size.y==646 and large.at.x==-650 and large.at.y==192)
assert(#dialog.tags==0 and #pinned.tags==0 and #full.tags==0 and #special.tags==0 and #normal.tags==0)
-- A dialog floating on a tiling workspace stays bare; on a Windowed one it keeps its bar.
local loose=add(3,0,0,320,220); loose.floating=true
events["window.open"](loose)
assert(tagged(loose,"eitr-bare"))
local framed=add(2,0,0,320,220); framed.floating=true; framed.mapped=false
events["window.open"](framed)
assert(not tagged(framed,"eitr-bare"))
local fresh=add(2,0,0,320,220)
events["window.open"](fresh)
assert(fresh.at.x==-614 and fresh.at.y==228 and first.at.x==-770)
active=fresh; actions.minimize()
assert(fresh.workspace.name=="special:minimized" and tagged(fresh,"eitr-minimized-2") and focused==2)
actions=reload(true,false)
assert(not loaded and fresh.workspace.name=="special:minimized" and first.at.x==-770)
actions.restore(fresh.address)
assert(focused==fresh and raised==fresh and fresh.workspace.id==2 and not tagged(fresh,"eitr-minimized-2"))
-- A window a rule floats (Settings) minimizes from its title bar; a bare float never does.
local ruled=add(2,0,0,320,220); ruled.floating=true
events["window.open"](ruled)
assert(not tagged(ruled,"eitr-windowed"))
active=ruled; actions.minimize()
assert(ruled.workspace.name=="special:minimized" and tagged(ruled,"eitr-minimized-2"))
actions.restore(ruled.address)
assert(ruled.workspace.id==2 and not tagged(ruled,"eitr-minimized-2"))
active=loose; actions.minimize()
assert(loose.workspace.id==3)
active=fresh
-- Maximize fills the work area below the title bar and a second press, even after a
-- reload, puts the window back, negative coordinates included.
local before={fresh.at.x,fresh.at.y,fresh.size.x,fresh.size.y}
actions.maximize()
assert(fresh.floating and fresh.fullscreen~=1 and fresh.size.x>before[3] and fresh.size.y>before[4])
local kept=false
for _,value in ipairs(fresh.tags) do kept=kept or value:find("^eitr%-maximized%-") ~= nil end
assert(kept)
actions=reload(true,false)
active=fresh; actions.maximize()
assert(fresh.at.x==before[1] and fresh.at.y==before[2] and fresh.size.x==before[3] and fresh.size.y==before[4])
for _,value in ipairs(fresh.tags) do assert(not value:find("^eitr%-maximized%-")) end
-- An app's own maximize request (Chrome's button) becomes the same toggle, never Hyprland's state.
fresh.fullscreen=1; events["window.fullscreen"](fresh)
assert(fresh.fullscreen==0 and fresh.size.x>before[3] and fresh.size.y>before[4])
fresh.fullscreen=1; events["window.fullscreen"](fresh)
assert(fresh.fullscreen==0 and fresh.at.x==before[1] and fresh.at.y==before[2] and fresh.size.x==before[3])
second.workspace={id=-3}; events["window.move_to_workspace"](second,second.workspace)
assert(second.floating)
second.workspace={id=1}; events["window.move_to_workspace"](second,second.workspace)
assert(not second.floating and #second.tags==0)
local delayed=add(2,0,0,300,240)
events["window.open"](delayed)
delayed.pinned=true
large.fullscreen=2
active=first; actions.minimize()
reload(false,true)
assert(not loaded and not first.floating and first.workspace.id==2 and #first.tags==0)
assert(large.floating and delayed.floating)
delayed.pinned=false; events["window.pin"](delayed)
assert(not delayed.floating and large.floating)
large.fullscreen=0; events["window.fullscreen"](large)
assert(dialog.floating and not large.floating and #fresh.tags==0)
'''


class WindowedLuaTests(unittest.TestCase):
    def test_real_projection_with_no_session_requests_a_probe_without_loading(self):
        with tempfile.TemporaryDirectory() as folder:
            write_settings(Path(folder) / 'eitr/windowed.json', {'desktop': True, 'exceptions': [2]})
            environment = dict(os.environ, HOME=folder, XDG_CONFIG_HOME=folder, XDG_STATE_HOME=folder,
                               EITR_CODE_ROOT=str(ROOT), EITR_LIBRARY_ROOT=str(ROOT / 'distro/lib'),
                               # The real projection syncs GNOME's button layout: keep it off the session.
                               GSETTINGS_BACKEND='memory')
            environment.pop('HYPRLAND_INSTANCE_SIGNATURE', None)
            script = HARNESS.split('local function reload')[0] + r'''
            local requested
            hl.exec_cmd = function(command) requested = command end
            normal.at = {x = -9999, y = -9999}
            normal.size = {x = 500, y = 300}
            local actions = dofile("hypr/windowed.lua")(paths, function(path) return string.format("%q", path) end, false, 0)
            assert(actions and requested:match("eitr_windowed.py.* probe$") and not loaded)
            events["config.reloaded"]()
            assert(normal.floating and normal.at.x == -650 and not first.floating)
            events["config.reloaded"]()
            local fresh = add(1,0,0,10,10)
            events["window.open"](fresh)
            assert(fresh.at.x == -614 and normal.at.x == -650)
            '''
            subprocess.run(['lua', '-'], cwd=ROOT, input=script, text=True, env=environment, check=True)

    def test_placement_groups_reload_minimize_restore_and_tile(self):
        with tempfile.TemporaryDirectory() as folder:
            write_settings(Path(folder) / 'eitr/windowed.json', {})
            result = subprocess.run(['lua', '-'], cwd=ROOT, input=HARNESS, capture_output=True, text=True,
                                    env=dict(os.environ, XDG_CONFIG_HOME=folder, EITR_CODE_ROOT=str(ROOT)))
            self.assertEqual(result.returncode, 0, result.stderr)
