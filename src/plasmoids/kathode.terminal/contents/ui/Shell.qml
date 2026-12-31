// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QMLTermWidget
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid

// One shell. Loaded on demand, so the widget survives without QMLTermWidget.
FocusScope {
    id: root
    signal ended()
    signal newTab()
    signal switchTo(int index)
    property string fixedLabel
    property string process
    property bool started: false
    readonly property string label: fixedLabel || process.toUpperCase()
    function directory(): string { return session.currentDir; }

    function start(folder: string, name: string) {
        fixedLabel = name;
        session.initialWorkingDirectory = folder || "$HOME";
        launch.start();
    }
    // Wait for the layout to settle, so the shell starts at the right width.
    Timer {
        id: launch
        interval: 300
        onTriggered: {
            session.startShellProgram();
            root.started = true;
        }
    }
    function focusTerminal() { terminal.forceActiveFocus(); }
    // Unloading this item closes the session, which hangs up the shell.
    function hangUp() { root.ended(); }

    QMLTermWidget {
        id: terminal
        anchors.fill: parent
        focus: true
        font.family: Kirigami.Theme.fixedWidthFont.family
        font.pointSize: Plasmoid.configuration.fontSize
        colorScheme: "WhiteOnBlack"
        antialiasText: true
        enableBold: false // bold runs drift off the character grid; they stay brighter
        blinkingCursor: Kirigami.Units.longDuration > 1
        // The component only knows its own schemes: tint its picture instead.
        layer.enabled: true
        layer.effect: ShaderEffect {
            readonly property real amount: Plasmoid.configuration.tint / 100
            readonly property real backdrop: Plasmoid.configuration.backdrop / 100
            readonly property color tint: Qt.tint(Kirigami.Theme.highlightColor, Qt.alpha(Kirigami.Theme.textColor, 0.6))
            readonly property color ground: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(Kirigami.Theme.highlightColor, 0.07))
            fragmentShader: Qt.resolvedUrl("../shaders/terminal.frag.qsb")
        }
        // The component ignores focus on click; without it, Plasma sends typing to KRunner.
        PointHandler {
            acceptedButtons: Qt.LeftButton | Qt.MiddleButton | Qt.RightButton
            onActiveChanged: if (active) terminal.forceActiveFocus()
        }
        session: QMLTermSession {
            id: session
            shellProgram: "/bin/sh"
            // $1 is our zsh folder, or empty for the plain login shell.
            shellProgramArgs: ["-c",
                "export TERM=xterm-256color; unset COLORTERM; "
                // KDE's installer drops hidden files, and zsh only reads hidden ones: link them.
                + "d=\"$XDG_RUNTIME_DIR/kathode-zsh\"; "
                + "if [ -n \"$1\" ] && [ -r \"$1/zshrc\" ] && [ -n \"$XDG_RUNTIME_DIR\" ] && command -v zsh >/dev/null "
                + "&& mkdir -p \"$d\" && { [ \"$d/.zshrc\" -ef \"$1/zshrc\" ] || { "
                + "ln -sf \"$1/zshenv\" \"$d/.zshenv\" && ln -sf \"$1/kathode.zsh-theme\" \"$d/\" "
                + "&& ln -sf \"$1/zshrc\" \"$d/.zshrc\"; }; }; then "
                + "KATHODE_ZDOTDIR=\"${ZDOTDIR-}\" ZDOTDIR=\"$d\" exec zsh; fi; "
                + "exec \"${SHELL:-/bin/bash}\"",
                "kathode",
                Plasmoid.configuration.zshPrompt
                    ? decodeURIComponent(String(Qt.resolvedUrl("../zsh")).replace(/^file:\/\//, "")) : ""]
            onFinished: root.ended()
        }
    }
    Rectangle {
        readonly property int total: terminal.lines + terminal.scrollbarMaximum
        anchors.right: parent.right
        width: 2
        visible: terminal.scrollbarMaximum > 0
        height: Math.max(12, parent.height * terminal.lines / Math.max(1, total))
        y: (parent.height - height) * terminal.scrollbarCurrentValue / Math.max(1, terminal.scrollbarMaximum)
        color: Kirigami.Theme.highlightColor
        opacity: 0.5
    }
    Timer {
        interval: 1500
        running: true
        repeat: true
        triggeredOnStart: true
        onTriggered: {
            root.process = session.foregroundProcessName;
            // A shell killed by a signal does not emit finished().
            if (root.started && session.getShellPID() <= 0)
                root.ended();
        }
    }

    component Key: Shortcut { enabled: terminal.activeFocus; context: Qt.WindowShortcut }
    Key { sequence: "Ctrl+Shift+C"; onActivated: terminal.copyClipboard() }
    Key { sequence: "Ctrl+Shift+V"; onActivated: terminal.pasteClipboard() }
    Key { sequence: "Ctrl+Shift+T"; onActivated: root.newTab() }
    Key { sequence: "Ctrl+Shift+W"; onActivated: root.hangUp() }
    Instantiator {
        model: 5
        delegate: Key {
            required property int index
            sequence: "Ctrl+Shift+" + (index + 1)
            onActivated: root.switchTo(index)
        }
    }
}
