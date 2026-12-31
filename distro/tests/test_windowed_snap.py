"""Windowed drop targets and the Hyprland-to-shell snap session, without IPC."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_windowed_lua import HARNESS, ROOT
from eitr_paths import write_settings


class SnapTests(unittest.TestCase):
    def run_lua(self, code):
        with tempfile.TemporaryDirectory() as folder:
            write_settings(Path(folder) / 'eitr/windowed.json', {})
            result = subprocess.run(['lua', '-'], input=code, capture_output=True, text=True, cwd=ROOT,
                                    env=dict(os.environ, XDG_CONFIG_HOME=folder, EITR_CODE_ROOT=str(ROOT)))
            self.assertEqual(result.returncode, 0, result.stderr)
            messages, partial = [], ""
            for line in result.stdout.splitlines():
                self.assertLessEqual(len(line), 1024)
                if line.startswith("+"):
                    partial += line[1:]
                else:
                    messages.append(json.loads(partial + line))
                    partial = ""
            self.assertFalse(partial)
            return messages

    def test_all_bar_zones_edges_corners_and_gap_insets(self):
        self.run_lua('''
        local geometry = dofile("hypr/snap-geometry.lua")
        local monitor = {width=2400,height=1800,scale=1.5,transform=3,x=-1200,y=-460,
            reserved={left=33,top=24,right=5,bottom=12}}
        local plan = geometry.build(monitor, {left=11,top=10,right=9,bottom=8}, {left=4,right=3,top=5,bottom=6}, 30)
        assert(plan.width==1200 and plan.height==1600)
        local left,right = table.unpack(plan.zones[1])
        assert(left[1]==44 and left[2]==34 and right[1]+right[3]==1186 and left[2]+left[4]==1580)
        assert(right[1] - left[1] - left[3] == 7)
        local bottom = plan.zones[6][2]
        assert(bottom[2] - plan.zones[6][1][2] - plan.zones[6][1][4] == 11)
        assert(bottom[1]==44 and bottom[3]==1142 and bottom[2]+bottom[4]==1580)
        local client = geometry.client(monitor, bottom, 30)
        assert(client[1]==-1156 and client[2]==bottom[2]-430 and client[4]==bottom[4]-30)
        assert(#plan.icons==14)
        for _,icon in ipairs(plan.icons) do
            local layout,index,open = geometry.hit(plan, plan.bar[1]+icon[1]+icon[3]/2, plan.bar[2]+icon[2]+icon[4]/2,true,true)
            assert(open and layout==icon[5] and index==icon[6])
            assert(plan.zones[layout][index][3] > 0)
        end
        local function hit(x,y,layout,index)
            local selected,zone=geometry.hit(plan,x,y,true,false)
            assert(selected==layout and zone==index)
        end
        hit(0,450,1,1); hit(1199,450,1,2); hit(650,1599,6,2)
        hit(0,0,4,1); hit(1199,0,4,2); hit(0,1599,4,3); hit(1199,1599,4,4)
        assert(select(3,geometry.hit(plan,600,0,true,false)))
        assert(not select(3,geometry.hit(plan,600,0,false,false)))
        assert(not select(3,geometry.hit(plan,600,400,true,true)))
        assert(geometry.free(plan.zones[4],{left,plan.zones[4][2]})==4)
        assert(not geometry.free(plan.zones[1],{left,right}))
        assert(not geometry.build(monitor,900,2,30))
        assert(not geometry.build(monitor,10,800,30).zones[1])
        ''')

    def session(self, script, options='snap=true,snapLayouts=true,snapAssist=true'):
        setup = HARNESS.split('local actions=reload')[0].replace("buttons='mac'", options + ",buttons='mac'")
        return self.run_lua(setup + '''
        local pointer = {x=-800,y=300}
        monitor.id=8; monitor.active_workspace={id=2}
        hl.get_config=function(name) return name=="general.gaps_out" and 10 or 5 end
        hl.get_monitor_at_cursor=function() return monitor end
        hl.get_cursor_pos=function() return pointer end
        local rebased=0
        hl.plugin.hyprbars.snap_watch=function() return true end
        hl.plugin.hyprbars.snap_overlay=print
        hl.plugin.hyprbars.snap_rebase=function() rebased=rebased+1 end
        -- A window a rule floats (Settings, the Handbook) is never tagged by Windowed.
        dialog.at={x=-600,y=300}; dialog.size={x=300,y=200}
        local actions=reload(true,true)
        active=first
        local function motion(x,y,ended)
            pointer={x=x,y=y}
            events["eitr.drag"](first,ended or false)
        end
        ''' + script)

    def test_drop_and_continue_with_other_windows_including_rule_floated_ones(self):
        messages = self.session('''
        motion(-800,0); motion(-800,1); motion(-800,1,true)
        assert(first.at.x==-780 and first.at.y==80 and first.size.x==375 and first.size.y==430)
        actions.snap.choose(99,second.address)
        assert(second.at.x==-410)
        actions.snap.choose(1,second.address)
        assert(second.at.x==-395 and second.at.y==80 and raised==second)
        actions.snap.choose(2,large.address)
        assert(large.at.x==-780 and large.at.y==550)
        actions.snap.choose(3,dialog.address)
        assert(dialog.at.x==-395 and dialog.at.y==550)
        ''')
        self.assertEqual(messages[0][:3], [8, [20, 50, 375, 460], 0])
        self.assertEqual(messages[1], [8, [405, 50, 375, 460], 1, ['0x2', '0x3', '0x4']])
        self.assertEqual(messages[2][3], ['0x3', '0x4'])
        self.assertEqual(messages[3], [8, [405, 520, 375, 460], 3, ['0x4']])
        self.assertEqual(messages[4:], [[]])

    def test_resnap_maximize_reload_restore_and_escape(self):
        messages = self.session('''
        actions.snap.key("Left"); actions.snap.key("Right")
        assert(first.at.x==-395 and first.size.x==375)
        actions.snap.key("Up"); assert(first.size.x==780)
        actions.snap.key("Up"); assert(first.size.x==375)
        actions=reload(true,true)
        motion(-250,66)
        assert(first.size.x==330 and first.size.y==350 and rebased==1 and first.at.y==80)
        motion(-410,0)
        events["input.keyboard.key"](9,0,1)
        motion(-800,500); motion(-800,500,true)
        assert(first.size.x==330)
        active=normal; assert(actions.snap.key("Down").pass_event)
        active=dialog; actions.snap.key("Up"); assert(dialog.size.x==780)
        assert(not reload(true,false).snap and not reload(false,true).snap)
        ''')
        self.assertEqual(len(messages[-2][4]), 14)
        self.assertEqual(messages[-1], [])

    def test_bar_target_and_dropping_outside(self):
        messages = self.session('''
        motion(-400,0); motion(-400,90); motion(-400,90,true)
        assert(first.at.x==-522 and first.size.x==243)
        actions.snap.choose(1,nil)
        motion(-400,0); motion(-400,300); motion(-400,300,true)
        assert(first.size.x==330 and rebased==1)
        ''')
        self.assertEqual(messages[1][-2:], [3, 2])
        self.assertEqual(messages[2][2], 1)
        self.assertEqual(messages[-1], [])

    def test_revalidate_candidate_and_independent_switches(self):
        messages = self.session('''
        motion(-400,0); motion(-400,0,true)
        actions.snap.key("Down")
        second.workspace={id=1}
        actions.snap.choose(1,second.address)
        assert(second.at.x==-410)
        ''', 'snap=true,snapLayouts=false,snapAssist=true')
        self.assertEqual(len(messages), 2)
        self.assertEqual(messages[0][1], [20, 50, 760, 460])
        self.assertEqual(messages[1], [])
        self.assertEqual(self.session('''
        motion(-800,450); motion(-800,450,true); assert(first.size.x==330)
        actions.snap.key("Left"); assert(first.size.x==375)
        ''', 'snap=false,snapLayouts=true,snapAssist=false'), [])

    def test_output_switch_and_tiled_destination(self):
        messages = self.session('''
        local other = {width=1920,height=1080,x=0,y=-80,transform=0,scale=1.5,id=9,
                       reserved={0,0,48,30},active_workspace={id=3}}
        hl.get_monitor_at_cursor=function() return pointer.x < 0 and monitor or other end
        motion(-1,450)
        motion(1279,450)
        motion(1279,450,true)
        assert(first.size.x==330)
        other.active_workspace.id=2
        motion(-1,450)
        motion(1279,450)
        motion(1279,450,true)
        assert(first.at.x==621 and first.at.y==-40 and first.size.x==601 and first.size.y==640)
        ''', 'snap=true,snapLayouts=true,snapAssist=false')
        self.assertEqual([message[0] if message else None for message in messages], [8, None, 8, 9, None])
        self.assertEqual(messages[-2][1], [621, 10, 601, 670])

    def test_assist_respects_socket_limit_and_skips_filled_half(self):
        messages = self.session('''
        for number=1,120 do
            local window=add(2,-400,200,250,300)
            window.address=string.format("0x7fff%08x",number)
            window.tags={"eitr-windowed"}; window.floating=true
        end
        actions.snap.key("Right")
        active=second
        actions.snap.key("Left")
        ''')
        self.assertEqual(len(messages[0][3]), 123)
        self.assertEqual(messages[1:], [[]])

    def test_third_window_splits_an_occupied_side_into_quarters(self):
        messages = self.session('''
        active=second; actions.snap.key("Left")
        assert(second.at.x==-780 and second.size.y==900)
        motion(-800,700); motion(-800,700,true)
        assert(first.at.x==-780 and first.at.y==550 and first.size.x==375 and first.size.y==430)
        assert(second.at.x==-780 and second.at.y==80 and second.size.y==430)
        motion(-1,300); motion(-1,300,true)
        assert(first.at.x==-395 and first.size.y==900)
        ''', 'snap=true,snapLayouts=true,snapAssist=false')
        self.assertEqual(messages[0][:3], [8, [20, 520, 375, 460], 0])

    def test_close_and_workspace_switch_dismiss(self):
        messages = self.session('''
        motion(-800,500)
        events["window.close"](first)
        motion(-800,500,true)
        assert(first.size.x==330)
        actions.snap.key("Down")
        events["workspace.active"]()
        actions.snap.choose(1,second.address)
        assert(second.at.x==-410)
        ''')
        self.assertEqual(messages[1], [])
        self.assertEqual(messages[-1], [])

    def test_holder_revalidation_and_invalidation(self):
        # 1. Holder moves away before release: release re-resolves current geometry and takes full half.
        messages = self.session('''
        active=second; actions.snap.key("Left")
        assert(second.at.x==-780 and second.size.y==900)
        motion(-800,700)
        second.at={x=-300,y=300}; second.size={x=300,y=200}
        motion(-800,700,true)
        assert(second.at.x==-300 and second.size.x==300 and second.size.y==200)
        assert(first.at.x==-780 and first.at.y==80 and first.size.x==375 and first.size.y==900)
        ''', 'snap=true,snapLayouts=true,snapAssist=false')
        self.assertEqual(messages[0][:3], [8, [20, 520, 375, 460], 0])

        # 2. Holder closes mid-drag: cached holder is invalidated, preview and drop use full half.
        messages = self.session('''
        active=second; actions.snap.key("Left")
        motion(-800,700)
        second.mapped=false
        events["window.close"](second)
        motion(-800,700)
        motion(-800,700,true)
        assert(second.size.y==900)
        assert(first.at.x==-780 and first.at.y==80 and first.size.x==375 and first.size.y==900)
        ''', 'snap=true,snapLayouts=true,snapAssist=false')
        self.assertEqual(messages[0][:3], [8, [20, 520, 375, 460], 0])
        self.assertEqual(messages[1][:3], [8, [20, 50, 375, 930], 0])

        # 3. Workspace changes mid-drag: cached holder from old workspace is invalidated and untouched.
        setup = HARNESS.split('local actions=reload')[0].replace(
            "exceptions={2}", "exceptions={2,4}").replace(
            "buttons='mac'", "snap=true,snapLayouts=true,snapAssist=false,buttons='mac'")
        messages = self.run_lua(setup + '''
        local pointer = {x=-800,y=300}
        monitor.id=8; monitor.active_workspace={id=2}
        hl.get_config=function(name) return name=="general.gaps_out" and 10 or 5 end
        hl.get_monitor_at_cursor=function() return monitor end
        hl.get_cursor_pos=function() return pointer end
        hl.plugin.hyprbars.snap_watch=function() return true end
        hl.plugin.hyprbars.snap_overlay=print
        hl.plugin.hyprbars.snap_rebase=function() end
        local actions=reload(true,true)
        active=second; actions.snap.key("Left")
        local function motion(x,y,ended)
            pointer={x=x,y=y}
            events["eitr.drag"](first,ended or false)
        end
        motion(-800,700)
        monitor.active_workspace={id=4}
        events["workspace.active"]({id=4})
        motion(-800,700)
        motion(-800,700,true)
        assert(second.workspace.id==2 and second.at.x==-780 and second.at.y==80 and second.size.y==900)
        assert(first.workspace.id==4 and first.at.x==-780 and first.at.y==80 and first.size.x==375 and first.size.y==900)
        ''')
        self.assertEqual(messages[0][:3], [8, [20, 520, 375, 460], 0])
        self.assertEqual(messages[1][:3], [8, [20, 50, 375, 930], 0])
