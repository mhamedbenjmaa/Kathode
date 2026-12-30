// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick.Controls as QQC2
import org.kde.kcmutils as KCM
import org.kde.kirigami as Kirigami

KCM.SimpleKCM {
    property alias cfg_fontSize: size.value
    property alias cfg_zshPrompt: zsh.checked
    property alias cfg_tint: tint.value
    property alias cfg_backdrop: backdrop.value

    Kirigami.FormLayout {
        QQC2.SpinBox { id: size; Kirigami.FormData.label: i18n("Font size:"); from: 6; to: 32 }
        QQC2.CheckBox { id: zsh; text: i18n("Use zsh with the Kathode prompt (new tabs)") }
        QQC2.Slider { id: tint; Kirigami.FormData.label: i18n("Theme tint:"); from: 0; to: 100; stepSize: 5 }
        QQC2.Slider { id: backdrop; Kirigami.FormData.label: i18n("Background opacity:"); from: 0; to: 100; stepSize: 5 }
    }
}
