// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    id: root
    twinFormLayouts: parentLayout
    property alias cfg_Spacing: spacing.value
    property alias cfg_Intensity: intensity.value
    property alias formLayout: root

    QQC2.SpinBox {
        id: spacing
        Kirigami.FormData.label: i18nd("plasma_wallpaper_kathode.wallpaper", "Grid spacing:")
        from: 16; to: 160; stepSize: 4
    }
    QQC2.Slider {
        id: intensity
        Kirigami.FormData.label: i18nd("plasma_wallpaper_kathode.wallpaper", "Line intensity:")
        from: 0; to: 100; stepSize: 5
    }
}
