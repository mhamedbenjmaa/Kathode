// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick.Controls as QQC2
import org.kde.kcmutils as KCM
import org.kde.kirigami as Kirigami

KCM.SimpleKCM {
    property alias cfg_showSeconds: seconds.checked
    property alias cfg_use12Hour: twelve.checked

    Kirigami.FormLayout {
        QQC2.CheckBox { id: seconds; text: i18n("Show seconds") }
        QQC2.CheckBox { id: twelve; text: i18n("Use a 12-hour clock") }
    }
}
