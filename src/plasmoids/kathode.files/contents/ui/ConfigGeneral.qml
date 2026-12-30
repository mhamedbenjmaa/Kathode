// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick.Controls as QQC2
import org.kde.kcmutils as KCM
import org.kde.kirigami as Kirigami

KCM.SimpleKCM {
    property alias cfg_showHidden: hidden.checked

    Kirigami.FormLayout {
        QQC2.CheckBox { id: hidden; text: i18n("Show hidden files") }
    }
}
