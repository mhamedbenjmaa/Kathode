// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Window
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid

WallpaperItem {
    id: root

    // The login program blurs the wallpaper behind its form, which wipes out
    // one-pixel lines. Sit above the blur.
    Item {
        parent: root.Window.contentItem ?? root
        anchors.fill: parent
        z: 1000
        Kirigami.Theme.inherit: false
        Kirigami.Theme.colorSet: Kirigami.Theme.View

        LoginScene {
            anchors.fill: parent
            accent: parent.Kirigami.Theme.highlightColor
            ground: parent.Kirigami.Theme.backgroundColor
        }
    }
}
