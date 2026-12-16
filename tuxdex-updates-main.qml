import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PlasmaComponents
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    // Answer of `tuxdex_metrics.py updates` (checkupdates – changes nothing on the system)
    property var u: ({count: 0, items: [], kernel: [], major: [], error: null, time: 0})
    property int lastCount: 0
    readonly property string command: "python3 /usr/lib/tuxdex/tuxdex_metrics.py updates"

    readonly property int count: u.count || 0
    readonly property int nKernel: (u.kernel || []).length          // kernel / system packages  → yellow
    readonly property int nMajor: (u.major || []).length            // major version jumps       → red
    readonly property int nNormal: Math.max(0, count - nKernel - nMajor)
    readonly property bool important: nKernel + nMajor > 0
    readonly property color cNormal: Kirigami.Theme.highlightColor
    readonly property color cKernel: Kirigami.Theme.neutralTextColor
    readonly property color cMajor: Kirigami.Theme.negativeTextColor
    readonly property color tone: nMajor > 0 ? cMajor : (nKernel > 0 ? cKernel : cNormal)

    // Pop-up state: "toast" = the notification design after new updates arrive, otherwise the hover/click card
    property bool toast: false
    property bool pinned: false
    property bool compactHovered: false
    property bool popupHovered: false

    readonly property bool answered: (u.time || 0) > 0               // false until the first check has finished

    readonly property string headline: u.error ? u.error
        : (!answered ? "Checking for updates \u2026"
           : count === 0 ? "System is up to date"
           : count + (count === 1 ? " update" : " updates")
             + (nKernel > 0 ? " · kernel included" : (nMajor > 0 ? " · major included" : "")))

    Plasmoid.icon: "system-software-update"
    // No standard tooltip: hovering opens our own card (see hoverTimer) instead
    toolTipMainText: ""
    toolTipSubText: ""

    function ago(t) {
        if (!t) return "never"
        var m = Math.max(0, Math.round((Date.now() / 1000 - t) / 60))
        return m < 1 ? "just now" : (m < 60 ? m + " min ago" : Math.round(m / 60) + " h ago")
    }

    // Plain text only: package names/versions can never break out of a quoted shell argument
    function clean(t) { return String(t).replace(/[^A-Za-z0-9@._+:~ →,-]/g, "") }

    // New updates: show the toast (our own design). The standard system notification is optional.
    function notifyUpdates(info) {
        if (Plasmoid.formFactor !== PlasmaCore.Types.Planar) {          // in a panel: pop up from the icon
            root.toast = true
            root.expanded = true
            if (info.important) toastTimer.stop(); else toastTimer.restart()
        }
        if (Plasmoid.configuration.systemNotification) {
            var title = info.kernel > 0 ? "Kernel update included - reboot needed"
                      : (info.major > 0 ? "Major update included" : info.count + " updates available")
            launcher.run("notify-send -a Tuxdex -i system-software-update '" + clean(title) + "'")
        }
    }

    function checkNow() {
        checker.connectedSources = []
        checker.connectedSources = [root.command]
    }

    onExpandedChanged: {
        if (!expanded) {
            pinned = false
            toast = false
        }
    }

    P5Support.DataSource {
        id: checker
        engine: "executable"
        connectedSources: [root.command]
        interval: Plasmoid.configuration.interval * 60000
        onNewData: function (source, data) {
            var parsed
            try {
                parsed = JSON.parse(String(data["stdout"] || ""))
            } catch (e) {
                // No usable answer: show why (only while there is no earlier good answer), otherwise keep the old one.
                // An update without an exit code is only the engine announcing the source, not a finished run.
                if (!root.answered && data["exit code"] !== undefined) {
                    var why = String(data["stderr"] || data["stdout"] || "no output").trim().slice(0, 140)
                    root.u = {count: 0, items: [], kernel: [], major: [], time: Math.floor(Date.now() / 1000),
                              error: "Check failed: " + why}
                }
                return
            }
            try {
                root.u = parsed
                if (Plasmoid.configuration.notify && parsed.count > root.lastCount) {
                    root.notifyUpdates({count: parsed.count, kernel: (parsed.kernel || []).length,
                                        major: (parsed.major || []).length,
                                        important: (parsed.kernel || []).length + (parsed.major || []).length > 0})
                }
                root.lastCount = parsed.count
            } catch (e) {
                // keep the previous answer if one run fails
            }
        }
    }

    // Starts commands (Tuxdex, browser) – each source is removed again after it has run
    P5Support.DataSource {
        id: launcher
        engine: "executable"
        function run(cmd) { connectSource(cmd) }
        onNewData: function (source, data) { disconnectSource(source) }
    }

    // Hover opens the card after a short delay and closes it again when the mouse leaves (unless it was clicked open)
    Timer {
        id: hoverTimer
        interval: 350
        onTriggered: {
            if (root.compactHovered && !root.expanded) {
                root.toast = false
                root.expanded = true
            }
        }
    }
    Timer {
        id: closeTimer
        interval: 700
        onTriggered: {
            if (root.expanded && !root.pinned && !root.compactHovered && !root.popupHovered && !root.toast)
                root.expanded = false
        }
    }
    Timer {
        id: toastTimer
        interval: 9000
        onTriggered: {
            if (root.toast && !root.popupHovered) {
                root.expanded = false
                root.toast = false
            }
        }
    }

    // ---- building blocks ----------------------------------------------------------------------------

    // Ring split into arcs: major (red), kernel/system (yellow), normal (accent) – with the number in the middle
    component UpdateRing: Item {
        id: ringItem
        property int total: 0
        property int major: 0
        property int kernel: 0
        property int normal: 0
        property color majorColor: "red"
        property color kernelColor: "yellow"
        property color normalColor: "teal"
        property color toneColor: "white"
        property color centerColor: "black"
        property color trackColor: "gray"
        property bool failed: false

        onTotalChanged: cv.requestPaint()
        onMajorChanged: cv.requestPaint()
        onKernelChanged: cv.requestPaint()
        onNormalChanged: cv.requestPaint()
        onWidthChanged: cv.requestPaint()

        Canvas {
            id: cv
            anchors.fill: parent
            onPaint: {
                var ctx = getContext("2d")
                ctx.reset()
                var w = width
                var c = w / 2
                var lw = Math.max(3, w * 0.13)
                var r = c - lw * 0.9
                // dark middle
                ctx.fillStyle = Qt.rgba(ringItem.centerColor.r, ringItem.centerColor.g, ringItem.centerColor.b, 0.9)
                ctx.beginPath()
                ctx.arc(c, c, r, 0, 2 * Math.PI)
                ctx.fill()
                // track
                ctx.lineWidth = lw
                ctx.strokeStyle = Qt.rgba(ringItem.trackColor.r, ringItem.trackColor.g, ringItem.trackColor.b, 0.28)
                ctx.beginPath()
                ctx.arc(c, c, r, 0, 2 * Math.PI)
                ctx.stroke()
                var parts = [[ringItem.major, ringItem.majorColor], [ringItem.kernel, ringItem.kernelColor],
                             [ringItem.normal, ringItem.normalColor]]
                var total = ringItem.major + ringItem.kernel + ringItem.normal
                if (total <= 0) {
                    ctx.strokeStyle = ringItem.normalColor
                    ctx.globalAlpha = 0.55
                    ctx.beginPath()
                    ctx.arc(c, c, r, 0, 2 * Math.PI)
                    ctx.stroke()
                    return
                }
                var used = parts.filter(function (p) { return p[0] > 0 }).length
                var gap = used > 1 ? 0.12 : 0
                // important arcs get a minimum length so a single kernel among 35 updates is still clearly visible
                var minSpan = 0.55
                var spans = [], rest = 2 * Math.PI
                for (var k = 0; k < 2; k++) {
                    var sp = parts[k][0] > 0 ? Math.max(minSpan, 2 * Math.PI * parts[k][0] / total) : 0
                    spans.push(sp)
                    rest -= sp
                }
                spans.push(parts[2][0] > 0 ? Math.max(rest, 0.3) : 0)
                var start = -Math.PI / 2
                for (var i = 0; i < parts.length; i++) {
                    if (parts[i][0] <= 0) continue
                    var span = spans[i]
                    // soft glow, then the solid arc
                    ctx.globalAlpha = 0.22
                    ctx.lineWidth = lw * 1.9
                    ctx.strokeStyle = parts[i][1]
                    ctx.beginPath()
                    ctx.arc(c, c, r, start + gap / 2, start + span - gap / 2)
                    ctx.stroke()
                    ctx.globalAlpha = 1.0
                    ctx.lineWidth = lw
                    ctx.beginPath()
                    ctx.arc(c, c, r, start + gap / 2, start + span - gap / 2)
                    ctx.stroke()
                    start += span
                }
            }
        }
        Text {
            anchors.centerIn: parent
            text: ringItem.failed ? "!" : (ringItem.total > 99 ? "99+" : ringItem.total)
            color: ringItem.toneColor
            font.bold: true
            font.family: "monospace"
            font.pixelSize: ringItem.width * (text.length >= 3 ? 0.27 : (text.length === 2 ? 0.34 : 0.44))
        }
    }

    component Chip: Rectangle {
        property alias label: chipText.text
        property color tint: "gray"
        implicitWidth: chipText.implicitWidth + Kirigami.Units.largeSpacing * 1.6
        implicitHeight: chipText.implicitHeight + Kirigami.Units.smallSpacing * 1.4
        radius: height / 2
        color: Qt.rgba(tint.r, tint.g, tint.b, 0.14)
        border.width: 1
        border.color: Qt.rgba(tint.r, tint.g, tint.b, 0.55)
        Text {
            id: chipText
            anchors.centerIn: parent
            color: parent.tint
            font.pixelSize: Kirigami.Theme.defaultFont.pixelSize * 0.9
        }
    }

    // ---- panel icon: the ring ----------------------------------------------------------------------

    compactRepresentation: Item {
        id: compact
        readonly property real side: Math.max(height, Kirigami.Units.iconSizes.medium)
        implicitWidth: side
        implicitHeight: side
        Layout.fillHeight: true
        Layout.minimumWidth: Kirigami.Units.iconSizes.medium
        Layout.preferredWidth: side
        Layout.minimumHeight: Kirigami.Units.iconSizes.medium

        UpdateRing {
            anchors.centerIn: parent
            width: Math.min(parent.width, parent.height) * 0.96
            height: width
            total: root.count
            major: root.nMajor
            kernel: root.nKernel
            normal: root.nNormal
            majorColor: root.cMajor
            kernelColor: root.cKernel
            normalColor: root.cNormal
            toneColor: root.count === 0 ? Kirigami.Theme.textColor : root.tone
            centerColor: Kirigami.Theme.backgroundColor
            trackColor: Kirigami.Theme.textColor
            failed: !!root.u.error
        }
        MouseArea {
            anchors.fill: parent
            hoverEnabled: true
            onContainsMouseChanged: {
                root.compactHovered = containsMouse
                if (containsMouse) hoverTimer.restart(); else closeTimer.restart()
            }
            onClicked: {
                root.toast = false
                root.pinned = !root.expanded
                root.expanded = !root.expanded
            }
        }
    }

    // ---- pop-up: toast (new updates) or card (hover / click) -------------------------------------

    fullRepresentation: ColumnLayout {
        id: pop
        Layout.minimumWidth: Kirigami.Units.gridUnit * 21
        Layout.minimumHeight: Kirigami.Units.gridUnit * (root.toast ? 8 : 12)
        spacing: Kirigami.Units.smallSpacing

        HoverHandler {
            onHoveredChanged: {
                root.popupHovered = hovered
                if (!hovered) closeTimer.restart()
            }
        }

        // ===== Toast A: ring + text + buttons =====
        ColumnLayout {
            visible: root.toast
            Layout.fillWidth: true
            spacing: Kirigami.Units.largeSpacing

            RowLayout {
                Layout.fillWidth: true
                spacing: Kirigami.Units.largeSpacing
                UpdateRing {
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 3.4
                    Layout.preferredHeight: Kirigami.Units.gridUnit * 3.4
                    total: root.count
                    major: root.nMajor
                    kernel: root.nKernel
                    normal: root.nNormal
                    majorColor: root.cMajor
                    kernelColor: root.cKernel
                    normalColor: root.cNormal
                    toneColor: root.tone
                    centerColor: Kirigami.Theme.backgroundColor
                    trackColor: Kirigami.Theme.textColor
                }
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 2
                    PlasmaComponents.Label {
                        text: root.nKernel > 0 ? "Kernel update included"
                            : (root.nMajor > 0 ? "Major update included"
                               : root.count + (root.count === 1 ? " new update" : " new updates"))
                        font.bold: true
                        font.pixelSize: Kirigami.Theme.defaultFont.pixelSize * 1.25
                        color: root.important ? root.tone : Kirigami.Theme.textColor
                        Layout.fillWidth: true
                        wrapMode: Text.WordWrap
                    }
                    PlasmaComponents.Label {
                        text: (root.u.items || []).slice(0, 3).map(function (i) { return i.name }).join(" · ")
                              + (root.count > 3 ? " + " + (root.count - 3) + " more" : "")
                        opacity: 0.8
                        Layout.fillWidth: true
                        elide: Text.ElideRight
                    }
                    PlasmaComponents.Label {
                        visible: root.nKernel > 0
                        text: "Reboot needed after the update"
                        opacity: 0.7
                        Layout.fillWidth: true
                    }
                }
            }
            RowLayout {
                spacing: Kirigami.Units.smallSpacing
                PlasmaComponents.Button {
                    text: "Open selection"
                    icon.name: "system-software-update"
                    highlighted: true
                    onClicked: {
                        launcher.run("tuxdex")
                        root.expanded = false
                    }
                }
                PlasmaComponents.Button {
                    visible: root.important
                    text: "Arch news"
                    icon.name: "internet-web-browser"
                    onClicked: launcher.run("xdg-open https://archlinux.org/news/")
                }
                PlasmaComponents.Button {
                    text: "Later"
                    onClicked: root.expanded = false
                }
            }
        }

        // ===== Card B: chips, distribution bar, list =====
        ColumnLayout {
            visible: !root.toast
            Layout.fillWidth: true
            spacing: Kirigami.Units.smallSpacing

            RowLayout {
                spacing: Kirigami.Units.smallSpacing
                Kirigami.Icon {
                    source: "system-software-update"
                    Layout.preferredWidth: Kirigami.Units.iconSizes.small
                    Layout.preferredHeight: Kirigami.Units.iconSizes.small
                }
                PlasmaComponents.Label {
                    text: "Tuxdex Updates"
                    opacity: 0.7
                    Layout.fillWidth: true
                }
                PlasmaComponents.Label {
                    text: "checked " + root.ago(root.u.time)
                    opacity: 0.6
                }
            }
            PlasmaComponents.Label {
                // Shows which widget code is really loaded – Plasma keeps old QML until plasmashell restarts
                text: "widget " + (Plasmoid.metaData ? Plasmoid.metaData.version : "?")
                opacity: 0.45
                font.pixelSize: Kirigami.Theme.defaultFont.pixelSize * 0.8
            }
            PlasmaComponents.Label {
                text: root.headline
                font.bold: true
                font.pixelSize: Kirigami.Theme.defaultFont.pixelSize * 1.3
                color: root.count > 0 && root.important ? root.tone : Kirigami.Theme.textColor
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
            }
            Flow {
                Layout.fillWidth: true
                spacing: Kirigami.Units.smallSpacing
                visible: root.count > 0
                Chip { visible: root.nKernel > 0; tint: root.cKernel; label: root.nKernel + " kernel/system" }
                Chip { visible: root.nMajor > 0; tint: root.cMajor; label: root.nMajor + " major" }
                Chip { tint: root.cNormal; label: root.nNormal + " normal" }
                Chip { visible: root.nKernel > 0; tint: Kirigami.Theme.textColor; label: "⟳ reboot needed" }
                Chip { tint: Kirigami.Theme.textColor; label: "Pacman " + root.count }
            }
            Rectangle {                                         // distribution bar
                visible: root.count > 0
                Layout.fillWidth: true
                Layout.preferredHeight: 6
                radius: 3
                color: Qt.rgba(1, 1, 1, 0.1)
                Row {
                    anchors.fill: parent
                    Rectangle { width: parent.width * root.nMajor / Math.max(1, root.count); height: parent.height; color: root.cMajor }
                    Rectangle { width: parent.width * root.nKernel / Math.max(1, root.count); height: parent.height; color: root.cKernel }
                    Rectangle { width: parent.width * root.nNormal / Math.max(1, root.count); height: parent.height; color: root.cNormal }
                }
            }
            Repeater {
                model: (root.u.items || []).slice(0, Plasmoid.configuration.listLength)
                delegate: RowLayout {
                    Layout.fillWidth: true
                    spacing: Kirigami.Units.smallSpacing
                    Rectangle {
                        Layout.preferredWidth: 4
                        Layout.preferredHeight: Kirigami.Units.gridUnit
                        radius: 2
                        color: modelData.kind === "major" ? root.cMajor : (modelData.kind ? root.cKernel : root.cNormal)
                    }
                    PlasmaComponents.Label {
                        text: modelData.name
                        elide: Text.ElideRight
                        Layout.fillWidth: true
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
                spacing: Kirigami.Units.smallSpacing
                PlasmaComponents.Button {
                    text: "Open Tuxdex"
                    icon.name: "system-software-update"
                    highlighted: true
                    onClicked: {
                        launcher.run("tuxdex")
                        root.expanded = false
                    }
                }
                PlasmaComponents.Button {
                    text: "Check now"
                    icon.name: "view-refresh"
                    onClicked: root.checkNow()
                }
            }
        }
    }
}
