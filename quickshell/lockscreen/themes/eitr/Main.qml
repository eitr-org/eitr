import Eitr as Eitr
import QtQuick
import LockscreenComponents

Item {
    id: root

    readonly property var auth: typeof sddm !== "undefined" ? sddm : null
    readonly property var users: typeof userModel !== "undefined" ? userModel : null
    readonly property var sessions: typeof sessionModel !== "undefined" ? sessionModel : null
    readonly property var keyboardState: typeof keyboard !== "undefined" ? keyboard : null
    readonly property var settings: config
    readonly property real unit: Math.min(width / 1080, height / 1080, 1.5)
    readonly property bool light: settings.themeMode === "light"
    // Pure black on dark themes: the aurora and runes glow over it, and OLED pixels stay off.
    readonly property color ground: light ? (settings.backgroundColor || "#f2ecdf") : "#000000"
    readonly property color ink: settings.foreground || (light ? "#292521" : "#f2ecdf")
    readonly property color accent: settings.accent || "#a3bd79"
    readonly property color muted: settings.muted || (light ? "#625b53" : "#a99b90")
    readonly property color alert: settings.alert || (light ? "#b3261e" : "#ff6b6b")
    // Set by a wrong password; cleared as soon as the user types again.
    property bool failed: false
    readonly property bool motion: visible && settings.reduceMotion !== true
    // The wordmark is filled with the current theme's accent, still.
    readonly property var wordmarkFill: [accent, accent, accent, accent, accent, accent, accent]
    // A green northern-lights sky on every theme: the wallpaper's lime and green at
    // the foot, rising through teal to a little violet instead of magenta.
    readonly property var sky: ["#c2ee5a", "#3fe39a", "#2fd6b0", "#6f7fe0"]
    property date now: new Date()
    property real elapsed: 0
    property real ringAngle: 0
    Component.onCompleted: ringAngle = now.getSeconds() * 6
    signal previewFinished()
    function dismissPreview() { previewFinished(); }
    function submit() {
        if (typeof isLockPreview !== "undefined" && isLockPreview) { dismissPreview(); return; }
        const value = password.text;
        password.text = "";
        feedback.message = "";
        login.login(value);
    }
    // The live wallpaper's pace: smooth curtains and twinkling.
    Timer { interval: 50; running: root.motion; repeat: true; onTriggered: root.elapsed += interval / 1000 }
    Timer {
        interval: 1000; running: root.visible; repeat: true
        onTriggered: {
            root.now = new Date();
            const advance = (root.now.getSeconds() - Math.round(root.ringAngle / 6) % 60 + 60) % 60;
            root.ringAngle += advance * 6;
        }
    }
    onActiveFocusChanged: if (activeFocus) password.forceActiveFocus()
    LoginController {
        id: login
        onUserIndexChanged: password.text = ""
        sddm: root.auth; userModel: root.users; sessionModel: root.sessions; keyboard: root.keyboardState
        onLoginFailed: {
            // A lockout after too many attempts refuses even the right password, so it
            // gets its own label, with the system's explanation below the field.
            feedback.message = login.failureMessage ? Eitr.I18n.tr("Can't unlock yet")
                : login.failures > 1 ? Eitr.I18n.tr("Wrong password · attempt %1", [login.failures])
                : Eitr.I18n.tr("Wrong password. Try again.");
            root.failed = true;
            password.text = "";
            password.forceActiveFocus();
            if (root.settings.reduceMotion !== true) shakeAnimation.restart();
        }
        onLoginSucceeded: { password.text = ""; feedback.message = ""; root.failed = false; }
    }
    Item {
        id: scene
        width: root.width; height: root.height
        Item {
            width: root.width; height: root.height
            Rectangle { anchors.fill: parent; color: root.ground }
            Stars {
                anchors.fill: parent
                visible: !root.light
                time: root.elapsed
                twinkle: root.settings.reduceMotion !== true
            }
            Aurora {
                objectName: "eitrAurora"
                anchors.fill: parent
                // Twice the wallpaper's drift: the lockscreen's sky is the whole picture.
                time: root.elapsed * 2
                light: root.light
                palette: root.sky
            }
            Column {
                anchors.centerIn: parent
                width: Math.min(root.width * 0.82, 480 * root.unit)
                spacing: 30 * root.unit
                Item {
                    width: 410 * root.unit; height: width
                    anchors.horizontalCenter: parent.horizontalCenter
                    Rectangle {
                        anchors.centerIn: parent
                        width: parent.width * 0.97; height: width; radius: width / 2
                        color: Qt.alpha(root.ground, root.light ? 0.55 : 0.42)
                    }
                    // The boot splash's ring (distro/plymouth/eitr/export.py): the 24 Elder
                    // Futhark runes in Noto Sans Runic and runestone gold with a soft glow,
                    // drawn as text so they stay sharp at every angle. It ticks once a second.
                    RuneRing {
                        anchors.fill: parent
                        gold: root.light ? "#8a6431" : "#c4914f"
                        glow: !root.light
                        rotation: root.ringAngle
                        Behavior on rotation { NumberAnimation { duration: root.settings.reduceMotion === true ? 0 : 160; easing.type: Easing.OutCubic } }
                    }
                    Brand {
                        anchors.centerIn: parent
                        width: parent.width * 0.65; height: width * 310.36 / 710.41
                        artwork: Qt.resolvedUrl("wordmark.svg")
                        spectrum: root.wordmarkFill
                    }
                }
        NorseClock {
            anchors.horizontalCenter: parent.horizontalCenter
            text: Qt.formatDateTime(root.now, root.settings.clock === "12h" ? "h:mm AP" : "HH:mm")
            color: root.ink
            glyphHeight: 62 * root.unit
        }
        // The password card, after Material's: a header, the field with the message
        // inside it, and the Unlock button; Restart, Shut Down and Sleep sit below it.
        Rectangle {
            id: card
            width: parent.width; height: cardContent.implicitHeight + 40 * root.unit
            radius: 32 * root.unit
            color: Qt.alpha(root.ink, root.light ? 0.06 : 0.05)
            border.color: Qt.alpha(root.ink, 0.1)
            Column {
                id: cardContent
                anchors.fill: parent; anchors.margins: 20 * root.unit
                spacing: 14 * root.unit
                // Who is signing in: their picture (or initial) and name. On a login screen
                // with several accounts the arrows, or Ctrl+Left/Right, switch between them.
                Item {
                    objectName: "eitrUserHeader"
                    width: parent.width; height: 48 * root.unit
                    Eitr.Avatar {
                        id: avatar
                        anchors.left: parent.left; anchors.verticalCenter: parent.verticalCenter
                        size: 48 * root.unit
                        source: login.userIcon
                        initial: (login.userName || "?").charAt(0).toUpperCase()
                        accent: root.accent; background: root.ground
                    }
                    Column {
                        anchors.left: avatar.right; anchors.leftMargin: 14 * root.unit
                        anchors.right: userArrows.visible ? userArrows.left : parent.right; anchors.rightMargin: 10 * root.unit
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 3 * root.unit
                        Text {
                            width: parent.width; elide: Text.ElideRight
                            text: login.userName
                            color: root.ink
                            font.family: "JetBrainsMono Nerd Font"; font.pixelSize: 16 * root.unit; font.bold: true
                        }
                        Row {
                            spacing: 6 * root.unit
                            Text {
                                anchors.verticalCenter: parent.verticalCenter
                                text: login.isQuickshell ? "\u{F033E}" : "\u{F0004}"; color: root.muted
                                font.family: "JetBrainsMono Nerd Font"; font.pixelSize: 11 * root.unit
                            }
                            Text {
                                anchors.verticalCenter: parent.verticalCenter
                                text: (login.isQuickshell ? Eitr.I18n.tr("Locked") : login.canPickUser
                                    ? Eitr.I18n.tr("%1 of %2", [login.userIndex + 1, login.userCount]) : Eitr.I18n.tr("Sign in")).toUpperCase()
                                color: root.muted
                                font.family: "JetBrainsMono Nerd Font"; font.pixelSize: 10 * root.unit
                                font.bold: true; font.letterSpacing: 1.5 * root.unit
                            }
                        }
                    }
                    Row {
                        id: userArrows
                        objectName: "userPicker"
                        readonly property var controller: login
                        visible: login.canPickUser
                        anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter
                        spacing: 8 * root.unit
                        Repeater {
                            model: [{glyph: "\u{F0141}", step: -1}, {glyph: "\u{F0142}", step: 1}]
                            Rectangle {
                                required property var modelData
                                width: 36 * root.unit; height: width; radius: width / 2
                                color: arrowMouse.containsMouse ? Qt.alpha(root.ink, 0.14) : Qt.alpha(root.ink, 0.07)
                                Text {
                                    anchors.centerIn: parent; text: parent.modelData.glyph; color: root.ink
                                    font.family: "JetBrainsMono Nerd Font"; font.pixelSize: 18 * root.unit
                                }
                                MouseArea {
                                    id: arrowMouse
                                    anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                                    onClicked: login.cycleUser(parent.modelData.step)
                                }
                            }
                        }
                    }
                    Shortcut { sequence: "Ctrl+Right"; enabled: login.canPickUser; onActivated: login.cycleUser() }
                    Shortcut { sequence: "Ctrl+Left"; enabled: login.canPickUser; onActivated: login.cycleUser(-1) }
                }
                Rectangle {
                    id: field
                    // The disk-unlock field's pill; red with the message inside after a wrong password.
                    width: parent.width - passwordControls.outerWidth; height: 56 * root.unit; radius: height / 2
                    color: root.failed ? Qt.alpha(root.alert, 0.14) : Qt.alpha(root.ground, root.light ? 0.55 : 0.5)
                    border.color: root.failed ? root.alert : password.activeFocus ? root.accent : Qt.alpha(root.ink, 0.18)
                    border.width: (root.failed || password.activeFocus ? 2 : 1) * root.unit
                    Behavior on color { ColorAnimation { duration: 180 } }
                    Behavior on border.color { ColorAnimation { duration: 180 } }
                    // Each carved rune jolts the field and flares its border; a wrong password shakes it.
                    property real jolt: 0
                    property real shake: 0
                    transform: Translate { x: (field.jolt * 5 + field.shake * 16) * root.unit; y: Math.abs(field.jolt) * 2 * root.unit }
                    Rectangle {
                        id: flare
                        anchors.fill: parent; radius: parent.radius
                        color: "transparent"; border.width: 2 * root.unit
                        border.color: root.light ? "#8a6431" : "#ffcf7a"; opacity: 0
                    }
                    SequentialAnimation {
                        id: joltAnimation
                        ParallelAnimation {
                            NumberAnimation { target: flare; property: "opacity"; from: 0.9; to: 0; duration: 320; easing.type: Easing.OutQuad }
                            SequentialAnimation {
                                NumberAnimation { target: field; property: "jolt"; to: 1; duration: 35 }
                                NumberAnimation { target: field; property: "jolt"; to: -0.7; duration: 45 }
                                NumberAnimation { target: field; property: "jolt"; to: 0.35; duration: 45 }
                                NumberAnimation { target: field; property: "jolt"; to: 0; duration: 60; easing.type: Easing.OutQuad }
                            }
                        }
                    }
                    SequentialAnimation {
                        id: shakeAnimation
                        NumberAnimation { target: field; property: "shake"; to: 1; duration: 50 }
                        NumberAnimation { target: field; property: "shake"; to: -0.9; duration: 70 }
                        NumberAnimation { target: field; property: "shake"; to: 0.6; duration: 70 }
                        NumberAnimation { target: field; property: "shake"; to: -0.3; duration: 70 }
                        NumberAnimation { target: field; property: "shake"; to: 0; duration: 80; easing.type: Easing.OutQuad }
                    }
                    Text {
                        id: feedback
                        objectName: "eitrFeedback"
                        // The empty field's label: what to do, that the password is being
                        // checked, or why the last attempt failed.
                        property string message: ""
                        anchors.fill: parent; anchors.leftMargin: passwordControls.rightReserve; anchors.rightMargin: passwordControls.rightReserve
                        visible: password.text.length === 0
                        horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; elide: Text.ElideRight
                        text: (login.checking ? Eitr.I18n.tr("Checking…") : message || Eitr.I18n.tr("Password")).toUpperCase()
                        color: message && !login.checking ? root.alert : root.muted
                        font.family: "JetBrainsMono Nerd Font"; font.pixelSize: 12 * root.unit
                        font.bold: true; font.letterSpacing: 1.5 * root.unit
                    }
                    TextInput {
                        id: password
                        objectName: "eitrPassword"
                        anchors.fill: parent; anchors.leftMargin: 30 * root.unit; anchors.rightMargin: passwordControls.rightReserve
                        verticalAlignment: TextInput.AlignVCenter; echoMode: TextInput.Password
                        // The typed characters stay hidden unless revealed by the eye button; CarvedRunes shows one rune per character instead.
                        font.family: "JetBrainsMono Nerd Font"; font.pixelSize: 18 * root.unit
                        color: passwordControls.revealed ? root.ink : "transparent"; selectionColor: "transparent"
                        selectedTextColor: "transparent"
                        cursorDelegate: Rectangle { width: 2 * root.unit; color: root.accent; visible: password.activeFocus && passwordControls.revealed }
                        focus: true; selectByMouse: false
                        // No selection: every edit is a plain insert or delete at the caret.
                        onSelectedTextChanged: if (selectedText.length) deselect()
                        Keys.onPressed: event => {
                            if (passwordControls.handleKey(event)) return;
                            if (event.key === Qt.Key_Backspace || event.key === Qt.Key_Delete) {
                                carved.deleteRune(event.key === Qt.Key_Backspace);
                                event.accepted = true;
                            }
                        }
                        onAccepted: root.submit()
                        onTextChanged: if (text.length) root.failed = false
                    }
                    CarvedRunes {
                        id: carved
                        objectName: "eitrCarvedRunes"
                        visible: !passwordControls.revealed
                        anchors.fill: password
                        input: password
                        gold: root.light ? "#8a6431" : "#c4914f"
                        caret: password.activeFocus ? root.accent : "transparent"
                        size: 23 * root.unit
                        animated: root.settings.reduceMotion !== true
                        onStruck: joltAnimation.restart()
                    }
                    PasswordControls {
                        id: passwordControls
                        controller: login; input: password; unit: root.unit
                        ink: root.ink; surface: Qt.alpha(root.ground, root.light ? 0.55 : 0.42)
                        borderColor: root.muted; cornerRadius: field.radius
                        rightOffset: 8 * root.unit
                    }
                }
                Text {
                    width: parent.width
                    visible: text.length > 0 && !login.checking && root.failed
                    text: login.failureMessage
                    horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap
                    color: root.alert
                    font.family: "JetBrainsMono Nerd Font"; font.pixelSize: 12 * root.unit
                }
                Rectangle {
                    width: parent.width; height: 46 * root.unit; radius: height / 2
                    color: unlockMouse.pressed ? Qt.alpha(root.accent, 0.4) : unlockMouse.containsMouse ? Qt.alpha(root.accent, 0.32) : Qt.alpha(root.accent, 0.22)
                    Behavior on color { ColorAnimation { duration: 150 } }
                    Text {
                        anchors.centerIn: parent
                        text: Eitr.I18n.tr("Unlock").toUpperCase() + "  \u2192"
                        color: root.light ? root.ink : root.accent
                        font.family: "JetBrainsMono Nerd Font"; font.pixelSize: 13 * root.unit
                        font.bold: true; font.letterSpacing: 1.5 * root.unit
                    }
                    MouseArea { id: unlockMouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: root.submit() }
                }
            }
        }
        PowerTiles {
            width: parent.width
            unit: root.unit
            auth: root.auth
            locked: login.isQuickshell
            tile: Qt.alpha(root.ink, root.light ? 0.06 : 0.05)
            tileHover: Qt.alpha(root.ink, root.light ? 0.12 : 0.1)
            circle: Qt.alpha(root.accent, 0.2)
            title: root.ink; caption: root.muted; alert: root.alert
        }
        Row {
            anchors.horizontalCenter: parent.horizontalCenter; spacing: 20 * root.unit
            visible: !login.isQuickshell
            Text { visible: !login.canPickUser; text: login.userName; color: root.muted; MouseArea { anchors.fill: parent; onClicked: login.cycleUser() } }
            Text { text: login.sessionName; color: root.muted; MouseArea { anchors.fill: parent; onClicked: login.cycleSession() } }
        }
            }
        }
    }
}
