import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_host: host.text
    property alias cfg_interval: interval.value
    property alias cfg_greenBelow: green.value
    property alias cfg_yellowBelow: yellow.value
    property alias cfg_showHost: showHost.checked
    property alias cfg_showLoss: showLoss.checked

    Kirigami.FormLayout {
        QQC2.TextField { id: host; Kirigami.FormData.label: "Server (name or IP):"; placeholderText: "1.1.1.1" }
        QQC2.SpinBox { id: interval; Kirigami.FormData.label: "Measure every (seconds):"; from: 2; to: 120 }
        QQC2.SpinBox { id: green; Kirigami.FormData.label: "Green below (ms):"; from: 1; to: 2000 }
        QQC2.SpinBox { id: yellow; Kirigami.FormData.label: "Yellow below (ms), red above:"; from: 1; to: 5000 }
        QQC2.CheckBox { id: showHost; Kirigami.FormData.label: "Appearance:"; text: "Show the server name" }
        QQC2.CheckBox { id: showLoss; text: "Show packet loss" }
    }
}
