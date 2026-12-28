"""Drag and drop on the Chess and Dama boards, driven by real mouse events."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]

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
        name: "Drag"
        when: window.visible
        function board(item) {
            if (item.objectName==="board") return item
            for (const child of item.children) {
                const found = board(child)
                if (found) return found
            }
            return null
        }
        function center(grid, index) {
            const unit = grid.unit
            return grid.mapToItem(app, (index%8+0.5)*unit, (Math.floor(index/8)+0.5)*unit)
        }
        function drag(grid, from, to) {
            const start = center(grid, from), end = center(grid, to)
            mousePress(app, start.x, start.y)
            for (let step=1; step<=5; step++)
                mouseMove(app, start.x+(end.x-start.x)*step/5, start.y+(end.y-start.y)*step/5)
            mouseRelease(app, end.x, end.y)
        }
        function test_drag() {
            wait(150)
            for (const name of app.ids) app.saves[name]=null
            app.show(0)
            app.rulesOpen = false
            app.game.computer = false
            app.reset()
            wait(100)
            let grid = board(app.game)
            verify(grid)
            verify(app.game.grabbable(52))
            mousePress(app, center(grid,52).x, center(grid,52).y)
            compare(app.game.path[0], 52)
            verify(app.game.targets.includes(36))
            mouseRelease(app, center(grid,52).x, center(grid,52).y)
            compare(app.game.path.length, 1)
            mouseClick(app, center(grid,52).x, center(grid,52).y)
            compare(app.game.path.length, 0)
            drag(grid, 52, 20)
            compare(app.game.history.length, 0)
            compare(app.game.boardState.board[52], "P")
            drag(grid, 52, 36)
            compare(app.game.history.length, 1)
            compare(app.game.boardState.board[36], "P")
            verify(!app.game.dragging)
            app.show(1)
            app.rulesOpen = false
            app.game.computer = false
            app.reset()
            wait(100)
            grid = board(app.game)
            const from = app.game.boardState.moves[0].path[0]
            const to = app.game.boardState.moves[0].path[1]
            drag(grid, from, to)
            compare(app.game.history.length, 1)
            verify(app.game.boardState.board[to]!==0)
            console.log("GAMES_DRAG_OK")
        }
        function cleanupTestCase() { Qt.quit() }
    }
}"""


@unittest.skipUnless(shutil.which('quickshell'), 'Quickshell required')
class DragTest(unittest.TestCase):
    def test_chess_and_dama_drag(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory) / 'shell.qml'
            fixture.write_text(WINDOW)
            env = dict(os.environ, HOME=directory, XDG_RUNTIME_DIR=directory, XDG_STATE_HOME=directory,
                       XDG_CONFIG_HOME=directory, EITR_CODE_ROOT=str(ROOT), QT_QPA_PLATFORM='offscreen',
                       QT_QUICK_BACKEND='software', DBUS_SESSION_BUS_ADDRESS='unix:path=/nonexistent',
                       QML_IMPORT_PATH=str(ROOT / 'quickshell'))
            env.pop('WAYLAND_DISPLAY', None)
            result = subprocess.run(['quickshell', '-n', '-p', str(fixture)], env=env,
                                    capture_output=True, text=True, timeout=45)
            output = result.stdout + result.stderr
            self.assertIn('GAMES_DRAG_OK', output)
            self.assertEqual(result.returncode, 0, output)


if __name__ == '__main__':
    unittest.main()
