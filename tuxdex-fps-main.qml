import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.components as PlasmaComponents
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    // Answer of `tuxdex_metrics.py fps` (newest MangoHud log, only while a game is writing it)
    property var f: ({})
    readonly property string command: "python3 /usr/lib/tuxdex/tuxdex_metrics.py fps"
    readonly property bool hasValue: f.fps !== null && f.fps !== undefined
    readonly property color statusColor: {
        if (!hasValue) return Kirigami.Theme.disabledTextColor
        if (f.fps >= Plasmoid.configuration.greenAbove) return Kirigami.Theme.positiveTextColor
        if (f.fps >= Plasmoid.configuration.yellowAbove) return Kirigami.Theme.neutralTextColor
        return Kirigami.Theme.negativeTextColor
    }
    readonly property string valueText: hasValue
        ? f.fps + " FPS" + (Plasmoid.configuration.showFrametime && f.frametime ? "  " + Math.round(f.frametime * 10) / 10 + " ms" : "")
        : "– FPS"
    property string setupMessage: ""

    toolTipMainText: "Tuxdex FPS"
    toolTipSubText: hasValue ? valueText : (f.error || "measuring …")

    P5Support.DataSource {
        engine: "executable"
        connectedSources: [root.command]
        interval: Plasmoid.configuration.interval * 1000
        onNewData: function (source, data) {
            try {
                root.f = JSON.parse(data["stdout"])
            } catch (e) {
                // keep the previous value if one run fails
            }
        }
    }

    // Runs a command (MangoHud setup) – the source is removed again after it has run
    P5Support.DataSource {
        id: launcher
        engine: "executable"
        function run(cmd) { connectSource(cmd) }
        onNewData: function (source, data) {
            disconnectSource(source)
            try {
                var r = JSON.parse(data["stdout"])
                root.setupMessage = r.ok ? "Done – MangoHud now writes a log for every game. Restart the game." : ("Failed: " + r.error)
            } catch (e) {
                root.setupMessage = "Failed."
            }
        }
    }

    compactRepresentation: Item {
        visible: !(Plasmoid.configuration.hideWhenIdle && !root.hasValue)
        implicitWidth: label.implicitWidth
        implicitHeight: label.implicitHeight
        Layout.minimumWidth: label.implicitWidth
        Layout.preferredWidth: label.implicitWidth
        Layout.minimumHeight: label.implicitHeight

        PlasmaComponents.Label {
            id: label
            anchors.centerIn: parent
            text: root.valueText
            color: root.statusColor
        }
        MouseArea {
            anchors.fill: parent
            onClicked: root.expanded = !root.expanded
        }
    }

    fullRepresentation: ColumnLayout {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 14
        Layout.minimumHeight: Kirigami.Units.gridUnit * 6
        spacing: Kirigami.Units.smallSpacing

        // Always visible on the desktop: big value (or "– FPS" while no game runs)
        PlasmaComponents.Label {
            text: root.valueText
            font.pointSize: Kirigami.Theme.defaultFont.pointSize * 2.6
            font.bold: true
            color: root.statusColor
            Layout.alignment: Qt.AlignHCenter
        }
        PlasmaComponents.Label {
            text: root.hasValue ? "Game running" : (root.f.error || "measuring …")
            opacity: 0.7
            Layout.alignment: Qt.AlignHCenter
        }
        PlasmaComponents.Button {
            visible: !root.hasValue
            text: "Set up MangoHud for all games"
            icon.name: "configure"
            Layout.alignment: Qt.AlignHCenter
            onClicked: launcher.run("python3 /usr/lib/tuxdex/tuxdex_metrics.py setup-mangohud")
        }
        PlasmaComponents.Label {
            visible: root.setupMessage !== ""
            text: root.setupMessage
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
        }
        PlasmaComponents.Label {
            visible: !root.hasValue
            text: "Needs the package mangohud. Start games with  mangohud %command%  (Steam) or  mangohud ./game."
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            opacity: 0.7
        }
    }
}
