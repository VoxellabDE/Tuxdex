import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.components as PlasmaComponents
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    // Answer of `tuxdex_metrics.py ping HOST` (3 pings)
    property var p: ({})
    // Only plain host names / IPs ever reach the command line
    readonly property string host: (Plasmoid.configuration.host || "1.1.1.1").replace(/[^A-Za-z0-9.:-]/g, "")
    readonly property string command: "python3 /usr/lib/tuxdex/tuxdex_metrics.py ping " + host
    readonly property bool hasValue: p.avg !== null && p.avg !== undefined
    readonly property color statusColor: {
        if (!hasValue) return Kirigami.Theme.negativeTextColor
        if (p.avg < Plasmoid.configuration.greenBelow) return Kirigami.Theme.positiveTextColor
        if (p.avg < Plasmoid.configuration.yellowBelow) return Kirigami.Theme.neutralTextColor
        return Kirigami.Theme.negativeTextColor
    }
    readonly property string valueText: hasValue ? Math.round(p.avg) + " ms" : (p.error ? "offline" : "…")
    readonly property string lossText: (p.loss !== null && p.loss !== undefined && p.loss > 0) ? "  " + Math.round(p.loss) + " % loss" : ""

    toolTipMainText: "Ping " + host
    toolTipSubText: hasValue
        ? "Ø " + p.avg + " ms (min " + p.min + ", max " + p.max + ", jitter " + p.jitter + ")" + lossText
        : (p.error || "measuring …")

    P5Support.DataSource {
        engine: "executable"
        connectedSources: [root.command]
        interval: Plasmoid.configuration.interval * 1000
        onNewData: function (source, data) {
            try {
                root.p = JSON.parse(data["stdout"])
            } catch (e) {
                // keep the previous value if one run fails
            }
        }
    }

    compactRepresentation: Item {
        implicitWidth: row.implicitWidth
        implicitHeight: row.implicitHeight
        Layout.minimumWidth: row.implicitWidth
        Layout.preferredWidth: row.implicitWidth
        Layout.minimumHeight: row.implicitHeight

        RowLayout {
            id: row
            anchors.centerIn: parent
            spacing: Kirigami.Units.smallSpacing
            Rectangle {
                width: Kirigami.Units.gridUnit * 0.7
                height: width
                radius: width / 2
                color: root.statusColor
                Layout.alignment: Qt.AlignVCenter
            }
            PlasmaComponents.Label {
                text: (Plasmoid.configuration.showHost ? root.host + " " : "") + root.valueText
                    + (Plasmoid.configuration.showLoss ? root.lossText : "")
                color: root.statusColor
            }
        }
        MouseArea {
            anchors.fill: parent
            onClicked: root.expanded = !root.expanded
        }
    }

    fullRepresentation: ColumnLayout {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 14
        spacing: Kirigami.Units.smallSpacing
        PlasmaComponents.Label { text: "Ping " + root.host; font.bold: true }
        PlasmaComponents.Label {
            text: root.valueText
            font.pointSize: Kirigami.Theme.defaultFont.pointSize * 2.2
            color: root.statusColor
        }
        PlasmaComponents.Label {
            visible: root.hasValue
            text: "min " + root.p.min + " ms · max " + root.p.max + " ms · jitter " + root.p.jitter + " ms"
            opacity: 0.7
        }
        PlasmaComponents.Label {
            visible: !root.hasValue && !!root.p.error
            text: root.p.error || ""
            opacity: 0.7
        }
        PlasmaComponents.Label {
            visible: root.lossText !== ""
            text: "Packet loss:" + root.lossText
            color: Kirigami.Theme.negativeTextColor
        }
    }
}
