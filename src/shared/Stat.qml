// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

// Small caption above a value.
ColumnLayout {
    id: root
    property string label
    property string value
    property color valueColor: Kirigami.Theme.textColor
    spacing: 0
    Layout.fillWidth: true
    Layout.preferredWidth: 1

    Text {
        Layout.fillWidth: true
        elide: Text.ElideRight
        text: root.label.toUpperCase()
        textFormat: Text.PlainText
        color: Kirigami.Theme.textColor
        opacity: 0.55
        font.family: Kirigami.Theme.defaultFont.family
        font.pixelSize: Kirigami.Units.gridUnit * 0.52
        font.letterSpacing: 1
    }
    Text {
        Layout.fillWidth: true
        elide: Text.ElideRight
        text: root.value
        textFormat: Text.PlainText
        color: root.valueColor
        font.family: Kirigami.Theme.fixedWidthFont.family
        font.pixelSize: Kirigami.Units.gridUnit * 0.72
    }
}
