"""Exercise the shipped window without a compositor, network or installed engine."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]

ENGINE = """#!/bin/sh
while read -r line; do
    case "$line" in
        uci) echo uciok ;;
        isready) echo readyok ;;
        'go movetime '*) echo 'bestmove e7e5' ;;
        quit) exit ;;
    esac
done
"""

GTP = """#!/bin/sh
while read -r number command args; do
    case "$command" in
        genmove) echo "=$number E5" ;;
        quit) exit ;;
        *) echo "=$number " ;;
    esac
    echo
done
"""

WINDOW = """import QtQuick
import QtQuick.Window
import QtTest
import Quickshell
import Eitr as Eitr
ShellRoot {
    Window {
        id: window
        visible: true; width: 1024; height: 792
        Eitr.GamesView { id: app; anchors.fill: parent }
    }
    TestCase {
        name: "Games"
        when: window.visible
        function test_play() {
            wait(150)
            for (const name of app.ids.slice(1)) app.saves[name]=null
            keyClick(Qt.Key_Return)
            compare(app.page,0)
            verify(app.rulesOpen)
            keyClick(Qt.Key_Escape)
            verify(!app.covered && app.page===0)
            app.game.pick(52)
            app.game.pick(36)
            app.show(-1)
            app.show(0)
            verify(!app.covered && app.game.thinking)
            tryVerify(() => app.game.history.length===2,4000)
            compare(app.game.boardState.line.join(" "),"e2e4 e7e5")
            keyClick(Qt.Key_U)
            compare(app.game.boardState.line.length,0)
            app.game.computer=false
            app.reset()
            const rows=findChild(app,"capturedRows")
            const initialHeight=rows.height
            for (const square of [52,36,11,27,36,27]) app.game.pick(square)
            wait(60)
            const pawn=findChild(rows,"capturedPiece")
            compare(pawn.code,"p")
            compare(pawn.mapToItem(rows,0,0).y,0)
            compare(rows.height,initialHeight)
            app.game.pick(3)
            app.game.pick(27)
            wait(60)
            compare(app.game.boardState.captured.length,2)
            compare(app.game.sideMetrics.slice(1).join(","),"1,1")
            compare(pawn.mapToItem(rows,0,0).y,0)
            compare(rows.height,initialHeight)
            keyClick(Qt.Key_Escape)
            compare(app.page,-1)
            app.show(1)
            compare(app.game.sideMetrics.slice(1).join(","),"12,12")
            app.game.pick(40)
            app.game.pick(33)
            tryVerify(() => app.game.history.length===2,4000)
            app.show(2)
            keyClick(Qt.Key_F)
            verify(app.game.boardState.marked[0])
            app.show(-1)
            app.show(2)
            verify(app.game.boardState.marked[0] && !app.ticking)
            keyClick(Qt.Key_N)
            verify(app.covered)
            keyClick(Qt.Key_Escape)
            verify(app.game.boardState.marked[0] && !app.covered)
            const dropdown=findChild(app,"difficulty")
            dropdown.expanded=true
            wait(200)
            keyClick(Qt.Key_1)
            keyClick(Qt.Key_Down)
            keyClick(Qt.Key_Return)
            tryVerify(() => app.covered,1000)
            compare(app.level,1)
            compare(app.pendingChange.value,2)
            verify(app.game.boardState.marked[0])
            keyClick(Qt.Key_Return)
            compare(app.level,2)
            verify(!app.progress && !app.game.boardState.marked[0])
            keyClick(Qt.Key_2)
            compare(app.level,1)
            keyClick(Qt.Key_F)
            keyClick(Qt.Key_F)
            keyClick(Qt.Key_Return)
            compare(app.game.boardState.cells[0],0)
            verify(app.game.boardState.open[1])
            app.game.click(app.game.boardState.cells.indexOf(-1),false)
            compare(app.result,"lost")
            app.show(-1)
            compare(app.saves.mines,null)
            app.show(2)
            verify(!app.covered && !app.game.boardState.ready)
            app.level=2
            app.show(3)
            const table=app.game
            tryVerify(() => !!table.boardState,4000)
            table.boardState={piles:[[5],[17],[0],[],[],[],[],[2],[],[],[],[],[]],
                hidden:[0,0,0,0,0,0,0],draw:3,passes:3,pass:1,moves:0,result:""}
            wait(80)
            const first=table.xpos(0)+35, second=table.xpos(1)+35, row=table.topRow+40
            mouseClick(table,second,row)
            mouseClick(table,first,row)
            compare(table.boardState.piles[0].join(","),"5,17")
            compare(table.metrics.join(","),[Eitr.I18n.tr("Moves"),1,Eitr.I18n.tr("Pass"),"1 / 3"].join(","))
            table.undo()
            wait(50)
            mouseDrag(table,second,row,first-second,0)
            compare(table.boardState.piles[0].join(","),"5,17")
            mouseDoubleClickSequence(table,table.xpos(2)+35,row)
            compare(table.boardState.piles[9].join(","),"0")
            keyClick(Qt.Key_D)
            compare(table.boardState.piles[8].join(","),"2")
            app.level=1
            app.show(4)
            tryVerify(() => !!app.game.boardState,8000)
            const blank=app.game.cursor
            keyClick(Qt.Key_P)
            keyClick(Qt.Key_3)
            compare(app.level,1)
            compare(app.game.boardState.notes[blank],8)
            keyClick(Qt.Key_H)
            compare(app.game.boardState.hints,3)
            keyClick(Qt.Key_U)
            compare(app.game.boardState.hints,3)
            compare(app.game.boardState.board[blank],0)
            app.show(5)
            app.game.pick(19)
            tryVerify(() => app.game.history.length===2,5000)
            app.game.undo()
            compare(app.game.boardState.black,2)
            app.show(6)
            app.game.pick(3)
            tryVerify(() => app.game.history.length===2,5000)
            compare(app.game.boardState.board[38],1)
            app.show(7)
            const pair=app.game.hintPair
            app.game.pick(pair[0])
            app.game.pick(pair[1])
            compare(app.game.boardState.left,142)
            app.game.undo()
            compare(app.game.boardState.left,144)
            app.show(8)
            keyClick(Qt.Key_Up)
            tryVerify(() => app.game.boardState.body[0]===228,1500)
            app.rulesOpen=true
            const elapsed=app.duration()
            const body=JSON.stringify(app.game.boardState)
            wait(420)
            compare(app.duration(),elapsed)
            compare(JSON.stringify(app.game.boardState),body)
            keyClick(Qt.Key_Escape)
            keyClick(Qt.Key_P)
            verify(!app.game.playing)
            app.show(-1)
            app.show(8)
            verify(!app.game.playing && !app.ticking)
            compare(JSON.stringify(app.game.boardState),body)
            app.show(9)
            keyClick(Qt.Key_C)
            verify(app.game.boardState.held)
            keyClick(Qt.Key_Space)
            verify(app.game.points>0)
            const points=app.game.points
            app.show(-1)
            app.show(9)
            compare(app.game.points,points)
            verify(!app.game.playing && !app.ticking)
            app.show(10)
            tryVerify(() => !app.game.thinking,8000)
            if (!app.game.boardState.dice.length) app.game.roll()
            const move=app.game.moves[0]
            app.game.pick(move.from)
            app.game.pick(move.to)
            verify(app.game.canUndo)
            app.game.undo()
            app.level=2
            app.show(11)
            app.game.pick(0)
            tryVerify(() => app.game.history.length===2,4000)
            compare(app.game.boardState.board[40],1)
            app.game.undo()
            compare(app.game.boardState.line.length,0)
            app.game.computer=false
            app.reset()
            app.game.pick(10)
            app.game.pick(-1)
            app.game.pick(-1)
            verify(app.game.review)
            app.game.pick(10)
            compare(app.game.dead.length,1)
            keyClick(Qt.Key_Escape)
            compare(app.page,-1)
            console.log("GAMES_WINDOW_OK")
        }
        function cleanupTestCase() { Qt.quit() }
    }
}"""


@unittest.skipUnless(shutil.which('quickshell'), 'Quickshell required')
class WindowTest(unittest.TestCase):
    def test_keyboard_mouse_worker_and_uci(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            fixture = path / 'shell.qml'
            fixture.write_text(WINDOW)
            engine = path / 'stockfish'
            engine.write_text(ENGINE)
            engine.chmod(0o755)
            go = path / 'gnugo'
            go.write_text(GTP)
            go.chmod(0o755)
            env = dict(os.environ, HOME=directory, XDG_RUNTIME_DIR=directory, XDG_STATE_HOME=directory,
                       XDG_CONFIG_HOME=directory, EITR_CODE_ROOT=str(ROOT), QT_QPA_PLATFORM='offscreen',
                       QT_QUICK_BACKEND='software', DBUS_SESSION_BUS_ADDRESS='unix:path=/nonexistent',
                       QML_IMPORT_PATH=str(ROOT / 'quickshell'), PATH=directory + os.pathsep + os.environ['PATH'])
            result = subprocess.run(['quickshell', '-n', '-p', str(fixture)], env=env,
                                    capture_output=True, text=True, timeout=45)
            output = result.stdout + result.stderr
            self.assertIn('GAMES_WINDOW_OK', output)
            self.assertEqual(result.returncode, 0, output)

    def test_save_error_persists_and_close_waits_for_final_save(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fake_code = root / 'code'
            (fake_code / 'quickshell/games').mkdir(parents=True)
            (fake_code / 'quickshell/calculator').mkdir(parents=True)
            (fake_code / 'quickshell/games/rules.json').symlink_to(ROOT / 'quickshell/games/rules.json')
            (fake_code / 'quickshell/games/sounds').symlink_to(ROOT / 'quickshell/games/sounds')
            (fake_code / 'quickshell/calculator/theme.py').write_text(
                'import json\nprint(json.dumps({"background":"#111","foreground":"#eee","accent":"#9c6","alert":"#d66","font":"sans-serif","cornerScale":1}))\n',
                encoding='utf-8',
            )
            mode_file = root / 'mode.txt'
            log_file = root / 'ops.log'
            mode_file.write_text('fail-clear', encoding='utf-8')
            (fake_code / 'quickshell/games/records.py').write_text(f'''#!/usr/bin/env python3
import json, pathlib, sys, time
mode = pathlib.Path({str(mode_file)!r}).read_text(encoding='utf-8').strip()
log = pathlib.Path({str(log_file)!r})
args = sys.argv[1:]
if args == ['load']:
    print(json.dumps({{'records': {{}}, 'games': {{'mines': None}}}}))
    sys.exit(0)
if args[:1] == ['save']:
    body = sys.stdin.read()
    with log.open('a', encoding='utf-8') as handle:
        handle.write(f'save:{{args[1]}}:{{body == "null"}}:{{mode}}\\n')
    if mode == 'fail-clear' and body == 'null':
        sys.exit(1)
    if mode == 'fail-close':
        time.sleep(0.2)
        sys.exit(1)
    if mode == 'slow-ok':
        time.sleep(0.25)
        with log.open('a', encoding='utf-8') as handle:
            handle.write('SAVED_ON_CLOSE\\n')
    sys.exit(0)
with log.open('a', encoding='utf-8') as handle:
    handle.write(f'record:{{args[0]}}\\n')
print(json.dumps({{f'{{args[0]}}-{{args[1]}}': {{'lost': 1}}}}))
''', encoding='utf-8')
            shell_src = (ROOT / 'quickshell/games/shell.qml').read_text(encoding='utf-8').rstrip()
            self.assertTrue(shell_src.endswith('}'))
            driver = f'''
    property int testStage: 0
    Timer {{
        interval: 80; repeat: true; running: true
        onTriggered: {{
            if (root.testStage === 0 && root.ready && view.page === 2 && !root.current && !root.pending.length) {{
                root.testStage = 1
                view.finish("lost")
            }} else if (root.testStage === 1 && !root.current && !root.pending.length) {{
                if (!view.saveError) {{ console.error("CLEAR_ERROR_LOST"); Qt.exit(21); return }}
                console.log("CLEAR_ERROR_KEPT_OK")
                root.testStage = 2
                modeSetter.command = ["python3", "-c", "open({str(mode_file)!r}, 'w').write('fail-close')"]
                modeSetter.running = true
            }} else if (root.testStage === 3 && !root.current && !root.pending.length) {{
                if (root.closing || !window.visible || !view.saveError) {{
                    console.error("CLOSE_FAIL_STATE:" + root.closing + ":" + window.visible + ":" + view.saveError)
                    Qt.exit(22)
                    return
                }}
                console.log("CLOSE_ERROR_SHOWN_OK")
                root.testStage = 4
                modeSetter.command = ["python3", "-c", "open({str(mode_file)!r}, 'w').write('slow-ok')"]
                modeSetter.running = true
            }}
        }}
    }}
    Process {{
        id: modeSetter
        onExited: {{
            if (root.testStage === 2) {{
                root.testStage = 3
                root.close()
                if (!window.visible) {{ console.error("HIDDEN_BEFORE_SAVE"); Qt.exit(23); return }}
            }} else if (root.testStage === 4) {{
                root.testStage = 5
                view.reset()
                root.close()
            }}
        }}
    }}
'''
            fixture = root / 'test_shell.qml'
            fixture.write_text(shell_src[:-1] + driver + '\n}\n', encoding='utf-8')
            env = dict(os.environ, HOME=directory, XDG_RUNTIME_DIR=directory, XDG_STATE_HOME=directory,
                       XDG_CONFIG_HOME=directory, EITR_CODE_ROOT=str(fake_code), EITR_GAME='mines',
                       QT_QPA_PLATFORM='offscreen', QT_QUICK_BACKEND='software',
                       DBUS_SESSION_BUS_ADDRESS='unix:path=/nonexistent',
                       QML_IMPORT_PATH=str(ROOT / 'quickshell'))
            result = subprocess.run(['quickshell', '-n', '-p', str(fixture)], env=env,
                                    capture_output=True, text=True, timeout=20)
            output = result.stdout + result.stderr
            self.assertEqual(result.returncode, 0, output)
            self.assertIn('CLEAR_ERROR_KEPT_OK', output)
            self.assertIn('CLOSE_ERROR_SHOWN_OK', output)
            self.assertIn('SAVED_ON_CLOSE', log_file.read_text(encoding='utf-8'))
