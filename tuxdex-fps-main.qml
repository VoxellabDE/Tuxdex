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
    readonly property string setupHint: "Steam launch option:\nMANGOHUD_CONFIG=output_folder=$HOME/.cache/tuxdex/mangohud,autostart_log=1,log_interval=500 mangohud %command%"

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
        Layout.minimumWidth: Kirigami.Units.gridUnit * 20
        spacing: Kirigami.Units.smallSpacing
        PlasmaComponents.Label {
            text: root.valueText
            font.pointSize: Kirigami.Theme.defaultFont.pointSize * 2.2
            color: root.statusColor
        }
        PlasmaComponents.Label {
            visible: !root.hasValue
            text: (root.f.error || "measuring …") + " – FPS are read from MangoHud logs. Add this launch option to your game:"
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            opacity: 0.8
        }
        PlasmaComponents.Label {
            visible: !root.hasValue
            text: root.setupHint
            wrapMode: Text.WrapAnywhere
            font.family: "monospace"
            Layout.fillWidth: true
        }
    }
}
