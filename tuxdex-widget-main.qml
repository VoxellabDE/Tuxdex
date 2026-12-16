import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PlasmaComponents
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    // Last measurement from tuxdex_metrics.py (JSON); empty until the first answer arrives
    property var m: ({})
    readonly property string command: "python3 /usr/lib/tuxdex/tuxdex_metrics.py"
    readonly property bool vertical: Plasmoid.formFactor === PlasmaCore.Types.Vertical
    readonly property var rows: buildRows(m, Plasmoid.configuration)

    toolTipMainText: "Tuxdex Monitor"
    toolTipSubText: rows.map(function (r) { return r.label + ": " + r.text }).join("\n")

    function warn(row) {
        var limit = Plasmoid.configuration.warnAbove
        return limit > 0 && row.value !== null && row.value !== undefined && row.value >= limit
    }
    function pct(v) { return (v === null || v === undefined) ? "–" : Math.round(v) + " %" }
    function deg(v) { return (v === null || v === undefined) ? "–" : Math.round(v) + " °C" }
    function rate(b) {
        if (b === null || b === undefined) return "–"
        if (b >= 1048576) return (b / 1048576).toFixed(1) + " MB/s"
        return Math.round(b / 1024) + " kB/s"
    }

    function buildRows(m, c) {
        var r = []
        var cpu = m.cpu || {}, mem = m.memory || {}, gpu = m.gpu || null, net = m.net || {}
        if (c.showCpu) r.push({label: "CPU", text: pct(cpu.percent), value: cpu.percent})
        if (c.showCpuTemp) r.push({label: "CPU °C", text: deg(cpu.temp), value: cpu.temp})
        if (c.showRam) r.push({label: "RAM", text: pct(mem.used_percent), value: mem.used_percent})
        if (c.showGpu) r.push({label: "GPU", text: gpu ? pct(gpu.percent) : "–", value: gpu ? gpu.percent : null})
        if (c.showGpuTemp) r.push({label: "GPU °C", text: gpu ? deg(gpu.temp) : "–", value: gpu ? gpu.temp : null})
        if (c.showVram) {
            var t = gpu && gpu.vram_used_gb !== null && gpu.vram_used_gb !== undefined
                ? gpu.vram_used_gb + " / " + gpu.vram_total_gb + " GB" : "–"
            r.push({label: "VRAM", text: t, value: gpu && gpu.vram_total_gb ? 100 * gpu.vram_used_gb / gpu.vram_total_gb : null})
        }
        if (c.showPower) {
            var pw = m.power
            var pwText = (pw && pw.total !== null && pw.total !== undefined)
                ? pw.total.toFixed(1) + " W" + (pw.source === "estimate" ? " ~" : "") : "–"
            r.push({label: "Power", text: pwText, value: null})
        }
        if (c.showBattery) {
            var b = m.battery
            r.push({label: "Battery", text: b ? Math.round(b.percent) + " %" + (b.charging ? " ⚡" : "") : "–",
                    value: b ? 100 - b.percent : null, plain: true})
        }
        if (c.showFan) r.push({label: "Fan", text: (m.fan === null || m.fan === undefined) ? "–" : m.fan + " rpm", value: null})
        if (c.showNet) r.push({label: "Net", text: "↓ " + rate(net.down) + "  ↑ " + rate(net.up), value: null})
        return r
    }

    P5Support.DataSource {
        engine: "executable"
        connectedSources: [root.command]
        interval: Plasmoid.configuration.interval * 1000
        onNewData: function (source, data) {
            try {
                root.m = JSON.parse(data["stdout"])
            } catch (e) {
                // keep the previous values if one run fails
            }
        }
    }

    // Panel: compact labels, e.g. "CPU 12 %  RAM 40 %  GPU 5 %"
    compactRepresentation: Item {
        id: compact
        implicitWidth: grid.implicitWidth
        implicitHeight: grid.implicitHeight
        Layout.minimumWidth: grid.implicitWidth
        Layout.preferredWidth: grid.implicitWidth
        Layout.minimumHeight: grid.implicitHeight
        Layout.preferredHeight: grid.implicitHeight

        GridLayout {
            id: grid
            anchors.centerIn: parent
            rows: root.vertical ? Math.max(1, root.rows.length) : 1
            columns: root.vertical ? 1 : Math.max(1, root.rows.length)
            columnSpacing: Kirigami.Units.largeSpacing
            rowSpacing: Kirigami.Units.smallSpacing
            Repeater {
                model: root.rows
                delegate: PlasmaComponents.Label {
                    text: (Plasmoid.configuration.showLabels ? modelData.label + " " : "") + modelData.text
                    font.pointSize: Kirigami.Theme.defaultFont.pointSize * Plasmoid.configuration.fontScale / 100
                    color: root.warn(modelData) ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.textColor
                    Layout.alignment: Qt.AlignVCenter
                }
            }
            // Nothing selected or no answer yet: keep a visible placeholder so the widget can be found in edit mode
            PlasmaComponents.Label {
                visible: root.rows.length === 0
                text: "Tuxdex"
            }
        }
        MouseArea {
            anchors.fill: parent
            onClicked: root.expanded = !root.expanded
        }
    }

    // Popup / desktop: one line per value with a bar
    fullRepresentation: ColumnLayout {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 14
        spacing: Kirigami.Units.smallSpacing
        Repeater {
            model: root.rows
            delegate: ColumnLayout {
                Layout.fillWidth: true
                spacing: 0
                RowLayout {
                    Layout.fillWidth: true
                    PlasmaComponents.Label {
                        text: modelData.label
                        font.pointSize: Kirigami.Theme.defaultFont.pointSize * Plasmoid.configuration.fontScale / 100
                        Layout.fillWidth: true
                    }
                    PlasmaComponents.Label {
                        text: modelData.text
                        font.bold: true
                        font.pointSize: Kirigami.Theme.defaultFont.pointSize * Plasmoid.configuration.fontScale / 100
                        color: root.warn(modelData) ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.textColor
                    }
                }
                PlasmaComponents.ProgressBar {
                    Layout.fillWidth: true
                    from: 0
                    to: 100
                    value: modelData.value === null || modelData.value === undefined ? 0 : modelData.value
                    visible: Plasmoid.configuration.showBars && modelData.value !== null && modelData.value !== undefined
                             && modelData.label.indexOf("°C") < 0
                }
            }
        }
        PlasmaComponents.Label {
            visible: root.rows.length === 0
            text: "Open the widget settings to choose what to show."
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
        }
    }
}
