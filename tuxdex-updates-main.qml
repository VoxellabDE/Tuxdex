import QtQuick
import QtQuick.Layouts
import QtQuick.Controls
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
    // Tuxdex palette (the same colours as in the app): normal = green, kernel/system = yellow, major = red
    readonly property color cNormal: "#4cc38a"
    readonly property color cKernel: "#f0b35a"
    readonly property color cMajor: "#ee6b6b"
    readonly property color cardBg: "#1c2327"
    readonly property color cardLine: "#2a353b"
    readonly property color ink: "#e6edf0"
    readonly property color muted: "#9aa9b0"
    readonly property color accent: "#2fb3a3"
    readonly property color tone: nMajor > 0 ? cMajor : (nKernel > 0 ? cKernel : cNormal)   // red > yellow > green

    // Pop-up state: "toast" = the notification design after new updates arrive, otherwise the hover/click card
    property bool toast: false
    property bool pinned: false
    property bool compactHovered: false
    property bool popupHovered: false

    // Language: Tuxdex' own setting (delivered by the check script), else the system language
    readonly property bool de: (u.lang || Qt.locale().name.slice(0, 2)) === "de"
    function t(s) {
        var d = {
            "Checking for updates \u2026": "Pr\u00fcfe auf Updates \u2026", "System is up to date": "System ist aktuell",
            "update": "Update", "updates": "Updates", "new update": "neues Update", "new updates": "neue Updates",
            " \u00b7 kernel included": " \u00b7 inkl. Kernel", " \u00b7 major included": " \u00b7 inkl. Major-Update",
            "never": "nie", "now": "jetzt",
            "Kernel update included": "Kernel-Update enthalten", "Major update included": "Major-Update enthalten",
            "Reboot needed after the update": "Nach dem Update ist ein Neustart n\u00f6tig",
            "Open updates": "Updates \u00f6ffnen", "Arch news": "Arch-News", "Later": "Sp\u00e4ter",
            "Update now": "Jetzt updaten", "Check now": "Jetzt pr\u00fcfen", "Checking \u2026": "Pr\u00fcfe \u2026",
            "kernel/system": "Kernel/System", "major": "Major", "normal": "normal",
            "\u27f3 reboot needed": "\u27f3 Neustart n\u00f6tig", "Check failed: ": "Pr\u00fcfung fehlgeschlagen: ",
            "widget ": "Widget ", "Kernel update included - reboot needed": "Kernel-Update enthalten - Neustart n\u00f6tig",
            "updates available": "Updates verf\u00fcgbar"
        }
        return de && d[s] !== undefined ? d[s] : s
    }

    readonly property bool answered: (u.time || 0) > 0               // false until the first check has finished

    readonly property string headline: u.error ? u.error
        : (!answered ? t("Checking for updates \u2026")
           : count === 0 ? t("System is up to date")
           : count + " " + t(count === 1 ? "update" : "updates")
             + (nKernel > 0 ? t(" \u00b7 kernel included") : (nMajor > 0 ? t(" \u00b7 major included") : "")))

    Plasmoid.icon: "system-software-update"
    // No standard tooltip: hovering opens our own card (see hoverTimer) instead
    toolTipMainText: ""
    toolTipSubText: ""

    // "now" or "last 5 min" (clock symbol is added where it is shown)
    function ago(ts) {
        if (!ts) return root.t("never")
        var m = Math.max(0, Math.round((Date.now() / 1000 - ts) / 60))
        if (m < 1) return root.t("now")
        var span = m < 60 ? m + " min" : Math.round(m / 60) + (root.de ? " Std." : " h")
        return (root.de ? "zuletzt " : "last ") + span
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
            var title = info.kernel > 0 ? t("Kernel update included - reboot needed")
                      : (info.major > 0 ? t("Major update included") : info.count + " " + t("updates available"))
            launcher.run("notify-send -a Tuxdex -i system-software-update '" + clean(title) + "'")
        }
    }

    // The executable engine does not re-run an unchanged command, so every manual check gets a unique (shell-comment) suffix
    property int checkSeq: 0
    property bool checking: false
    function checkNow() {
        checking = true
        checkSeq++
        checker.connectedSources = [root.command + " #" + checkSeq]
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
            if (data["exit code"] !== undefined) root.checking = false
            try {
                parsed = JSON.parse(String(data["stdout"] || ""))
            } catch (e) {
                // No usable answer: show why (only while there is no earlier good answer), otherwise keep the old one.
                // An update without an exit code is only the engine announcing the source, not a finished run.
                if (!root.answered && data["exit code"] !== undefined) {
                    var why = String(data["stderr"] || data["stdout"] || "no output").trim().slice(0, 140)
                    root.u = {count: 0, items: [], kernel: [], major: [], time: Math.floor(Date.now() / 1000),
                              error: root.t("Check failed: ") + why}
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

    // Watches the sources ticked in Tuxdex (Updates -> Sources): when they change, check again right away
    property string sourcesStamp: ""
    P5Support.DataSource {
        id: sourcesWatch
        engine: "executable"
        connectedSources: ["python3 /usr/lib/tuxdex/tuxdex_metrics.py sources"]
        interval: 4000
        onNewData: function (source, data) {
            if (data["exit code"] === undefined) return
            var stamp = String(data["stdout"] || "").trim()
            if (stamp === "") return
            if (root.sourcesStamp !== "" && stamp !== root.sourcesStamp) root.checkNow()
            root.sourcesStamp = stamp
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

    // One ring in ONE colour for the whole state: green = normal updates, yellow = kernel/system, red = major.
    // The number sits in the middle (a check mark when the system is up to date).
    component UpdateRing: Item {
        id: ringItem
        property int total: 0
        property color toneColor: "white"
        property color centerColor: "black"
        property color trackColor: "gray"
        property bool failed: false
        // kept so existing call sites stay valid; the ring itself no longer splits into arcs
        property int major: 0
        property int kernel: 0
        property int normal: 0
        property color majorColor: "red"
        property color kernelColor: "yellow"
        property color normalColor: "green"

        onToneColorChanged: cv.requestPaint()
        onCenterColorChanged: cv.requestPaint()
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
                var t = ringItem.toneColor
                // dark middle
                ctx.fillStyle = Qt.rgba(ringItem.centerColor.r, ringItem.centerColor.g, ringItem.centerColor.b, 0.92)
                ctx.beginPath()
                ctx.arc(c, c, r, 0, 2 * Math.PI)
                ctx.fill()
                // soft glow, then the solid ring
                ctx.globalAlpha = 0.24
                ctx.lineWidth = lw * 1.9
                ctx.strokeStyle = t
                ctx.beginPath()
                ctx.arc(c, c, r, 0, 2 * Math.PI)
                ctx.stroke()
                ctx.globalAlpha = 1.0
                ctx.lineWidth = lw
                ctx.beginPath()
                ctx.arc(c, c, r, 0, 2 * Math.PI)
                ctx.stroke()
            }
        }
        Text {
            anchors.centerIn: parent
            text: ringItem.failed ? "!" : (ringItem.total === 0 ? "\u2713" : (ringItem.total > 99 ? "99+" : ringItem.total))
            color: ringItem.toneColor
            font.bold: true
            font.family: "monospace"
            font.pixelSize: Math.round(ringItem.width * (text.length >= 3 ? 0.27 : (text.length === 2 ? 0.34 : 0.44)))
        }
    }

    component TuxButton: Rectangle {
        id: btn
        property alias text: btnText.text
        property bool primary: false
        signal clicked()
        implicitWidth: btnText.implicitWidth + 28
        implicitHeight: 32
        radius: 8
        color: primary ? "#2fb3a3" : (area.containsMouse ? "#2f3c43" : "#253036")
        border.width: 1
        border.color: primary ? "#2fb3a3" : "#2a353b"
        Text {
            id: btnText
            anchors.centerIn: parent
            color: btn.primary ? "#07201d" : "#e6edf0"
            font.bold: true
            font.pixelSize: 13
        }
        MouseArea {
            id: area
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: btn.clicked()
        }
    }

    component Chip: Rectangle {
        property alias label: chipText.text
        property color tint: "gray"
        implicitWidth: chipText.implicitWidth + 18
        implicitHeight: chipText.implicitHeight + 8
        radius: height / 2
        color: Qt.rgba(tint.r, tint.g, tint.b, 0.14)
        border.width: 1
        border.color: Qt.rgba(tint.r, tint.g, tint.b, 0.55)
        Text {
            id: chipText
            anchors.centerIn: parent
            color: parent.tint
            font.pixelSize: 12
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
            toneColor: root.u.error ? root.cMajor : (root.count === 0 ? root.cNormal : root.tone)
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

    fullRepresentation: Rectangle {
        id: pop
        Layout.minimumWidth: 480
        Layout.preferredWidth: 480
        Layout.minimumHeight: root.toast ? 190 : 380
        Layout.preferredHeight: content.implicitHeight + 28
        implicitHeight: content.implicitHeight + 28
        color: root.cardBg
        radius: 14
        border.width: 1
        border.color: root.cardLine

        HoverHandler {
            onHoveredChanged: {
                root.popupHovered = hovered
                if (!hovered) closeTimer.restart()
            }
        }

        ColumnLayout {
            id: content
            anchors.fill: parent
            anchors.margins: 14
            spacing: 10

            // ===== header (both modes) =====
            RowLayout {
                Layout.fillWidth: true
                spacing: 8
                Rectangle {
                    Layout.preferredWidth: 20
                    Layout.preferredHeight: 20
                    radius: 6
                    color: root.important ? (root.nMajor > 0 ? root.cMajor : root.cKernel) : root.accent
                    Text {
                        anchors.centerIn: parent
                        text: root.important ? "!" : "T"
                        color: "#07201d"
                        font.bold: true
                        font.pixelSize: 12
                    }
                }
                Text {
                    text: "Tuxdex Updates"
                    color: root.muted
                    font.pixelSize: 12
                    Layout.fillWidth: true
                }
                Text {
                    text: "\u25f7 " + (root.toast ? root.t("now") : root.ago(root.u.time))
                    color: root.muted
                    font.pixelSize: 12
                }
            }

            // ===== Toast A: ring + text + buttons =====
            RowLayout {
                visible: root.toast
                Layout.fillWidth: true
                spacing: 14
                UpdateRing {
                    Layout.preferredWidth: 54
                    Layout.preferredHeight: 54
                    total: root.count
                    major: root.nMajor
                    kernel: root.nKernel
                    normal: root.nNormal
                    majorColor: root.cMajor
                    kernelColor: root.cKernel
                    normalColor: root.cNormal
                    toneColor: root.tone
                    centerColor: "#151a1d"
                    trackColor: root.ink
                }
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 3
                    Text {
                        text: root.nKernel > 0 ? root.t("Kernel update included")
                            : (root.nMajor > 0 ? root.t("Major update included")
                               : root.count + " " + root.t(root.count === 1 ? "new update" : "new updates"))
                        color: root.important ? root.tone : root.ink
                        font.bold: true
                        font.pixelSize: 17
                        Layout.fillWidth: true
                        wrapMode: Text.WordWrap
                    }
                    Text {
                        text: (root.u.items || []).slice(0, 3).map(function (i) { return i.name }).join(" \u00b7 ")
                              + (root.count > 3 ? " + " + (root.count - 3) + " more" : "")
                        color: root.muted
                        font.pixelSize: 13
                        Layout.fillWidth: true
                        elide: Text.ElideRight
                    }
                    Text {
                        visible: root.nKernel > 0
                        text: root.t("Reboot needed after the update")
                        color: root.muted
                        font.pixelSize: 13
                    }
                }
            }
            Flow {
                visible: root.toast
                Layout.fillWidth: true
                spacing: 8
                TuxButton { primary: true; text: root.t("Update now"); onClicked: { launcher.run("tuxdex --update-now"); root.expanded = false } }
                TuxButton { text: root.t("Open updates"); onClicked: { launcher.run("tuxdex --page update"); root.expanded = false } }
                TuxButton { visible: root.important; text: root.t("Arch news"); onClicked: launcher.run("xdg-open https://archlinux.org/news/") }
                TuxButton { text: root.t("Later"); onClicked: root.expanded = false }
            }

            // ===== Card B: headline, chips, bar, list =====
            Text {
                visible: !root.toast
                text: root.headline
                color: root.count > 0 && root.important ? root.tone : root.ink
                font.bold: true
                font.pixelSize: 18
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
            }
            Flow {
                visible: !root.toast
                Layout.fillWidth: true
                spacing: 8
                TuxButton { visible: root.count > 0; primary: true; text: root.t("Update now"); onClicked: { launcher.run("tuxdex --update-now"); root.expanded = false } }
                TuxButton { primary: root.count === 0; text: root.t("Open updates"); onClicked: { launcher.run("tuxdex --page update"); root.expanded = false } }
                TuxButton { text: root.checking ? root.t("Checking \u2026") : root.t("Check now"); onClicked: root.checkNow() }
            }
            Flow {
                visible: !root.toast && root.count > 0
                Layout.fillWidth: true
                spacing: 6
                Chip { visible: root.nKernel > 0; tint: root.cKernel; label: root.nKernel + " " + root.t("kernel/system") }
                Chip { visible: root.nMajor > 0; tint: root.cMajor; label: root.nMajor + " " + root.t("major") }
                Chip { tint: root.cNormal; label: root.nNormal + " " + root.t("normal") }
                Chip { visible: root.nKernel > 0; tint: root.ink; label: root.t("\u27f3 reboot needed") }
                Chip { visible: root.u.sources ? root.u.sources.pacman : true; tint: root.ink; label: "Pacman " + (root.u.pacman !== undefined ? root.u.pacman : root.count) }
                Chip { visible: (root.u.aur || 0) > 0; tint: root.ink; label: "AUR " + root.u.aur }
                Chip { visible: (root.u.flatpak || 0) > 0; tint: root.ink; label: "Flatpak " + root.u.flatpak }
            }
            Rectangle {                                         // distribution bar
                visible: !root.toast && root.count > 0
                Layout.fillWidth: true
                Layout.preferredHeight: 6
                radius: 3
                color: "#2a353b"
                clip: true
                Row {
                    anchors.fill: parent
                    Rectangle { width: parent.width * root.nMajor / Math.max(1, root.count); height: parent.height; color: root.cMajor }
                    Rectangle { width: parent.width * root.nKernel / Math.max(1, root.count); height: parent.height; color: root.cKernel }
                    Rectangle { width: parent.width * root.nNormal / Math.max(1, root.count); height: parent.height; color: root.cNormal }
                }
            }
            ListView {                                          // scrollable, most important first
                id: pkgList
                visible: !root.toast
                Layout.fillWidth: true
                Layout.preferredHeight: Math.min(count, Math.max(3, Math.min(8, Plasmoid.configuration.listLength))) * 24
                Layout.minimumHeight: 24
                clip: true
                boundsBehavior: Flickable.StopAtBounds
                model: root.u.items || []
                ScrollBar.vertical: ScrollBar { policy: pkgList.contentHeight > pkgList.height ? ScrollBar.AlwaysOn : ScrollBar.AlwaysOff }
                delegate: Item {
                    width: pkgList.width - 10
                    height: 24
                    Text {
                        anchors.left: parent.left
                        anchors.verticalCenter: parent.verticalCenter
                        width: parent.width - versionText.implicitWidth - 12
                        text: modelData.name + (modelData.source && modelData.source !== "pacman" ? "  [" + modelData.source + "]" : "")
                        elide: Text.ElideRight
                        color: modelData.kind === "major" ? root.cMajor : (modelData.kind ? root.cKernel : root.ink)
                        font.family: "monospace"
                        font.pixelSize: 13
                    }
                    Text {
                        id: versionText
                        anchors.right: parent.right
                        anchors.verticalCenter: parent.verticalCenter
                        text: modelData.old + " \u2192 " + modelData.new
                        color: root.muted
                        font.family: "monospace"
                        font.pixelSize: 13
                    }
                    Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: 1; color: root.cardLine }
                }
            }
            Item { visible: !root.toast; Layout.fillHeight: true }
            Text {
                visible: !root.toast
                // Shows which widget code is really loaded – Plasma keeps old QML until plasmashell restarts
                text: root.t("widget ") + (Plasmoid.metaData ? Plasmoid.metaData.version : "?")
                color: root.muted
                opacity: 0.6
                font.pixelSize: 11
                Layout.alignment: Qt.AlignRight
            }
        }
    }
}
