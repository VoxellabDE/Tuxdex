import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.components as PlasmaComponents
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    // Answer of `tuxdex_metrics.py updates` (checkupdates – changes nothing on the system)
    property var u: ({count: 0, items: [], kernel: [], major: [], error: null})
    property int lastCount: 0
    readonly property string command: "python3 /usr/lib/tuxdex/tuxdex_metrics.py updates"
    readonly property int count: u.count || 0
    readonly property bool important: (u.kernel || []).length + (u.major || []).length > 0
    readonly property string summary: u.error ? u.error
        : (count === 0 ? "System is up to date" : count + (count === 1 ? " update available" : " updates available"))

    Plasmoid.icon: "preferences-desktop-notification-bell"
    toolTipMainText: "Tuxdex Updates"
    toolTipSubText: summary

    P5Support.DataSource {
        id: checker
        engine: "executable"
        connectedSources: [root.command]
        interval: Plasmoid.configuration.interval * 60000
        onNewData: function (source, data) {
            try {
                var parsed = JSON.parse(data["stdout"])
                root.u = parsed
                if (Plasmoid.configuration.notify && parsed.count > root.lastCount) {
                    launcher.run("notify-send -a Tuxdex -i software-update-available 'Tuxdex' '"
                                 + parsed.count + " updates available'")
                }
                root.lastCount = parsed.count
            } catch (e) {
                // keep the previous answer if one run fails
            }
        }
    }

    // Starts commands (Tuxdex, notifications) – each source is removed again after it has run
    P5Support.DataSource {
        id: launcher
        engine: "executable"
        function run(cmd) { connectSource(cmd) }
        onNewData: function (source, data) { disconnectSource(source) }
    }

    function checkNow() {
        checker.connectedSources = []
        checker.connectedSources = [root.command]
    }

    compactRepresentation: Item {
        id: compact
        // As large as the panel allows (a square), never smaller than a normal tray icon
        readonly property real side: Math.max(height, Kirigami.Units.iconSizes.medium)
        implicitWidth: side
        implicitHeight: side
        Layout.fillHeight: true
        Layout.minimumWidth: Kirigami.Units.iconSizes.medium
        Layout.preferredWidth: side
        Layout.minimumHeight: Kirigami.Units.iconSizes.medium

        Kirigami.Icon {
            anchors.centerIn: parent
            width: Math.min(parent.width, parent.height) * 0.92
            height: width
            source: Qt.resolvedUrl("bell.svg")
            isMask: true
            color: root.count > 0 ? (root.important ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.highlightColor)
                                  : Kirigami.Theme.textColor
            opacity: root.count > 0 ? 1.0 : 0.7
        }
        Rectangle {
            visible: Plasmoid.configuration.showBadge && root.count > 0
            anchors.right: parent.right
            anchors.top: parent.top
            width: Math.max(height, badgeText.implicitWidth + 6)
            height: Math.max(compact.side * 0.42, 12)
            radius: height / 2
            color: root.important ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.highlightColor
            Text {
                id: badgeText
                anchors.centerIn: parent
                text: root.count > 99 ? "99+" : root.count
                color: Kirigami.Theme.highlightedTextColor
                font.pixelSize: parent.height * 0.72
                font.bold: true
            }
        }
        MouseArea {
            anchors.fill: parent
            onClicked: root.expanded = !root.expanded
        }
    }

    fullRepresentation: ColumnLayout {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 18
        Layout.minimumHeight: Kirigami.Units.gridUnit * 10
        spacing: Kirigami.Units.smallSpacing

        PlasmaComponents.Label {
            text: root.summary
            font.bold: true
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
        }
        PlasmaComponents.Label {
            visible: root.important
            text: "Kernel/system or major updates are waiting – best updated manually in Tuxdex."
            color: Kirigami.Theme.negativeTextColor
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
        }
        Repeater {
            model: (root.u.items || []).slice(0, Plasmoid.configuration.listLength)
            delegate: RowLayout {
                Layout.fillWidth: true
                PlasmaComponents.Label {
                    text: modelData.name
                    elide: Text.ElideRight
                    Layout.fillWidth: true
                    color: modelData.kind ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.textColor
                }
                PlasmaComponents.Label {
                    text: modelData.old + " → " + modelData.new
                    opacity: 0.7
                }
            }
        }
        PlasmaComponents.Label {
            visible: root.count > Plasmoid.configuration.listLength
            text: "… and " + (root.count - Plasmoid.configuration.listLength) + " more"
            opacity: 0.7
        }
        Item { Layout.fillHeight: true }
        RowLayout {
            Layout.fillWidth: true
            PlasmaComponents.Button {
                text: "Open Tuxdex"
                icon.name: "system-software-update"
                onClicked: launcher.run("tuxdex")
            }
            PlasmaComponents.Button {
                text: "Check now"
                icon.name: "view-refresh"
                onClicked: root.checkNow()
            }
        }
    }
}
