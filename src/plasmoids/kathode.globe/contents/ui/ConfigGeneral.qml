// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kcmutils as KCM
import org.kde.kirigami as Kirigami

KCM.SimpleKCM {
    property alias cfg_rotate: rotate.checked
    property alias cfg_showTraffic: traffic.checked
    property alias cfg_showMarker: marker.checked
    property alias cfg_latitude: latitude.value
    property alias cfg_longitude: longitude.value

    Kirigami.FormLayout {
        QQC2.CheckBox { id: rotate; text: i18n("Rotate the globe") }
        QQC2.CheckBox { id: traffic; text: i18n("Show where my connections go") }
        QQC2.Label {
            Layout.maximumWidth: Kirigami.Units.gridUnit * 22
            wrapMode: Text.WordWrap
            font: Kirigami.Theme.smallFont
            textFormat: Text.StyledText
            text: i18n("Worked out on this computer; nothing is sent. Places are approximate. Your position comes from the time zone.")
                  + "<br><a href=\"https://db-ip.com\">" + i18n("IP Geolocation by DB-IP") + "</a>"
            onLinkActivated: link => Qt.openUrlExternally(link)
        }
        QQC2.CheckBox { id: marker; text: i18n("Set my position by hand") }
        QQC2.SpinBox { id: latitude; Kirigami.FormData.label: i18n("Latitude:"); from: -90; to: 90; enabled: marker.checked }
        QQC2.SpinBox { id: longitude; Kirigami.FormData.label: i18n("Longitude:"); from: -180; to: 180; enabled: marker.checked }
    }
}
