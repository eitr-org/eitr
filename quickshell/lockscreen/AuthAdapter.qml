import QtQuick
import Quickshell
import Quickshell.Services.Pam
import Quickshell.Io

Item {
    id: auth
    required property bool preview
    signal authenticated()
    property string password: ""
    property bool supplied: false
    readonly property var sddm: bridge
    readonly property var userModel: users
    readonly property var sessionModel: sessions
    readonly property var keyboard: keyboardState

    property string lockedName: Quickshell.env("USER")
    property bool switchAvailable: false
    readonly property bool authenticating: pam.active
    readonly property string switchHelper: decodeURIComponent(Qt.resolvedUrl("scripts/switch-user.py").toString().replace("file://", ""))
    readonly property string keyboardHelper: Quickshell.shellDir + "/../desktop-bar/scripts/keyboard-layout.py"
    function refreshKeyboard() {
        if (!preview && !keyboardReader.running && !keyboardSwitcher.running)
            keyboardReader.running = true;
    }
    function applyKeyboardSummary(text) {
        try {
            const state = JSON.parse(text);
            if (!Array.isArray(state.layouts)) return;
            keyboardState.layouts = state.layouts.map(entry => ({
                index: entry.index,
                code: entry.code,
                shortName: entry.code,
                label: entry.label,
                longName: entry.label
            }));
            const activeIndex = state.layouts.findIndex(entry => entry.index === state.active);
            keyboardState.currentLayout = activeIndex >= 0 ? activeIndex : 0;
        } catch (error) {}
    }
    QtObject {
        id: keyboardState
        property bool numLock: false
        property var layouts: []
        property int currentLayout: 0
        function nextLayout() {
            if (!Array.isArray(layouts) || layouts.length <= 1) return;
            currentLayout = (currentLayout + 1) % layouts.length;
            if (!auth.preview && !keyboardSwitcher.running)
                keyboardSwitcher.running = true;
        }
    }
    Process {
        id: keyboardReader
        running: !auth.preview
        command: ["python3", auth.keyboardHelper, "summary"]
        stdout: StdioCollector { onStreamFinished: auth.applyKeyboardSummary(text) }
    }
    Process {
        id: keyboardSwitcher
        command: ["python3", auth.keyboardHelper, "next"]
        stdout: StdioCollector { onStreamFinished: auth.applyKeyboardSummary(text) }
    }
    function switchUser() {
        if (!preview && switchAvailable && !pam.active && !switchProcess.running) {
            password = "";
            switchProcess.running = true;
        }
    }
    Process {
        running: !auth.preview
        command: ["python3", auth.switchHelper]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const state = JSON.parse(text);
                    auth.lockedName = state.name;
                    users.setProperty(0, "realName", state.name);
                    users.setProperty(0, "icon", state.icon || "");
                    auth.switchAvailable = state.available;
                } catch (error) { auth.switchAvailable = false; }
            }
        }
    }
    Process {
        id: switchProcess
        command: ["python3", auth.switchHelper, "--switch"]
        onExited: (exitCode, exitStatus) => { if (exitCode !== 0) auth.switchAvailable = false; }
    }

    ListModel {
        id: users
        property string lastUser: Quickshell.env("USER")
        property int lastIndex: 0
        function rowCount() { return count; }
        Component.onCompleted: append({name: lastUser, realName: lastUser, icon: ""})
    }
    ListModel {
        id: sessions
        property int lastIndex: 0
        function rowCount() { return count; }
        Component.onCompleted: append({name: "Current session", file: ""})
    }
    QtObject {
        id: bridge
        // Lets designs tell this bridge from SDDM (see LoginController.qml).
        readonly property bool quickshellLock: true
        // True while PAM checks a password; `message` holds PAM's own explanation of the
        // last failure (for example a temporary lock after too many attempts), else "".
        readonly property bool busy: pam.active
        property string message: ""
        signal loginFailed()
        signal loginSucceeded()
        function login(user, value, sessionIndex) {
            // Previews never authenticate; a second submit during an attempt is
            // ignored so its pending result is not reported as a failure.
            if (auth.preview || pam.active) return;
            if (user !== users.lastUser) {
                loginFailed();
                return;
            }
            auth.password = value;
            auth.supplied = false;
            bridge.message = "";
            pam.start();
        }
        function reboot() { if (!auth.preview) Quickshell.execDetached(["systemctl", "reboot", "--no-wall"]); }
        function powerOff() { if (!auth.preview) Quickshell.execDetached(["systemctl", "poweroff", "--no-wall"]); }
        function suspend() { if (!auth.preview) Quickshell.execDetached(["systemctl", "suspend"]); }
    }
    PamContext {
        id: pam
        config: "hyprlock"
        user: users.lastUser
        onResponseRequiredChanged: {
            if (!responseRequired) return;
            // A single password prompt is supported; never reuse it for another challenge.
            if (!responseVisible && !auth.supplied) {
                auth.supplied = true;
                respond(auth.password);
                auth.password = "";
            } else {
                auth.password = "";
                abort();
                bridge.loginFailed();
            }
        }
        onCompleted: function(result) {
            auth.password = "";
            if (result === PamResult.Success) {
                bridge.loginSucceeded();
                auth.authenticated();
            } else {
                bridge.message = pam.messageIsError ? pam.message.trim() : "";
                bridge.loginFailed();
            }
        }
    }
}
