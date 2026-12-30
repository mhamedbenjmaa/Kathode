// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid
import QtCore
import Qt.labs.folderlistmodel
import QtQuick.Controls as QQC2

PlasmoidItem {
    id: root
    readonly property bool inPanel: Plasmoid.formFactor === PlasmaCore.Types.Horizontal
                                 || Plasmoid.formFactor === PlasmaCore.Types.Vertical
    Plasmoid.icon: "folder"
    Plasmoid.backgroundHints: PlasmaCore.Types.DefaultBackground | PlasmaCore.Types.ConfigurableBackground
    preferredRepresentation: inPanel ? compactRepresentation : fullRepresentation

    fullRepresentation: ColumnLayout {
        id: view
        Boot { target: view; title: i18n("Files"); order: 3; active: !root.inPanel }
        Layout.minimumWidth: Kirigami.Units.gridUnit * 14
        Layout.minimumHeight: Kirigami.Units.gridUnit * 8
        Layout.preferredWidth: Kirigami.Units.gridUnit * 30
        Layout.preferredHeight: Kirigami.Units.gridUnit * 8
        spacing: Kirigami.Units.smallSpacing * 2

        readonly property url home: StandardPaths.writableLocation(StandardPaths.HomeLocation)
        readonly property bool atRoot: String(files.folder) === "file:///"

        readonly property var folderIcons: {
            const found = {};
            for (const [place, icon] of [[StandardPaths.DesktopLocation, "user-desktop"], [StandardPaths.DocumentsLocation, "folder-documents"],
                    [StandardPaths.DownloadLocation, "folder-download"], [StandardPaths.MusicLocation, "folder-music"],
                    [StandardPaths.PicturesLocation, "folder-pictures"], [StandardPaths.MoviesLocation, "folder-videos"],
                    [StandardPaths.TemplatesLocation, "folder-templates"], [StandardPaths.PublicShareLocation, "folder-publicshare"]]) {
                const path = String(StandardPaths.writableLocation(place));
                // A missing folder may point back to home.
                if (path && path !== String(home))
                    found[path] = icon;
            }
            return found;
        }
        readonly property var fileIcons: [
            [/\.(png|jpe?g|gif|webp|svg|bmp|tiff?|avif|jxl|heic)$/i, "image-png"],
            [/\.(mp3|ogg|oga|opus|flac|wav|m4a|aac)$/i, "audio-mpeg"],
            [/\.(mp4|mkv|webm|avi|mov|mpe?g|m4v)$/i, "video-mp4"],
            [/\.(zip|tar|gz|tgz|xz|bz2|zst|7z|rar|rpm|deb)$/i, "application-zip"],
            [/\.(iso|img)$/i, "application-x-cd-image"],
            [/\.(pdf|epub|ps)$/i, "application-pdf"],
            [/\.(odt|docx?|rtf|md)$/i, "text-markdown"],
            [/\.(ods|xlsx?|csv)$/i, "text-csv"],
            [/\.(odp|pptx?)$/i, "application-vnd.oasis.opendocument.presentation"],
            [/\.(sh|bash|zsh|fish)$/i, "application-x-shellscript"],
            [/\.(py|js|ts|c|h|cc|cpp|hpp|rs|go|java|qml|json|ya?ml|toml|css|php|rb|lua)$/i, "text-x-python"],
            [/\.(html?|xml)$/i, "text-html"]
        ]
        function iconFor(name: string, url: url, folder: bool): string {
            if (folder)
                return folderIcons[String(url)] ?? "folder";
            return fileIcons.find(e => e[0].test(name))?.[1] ?? "text-plain";
        }

        FolderListModel {
            id: files
            folder: view.home
            showDirsFirst: true
            showHidden: Plasmoid.configuration.showHidden
            nameFilters: ["*"]
        }

        RowLayout {
            Layout.fillWidth: true
            Header {
                Layout.fillWidth: true
                title: i18n("Files")
                detail: {
                    const path = decodeURIComponent(String(files.folder).replace(/^file:\/\//, ""));
                    const base = decodeURIComponent(String(view.home).replace(/^file:\/\//, ""));
                    return path === base || path.startsWith(base + "/") ? "~" + path.slice(base.length) : path;
                }
            }
            component Tool: QQC2.ToolButton {
                display: QQC2.AbstractButton.IconOnly
                icon.width: Kirigami.Units.iconSizes.small
                icon.height: Kirigami.Units.iconSizes.small
                QQC2.ToolTip.text: text
                QQC2.ToolTip.visible: hovered
                QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay
            }
            Tool { icon.name: "go-up-symbolic"; text: i18n("Parent folder"); enabled: !view.atRoot; onClicked: files.folder = files.parentFolder }
            Tool { icon.name: "go-home-symbolic"; text: i18n("Home"); onClicked: files.folder = view.home }
            Tool { icon.name: "system-file-manager-symbolic"; text: i18n("Open in file manager"); onClicked: Qt.openUrlExternally(files.folder) }
        }

        GridView {
            id: grid
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            readonly property real tile: Kirigami.Units.gridUnit * 5
            cellWidth: width / Math.max(1, Math.floor(width / tile))
            cellHeight: Kirigami.Units.gridUnit * 3.8
            model: files
            QQC2.ScrollBar.vertical: QQC2.ScrollBar {}

            Text {
                anchors.centerIn: parent
                visible: files.status === FolderListModel.Ready && files.count === 0
                text: i18n("Empty folder")
                color: Kirigami.Theme.textColor
                opacity: 0.6
                font.family: Kirigami.Theme.fixedWidthFont.family
                font.pixelSize: Kirigami.Units.gridUnit * 0.7
            }
            delegate: Item {
                id: entry
                required property string fileName
                required property url fileUrl
                required property bool fileIsDir
                width: grid.cellWidth
                height: grid.cellHeight
                function activate() {
                    if (fileIsDir) files.folder = fileUrl;
                    else Qt.openUrlExternally(fileUrl);
                }
                Accessible.role: Accessible.Button
                Accessible.name: fileName
                Accessible.onPressAction: activate()

                Rectangle {
                    anchors.fill: parent
                    anchors.margins: 2
                    visible: mouse.containsMouse
                    color: Qt.alpha(Kirigami.Theme.highlightColor, 0.14)
                    border.color: Qt.alpha(Kirigami.Theme.highlightColor, 0.6)
                }
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 5
                    spacing: 2
                    Kirigami.Icon {
                        Layout.alignment: Qt.AlignHCenter
                        Layout.preferredWidth: Kirigami.Units.iconSizes.medium
                        Layout.preferredHeight: Kirigami.Units.iconSizes.medium
                        source: view.iconFor(entry.fileName, entry.fileUrl, entry.fileIsDir)
                        fallback: entry.fileIsDir ? "folder" : "text-plain"
                    }
                    Text {
                        Layout.fillWidth: true
                        horizontalAlignment: Text.AlignHCenter
                        elide: Text.ElideMiddle
                        text: entry.fileName
                        textFormat: Text.PlainText
                        color: Kirigami.Theme.textColor
                        font.family: Kirigami.Theme.fixedWidthFont.family
                        font.pixelSize: Kirigami.Units.gridUnit * 0.56
                    }
                }
                MouseArea {
                    id: mouse
                    anchors.fill: parent
                    hoverEnabled: true
                    // Follows Plasma's single or double click setting.
                    onClicked: if (Application.styleHints.singleClickActivation) entry.activate()
                    // Act on release: opening a folder destroys this item, and Plasma
                    // would take a press without a release for "hold to edit".
                    property bool armed: false
                    onDoubleClicked: armed = !Application.styleHints.singleClickActivation
                    onCanceled: armed = false
                    onReleased: if (armed) { armed = false; Qt.callLater(entry.activate); }
                }
            }
        }
    }
}
