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

    Plasmoid.icon: "software-update-available"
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
                    root.notifyUpdates(parsed)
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
        onNewData: function (source, data) {
            disconnectSource(source)
            var picked = String(data["stdout"] || "").trim()          // notify-send prints the clicked action
            if (picked === "open") launcher.run("tuxdex")
            else if (picked === "news") launcher.run("xdg-open https://archlinux.org/news/")
        }
    }

    // Plain text only: package names/versions can never break out of the quoted shell argument
    function clean(t) { return String(t).replace(/[^A-Za-z0-9@._+:~ \u2192,-]/g, "") }

    // Notification "B": important updates get a red/urgent message with the list, a reboot hint and action buttons
    function notifyUpdates(u) {
        var kernel = (u.kernel || []).length > 0
        var major = (u.major || []).length > 0
        var important = kernel || major
        var title = kernel ? "Kernel update included - reboot needed"
                  : (major ? "Major update included" : u.count + (u.count === 1 ? " update available" : " updates available"))
        var lines = (u.items || []).filter(function (i) { return important ? i.kind : true }).slice(0, 4)
            .map(function (i) { return clean(i.name) + "  " + clean(i.old) + " \u2192 " + clean(i.new) })
        var rest = u.count - lines.length
        if (rest > 0) lines.push("+ " + rest + " more")
        if (important) lines.push("Read the Arch news before updating.")
        var body = lines.join("\n")
        var base = "notify-send -a Tuxdex -i " + (important ? "software-update-urgent" : "software-update-available")
                 + " -u " + (important ? "critical" : "normal") + " "
        var actions = "-A open='Open selection'" + (important ? " -A news='Arch news'" : "") + " -A later='Later' "
        var text = "'" + clean(title) + "' '" + body + "'"
        // Actions need a recent libnotify; fall back to a plain message if notify-send does not know -A
        launcher.run(base + actions + text + " || " + base + text)
    }

    function checkNow() {
        checker.connectedSources = []
        checker.connectedSources = [root.command]
    }

    compactRepresentation: Item {
        id: compact
        // A ring with the number of waiting updates inside; as large as the panel allows
        readonly property real side: Math.max(height, Kirigami.Units.iconSizes.medium)
        readonly property color tone: root.count === 0 ? Kirigami.Theme.textColor
            : (root.important ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.highlightColor)
        implicitWidth: side
        implicitHeight: side
        Layout.fillHeight: true
        Layout.minimumWidth: Kirigami.Units.iconSizes.medium
        Layout.preferredWidth: side
        Layout.minimumHeight: Kirigami.Units.iconSizes.medium

        Rectangle {
            id: ring
            anchors.centerIn: parent
            width: Math.min(parent.width, parent.height) * 0.9
            height: width
            radius: width / 2
            color: root.count > 0 ? Qt.rgba(tone.r, tone.g, tone.b, 0.16) : "transparent"
            border.width: Math.max(2, width * 0.09)
            border.color: tone
            opacity: root.count === 0 ? 0.7 : 1.0

            Text {
                anchors.centerIn: parent
                text: root.u.error ? "!" : (root.count > 99 ? "99+" : root.count)
                color: compact.tone
                font.bold: true
                font.family: "monospace"
                font.pixelSize: ring.width * (text.length >= 3 ? 0.34 : (text.length === 2 ? 0.44 : 0.56))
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
