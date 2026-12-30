// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

// Panel caption: title on the left, live detail on the right, ticked rule below.
ColumnLayout {
    id: root
    property string title
    property string detail
    spacing: 3

    RowLayout {
        Layout.fillWidth: true
        Text {
            text: root.title.toUpperCase()
            textFormat: Text.PlainText
            color: Kirigami.Theme.highlightColor
            font.family: Kirigami.Theme.defaultFont.family
            font.pixelSize: Kirigami.Units.gridUnit * 0.7
            font.letterSpacing: 2
            font.bold: true
        }
        Text {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignRight
            elide: Text.ElideRight
            text: root.detail
            textFormat: Text.PlainText
            color: Kirigami.Theme.textColor
            opacity: 0.7
            font.family: Kirigami.Theme.fixedWidthFont.family
            font.pixelSize: Kirigami.Units.gridUnit * 0.62
        }
    }
    Item {
        Layout.fillWidth: true
        implicitHeight: 4
        Rectangle { width: parent.width; height: 1; color: Kirigami.Theme.highlightColor; opacity: 0.35 }
        Rectangle { width: 22; height: 2; color: Kirigami.Theme.highlightColor }
        Rectangle { width: 1; height: 4; anchors.right: parent.right; color: Kirigami.Theme.highlightColor }
    }
}
