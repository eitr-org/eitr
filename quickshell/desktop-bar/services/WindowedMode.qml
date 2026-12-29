pragma Singleton
import ".."
import QtQuick
import Quickshell.Io
import Eitr as Eitr

QtObject {
    id: mode
    property var saved: ({})
    readonly property bool desktop: saved.desktop === true
    readonly property var exceptions: Array.isArray(saved.exceptions) ? saved.exceptions : []
    readonly property bool enabled: desktop || exceptions.length > 0
    readonly property bool autoHide: !enabled || saved.autoHide === true
    readonly property string buttons: saved.buttons === "mac" ? "mac" : "windows"
    property string error: ""
    readonly property bool busy: change.running
    function selected(number) { return desktop !== exceptions.includes(number); }
    function apply(args) {
        if (busy) return;
        change.command = ["python3", Eitr.Paths.library("eitr_windowed.py")].concat(args);
        change.running = true;
    }
    property PreferenceWatch watcher: PreferenceWatch {
        path: preference.path
        ancestor: Eitr.Paths.config("")
        onChanged: mode.preference.reload()
    }
    property FileView preference: FileView {
        path: Eitr.Paths.config("eitr/windowed.json")
        printErrors: false
        onLoaded: {
            try { mode.saved = Eitr.Paths.settings(text()); }
            catch (error) { mode.error = String(error); }
        }
        onLoadFailed: mode.saved = ({})
    }
    property Process change: Process {
        stderr: StdioCollector { id: errors }
        onExited: function(code) {
            mode.error = code === 0 ? "" : errors.text;
            mode.preference.reload();
        }
    }
}
