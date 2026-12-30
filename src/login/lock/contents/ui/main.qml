// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Window
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid

WallpaperItem {
    id: root
    Kirigami.Theme.inherit: false
    Kirigami.Theme.colorSet: Kirigami.Theme.View

    LoginScene {
        anchors.fill: parent
        accent: root.Kirigami.Theme.highlightColor
        ground: root.Kirigami.Theme.backgroundColor
    }

    // The lock screen blurs the wallpaper behind the password field, which wipes
    // out one-pixel lines. Hide only that blurred copy; if it cannot be found,
    // the standard blur stays. The password field itself is never touched.
    function blurredCopy(item) {
        if (!item)
            return null;
        if (item.factor !== undefined && item.mainStack !== undefined && item.alwaysShowClock !== undefined)
            return item;
        for (const child of item.children) {
            const found = blurredCopy(child);
            if (found)
                return found;
        }
        return null;
    }
    Timer {
        property int tries: 0
        interval: 100; repeat: true; running: tries < 50
        onTriggered: {
            const copy = root.blurredCopy(root.Window.contentItem);
            tries = copy ? 50 : tries + 1;
            if (copy)
                copy.visible = false;
        }
    }
}
