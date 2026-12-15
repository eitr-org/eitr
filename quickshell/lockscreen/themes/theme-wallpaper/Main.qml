import Eitr as Eitr
import QtQuick
import QtQuick.Window
import Qt5Compat.GraphicalEffects

import SddmComponents 2.0
import LockscreenComponents

Rectangle {
    // Wayland Cursor Fix
    MouseArea {
        anchors.fill: parent
        cursorShape: Qt.ArrowCursor
        z: -1
    }
    id: root

    readonly property var loginAuth: typeof sddm !== "undefined" ? sddm : null
    readonly property var loginUsers: typeof userModel !== "undefined" ? userModel : null
    readonly property var loginSessions: typeof sessionModel !== "undefined" ? sessionModel : null
    readonly property var loginKeyboard: typeof keyboard !== "undefined" ? keyboard : null
    LoginController {
        id: login
        onUserIndexChanged: passwordField.text = ""
        sddm: root.loginAuth
        userModel: root.loginUsers
        sessionModel: root.loginSessions
        keyboard: root.loginKeyboard
        sessionIndex: root.sessionIndex
    }

    width: Screen.width; height: Screen.height
    color: "#050810"
    readonly property real s: height / 768
    // The lock host's session row fits between the password feedback and power actions.
    readonly property real sessionControlsBottomMargin: 76 * s
    // A lockscreen of the user's own may set its accent and a greeting.
    readonly property color accent: /^#[0-9A-Fa-f]{6}$/.test(String(config.accent || "")) ? config.accent : "#6090b8"
    readonly property string greeting: String(config.greeting || "")

    // Quickshell
    property bool isQuickshell: typeof sddm === "undefined" || sddm.hostName === undefined

    // State
    property int sessionIndex: (typeof sessionModel !== "undefined" && sessionModel.lastIndex >= 0) ? sessionModel.lastIndex : 0
    readonly property int userIndex: login.userIndex
    property real ui: 0

    TextConstants { id: textConstants }

    

    QtObject { id: bodyFont; readonly property string name: "JetBrainsMono Nerd Font"; readonly property string source: "" }

    // Helpers
    ListView {
        id: sessionHelper
        model: typeof sessionModel !== "undefined" ? sessionModel : null; currentIndex: root.sessionIndex
        visible: false; width: 0 * s; height: 0 * s
        delegate: Item { property string sName: model.name || "" }
    }

    ListView {
        id: userHelper
        model: typeof userModel !== "undefined" ? userModel : null; currentIndex: root.userIndex
        opacity: 0; width: 100 * s; height: 100 * s; z: -100
        delegate: Item { property string uName: model.realName || model.name || ""; property string uLogin: model.name || "" }
    }

    // Animation
    Component.onCompleted: { fadeAnim.start(); if (typeof keyboard !== "undefined" && keyboard) keyboard.numLock = true }

    Timer { interval: 300; running: true; onTriggered: passwordField.forceActiveFocus() }

    NumberAnimation { id: fadeAnim; target: root; property: "ui"; from: 0; to: 1; duration: 1400; easing.type: Easing.OutCubic }

    // Visuals
    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#080c14" }
            GradientStop { position: 0.5; color: "#0e1420" }
            GradientStop { position: 1.0; color: "#050810" }
        }
    }

    // The lockscreen passes the current wallpaper; the login screen reads the copy
    // scripts/settings.py gives the login helper, else the packaged fallback.
    Image {
        anchors.fill: parent
        source: config.background ? Qt.resolvedUrl(config.background) : (config.fallback ? Qt.resolvedUrl(config.fallback) : "")
        fillMode: Image.PreserveAspectCrop
        onStatusChanged: if (status === Image.Error && config.fallback && source !== Qt.resolvedUrl(config.fallback)) source = Qt.resolvedUrl(config.fallback)
    }

    RadialGradient {
        anchors.fill: parent; opacity: 0.75
        gradient: Gradient { GradientStop { position: 0.0; color: "transparent" } GradientStop { position: 1.0; color: "#bb000000" } }
    }

    Rectangle {
        anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 200 * s; opacity: 0.65
        gradient: Gradient { GradientStop { position: 0.0; color: "transparent" } GradientStop { position: 1.0; color: "#dd000000" } }
    }

    // Clock
    Column {
        anchors.left: parent.left; anchors.top: parent.top; anchors.leftMargin: 70 * s; anchors.topMargin: 60 * s; spacing: 8 * s; opacity: root.ui
        Text {
            id: clockText; text: Qt.formatTime(new Date(), "HH:mm"); color: "white"; font.family: bodyFont.name; font.pixelSize: 88 * s; font.weight: Font.Thin
            Timer { interval: 1000; running: true; repeat: true; onTriggered: clockText.text = Qt.formatTime(new Date(), "HH:mm") }
        }
        Row {
            spacing: 10 * s
            Rectangle { width: 22 * s; height: 1 * s; color: root.accent; anchors.verticalCenter: parent.verticalCenter }
            Text { text: Qt.formatDate(new Date(), "dddd · MMMM d").toUpperCase(); color: root.accent; font.family: bodyFont.name; font.pixelSize: 13 * s; font.letterSpacing: 3 * s }
        }
        Text {
            visible: root.greeting !== ""; width: 520 * s; wrapMode: Text.WordWrap; topPadding: 10 * s
            text: root.greeting; color: "white"; font.family: bodyFont.name; font.pixelSize: 20 * s; font.letterSpacing: 1 * s
        }
    }

    Rectangle {
        anchors.fill: loginPanel; anchors.margins: -18 * root.s
        radius: 8 * root.s; color: "#bb080c14"; opacity: root.ui
    }

    // Interface
    Column {
        id: loginPanel
        anchors.right: parent.right; anchors.bottom: parent.bottom; anchors.rightMargin: 40 * s; anchors.bottomMargin: 110 * s; width: 280 * s; spacing: 0 * s; opacity: root.ui

        Eitr.Avatar {
            anchors.horizontalCenter: parent.horizontalCenter
            size: 64 * root.s
            source: login.userIcon; showInitial: false
            accent: root.accent; background: "#18232c"
        }
        UserPicker {
            controller: login
            unit: root.s
            width: parent.width
            ink: "white"; surface: "#dd18232c"
        }
        Item { visible: login.canPickUser; width: 1; height: 22 * root.s }
        Text {
            visible: !login.canPickUser
            id: userDisplay; anchors.right: parent.right
            text: (userHelper.currentItem && userHelper.currentItem.uName) ? userHelper.currentItem.uName : (typeof userModel !== "undefined" ? (userModel.lastUser || Eitr.I18n.tr("User")) : Eitr.I18n.tr("User"))
            color: "white"; font.family: bodyFont.name; font.pixelSize: 22 * s; font.letterSpacing: 2 * s
            scale: uMa.containsMouse ? 1.05 : 1.0; Behavior on scale { NumberAnimation { duration: 250; easing.type: Easing.OutBack } }
            transform: Translate { id: uTrans; x: 0 }
            MouseArea {
                id: uMa; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                onClicked: { if (typeof userModel !== "undefined" && userModel.rowCount() > 0) uToggleAnim.start() }
            }
            SequentialAnimation {
                id: uToggleAnim; ParallelAnimation { NumberAnimation { target: userDisplay; property: "opacity"; to: 0; duration: 120 } NumberAnimation { target: uTrans; property: "x"; to: 15 * s; duration: 120 } }
                ScriptAction { script: login.cycleUser(); }
                ParallelAnimation { NumberAnimation { target: userDisplay; property: "opacity"; to: 1; duration: 180 } NumberAnimation { target: uTrans; property: "x"; to: 0; duration: 180 } }
            }
        }

        Item { width: 1 * s; height: 22 * s }

        Item {
            width: parent.width - passwordControls.outerWidth; height: 36 * s
            TextInput {
                id: passwordField; anchors.left: parent.left; anchors.right: parent.right; anchors.rightMargin: passwordControls.rightReserve; anchors.verticalCenter: parent.verticalCenter
                color: passwordControls.revealed ? "white" : "transparent"; font.family: bodyFont.name; font.pixelSize: 14 * s; echoMode: TextInput.Password; focus: true; clip: true
                cursorVisible: false
                cursorDelegate: Rectangle { width: 1.5 * root.s; color: "white"; visible: passwordControls.revealed && passwordField.activeFocus }
                selectionColor: root.accent; property bool wasClicked: false; onTextEdited: errorMessage.text = ""
                Keys.forwardTo: [passwordControls]
                Keys.onReturnPressed: doLogin(); Keys.onEnterPressed: doLogin()
                Row {
                    visible: !passwordControls.revealed
                    anchors.left: parent.left; anchors.verticalCenter: parent.verticalCenter; spacing: 8 * s
                    Repeater { model: passwordField.text.length; delegate: Text { text: "✦"; color: "white"; font: passwordField.font; verticalAlignment: Text.AlignVCenter } }
                    Text {
                        id: customCursor; text: "✦"; color: "white"; font: passwordField.font; verticalAlignment: Text.AlignVCenter; visible: passwordField.focus && (passwordField.text.length > 0 || passwordField.wasClicked)
                        layer.enabled: true; layer.effect: DropShadow { color: "white"; radius: 8; samples: 16 }
                        SequentialAnimation { loops: Animation.Infinite; running: customCursor.visible; NumberAnimation { target: customCursor; property: "opacity"; from: 1; to: 0.2; duration: 600; easing.type: Easing.InOutSine } NumberAnimation { target: customCursor; property: "opacity"; from: 0.2; to: 1; duration: 600; easing.type: Easing.InOutSine } }
                    }
                }
                Text {
                    anchors.verticalCenter: parent.verticalCenter; text: Eitr.I18n.tr("Enter password"); color: "white"
                    opacity: (passwordField.text.length === 0 && !passwordField.wasClicked) ? 0.65 : 0
                    Behavior on opacity { NumberAnimation { duration: 450; easing.type: Easing.InOutSine } }
                    font.family: bodyFont.name; font.pixelSize: 14 * s; font.letterSpacing: 2 * s
                }
                MouseArea { anchors.fill: parent; cursorShape: Qt.IBeamCursor; onClicked: { passwordField.forceActiveFocus(); passwordField.wasClicked = true } }
            }
            PasswordControls {
                id: passwordControls; controller: login; input: passwordField; unit: root.s
                ink: "white"; borderColor: passwordField.activeFocus ? Qt.lighter(root.accent, 1.25) : "#28607888"
                fontFamily: bodyFont.name; rightOffset: 24 * root.s; underlineChip: true
            }
            Text {
                id: arrowHint; anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter; text: "→"; color: root.accent; font.pixelSize: 16 * s; opacity: passwordField.text.length > 0 ? 1.0 : 0.3
                Behavior on opacity { NumberAnimation { duration: 200 } }
                MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: doLogin() }
            }
        }

        Rectangle { width: parent.width - passwordControls.outerWidth; height: 1 * s; color: passwordField.activeFocus ? Qt.lighter(root.accent, 1.25) : "#28607888"; Behavior on color { ColorAnimation { duration: 300 } } }

        Item { width: 1 * s; height: 10 * s }

        Text { id: errorMessage; anchors.right: parent.right; height: 15 * s; verticalAlignment: Text.AlignTop; font.family: bodyFont.name; font.pixelSize: 11 * s; font.letterSpacing: 1 * s; color: "#d06060"; text: "" }
    }

    Rectangle {
        anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; anchors.leftMargin: 40 * s; anchors.rightMargin: 40 * s; anchors.bottomMargin: 30 * s; height: 1 * s; color: "#15a0c8e0"; opacity: root.ui
    }

    Item {
        anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; anchors.margins: 40 * s; height: 40 * s; opacity: root.ui * 0.8

        Item {
            width: sessionSwitchRow.implicitWidth; height: sessionSwitchRow.implicitHeight; anchors.left: parent.left; anchors.verticalCenter: parent.verticalCenter; visible: !root.isQuickshell
            Row {
                id: sessionSwitchRow; spacing: 10 * s; opacity: sMa.containsMouse ? 1.0 : 0.85; scale: sMa.containsMouse ? 1.05 : 1.0
                transform: Translate { id: sTrans; x: 0 }
                Text { text: "◈"; color: "#405070"; font.pixelSize: 10 * s; anchors.verticalCenter: parent.verticalCenter }
                Text {
                    id: sessionLabel; text: (typeof sessionModel !== "undefined" && sessionModel.count > root.sessionIndex && root.sessionIndex >= 0 && sessionHelper.currentItem) ? sessionHelper.currentItem.sName : Eitr.I18n.tr("Session")
                    color: "white"; opacity: 0.6; font.family: bodyFont.name; font.pixelSize: 12 * s; font.letterSpacing: 1 * s; anchors.verticalCenter: parent.verticalCenter
                }
            }
            MouseArea { id: sMa; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: { if (typeof sessionModel !== "undefined" && sessionModel.rowCount() > 0) sToggleAnim.start() } }
            SequentialAnimation {
                id: sToggleAnim; ParallelAnimation { NumberAnimation { target: sessionLabel; property: "opacity"; to: 0; duration: 120 } NumberAnimation { target: sTrans; property: "x"; to: 10 * s; duration: 120 } }
                ScriptAction { script: root.sessionIndex = (root.sessionIndex + 1) % sessionModel.rowCount() }
                ParallelAnimation { NumberAnimation { target: sessionLabel; property: "opacity"; to: 0.6; duration: 180 } NumberAnimation { target: sTrans; property: "x"; to: 0; duration: 180 } }
            }
        }

        Row {
            anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter; spacing: 28 * s
            Text {
                text: Eitr.I18n.tr("Restart"); color: "white"; opacity: 0.4; font.family: bodyFont.name; font.pixelSize: 12 * s; font.letterSpacing: 1 * s
                scale: rMa.containsMouse ? 1.1 : 1.0; Behavior on opacity { NumberAnimation { duration: 150 } }
                MouseArea { id: rMa; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onEntered: parent.opacity = 0.9; onExited: parent.opacity = 0.4; onClicked: { if (typeof sddm !== "undefined") sddm.reboot() } }
            }
            Text {
                text: Eitr.I18n.tr("Shut Down"); color: "white"; opacity: 0.4; font.family: bodyFont.name; font.pixelSize: 12 * s; font.letterSpacing: 1 * s
                scale: pMa.containsMouse ? 1.1 : 1.0; Behavior on opacity { NumberAnimation { duration: 150 } }
                MouseArea { id: pMa; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onEntered: parent.opacity = 0.9; onExited: parent.opacity = 0.4; onClicked: { if (typeof sddm !== "undefined") sddm.powerOff() } }
            }
        }
    }

    // Action
    function doLogin() {
        if (typeof sddm !== "undefined") login.login(passwordField.text)
    }

    Connections {
        target: typeof sddm !== "undefined" ? sddm : null
        function onLoginFailed() { errorMessage.text = "ACCESS DENIED"; passwordField.text = ""; passwordField.focus = true; shakeAnim.start() }
    }

    SequentialAnimation {
        id: shakeAnim
        NumberAnimation { target: loginPanel; property: "anchors.rightMargin"; to: 50 * s; duration: 50 }
        NumberAnimation { target: loginPanel; property: "anchors.rightMargin"; to: 30 * s; duration: 50 }
        NumberAnimation { target: loginPanel; property: "anchors.rightMargin"; to: 45 * s; duration: 50 }
        NumberAnimation { target: loginPanel; property: "anchors.rightMargin"; to: 35 * s; duration: 50 }
        NumberAnimation { target: loginPanel; property: "anchors.rightMargin"; to: 40 * s; duration: 50 }
    }
}
