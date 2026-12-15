import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_interval: interval.value
    property alias cfg_greenAbove: green.value
    property alias cfg_yellowAbove: yellow.value
    property alias cfg_showFrametime: frametime.checked
    property alias cfg_hideWhenIdle: hideIdle.checked

    Kirigami.FormLayout {
        QQC2.SpinBox { id: interval; Kirigami.FormData.label: "Update every (seconds):"; from: 1; to: 10 }
        QQC2.SpinBox { id: green; Kirigami.FormData.label: "Green from (FPS):"; from: 1; to: 1000 }
        QQC2.SpinBox { id: yellow; Kirigami.FormData.label: "Yellow from (FPS), red below:"; from: 1; to: 1000 }
        QQC2.CheckBox { id: frametime; Kirigami.FormData.label: "Appearance:"; text: "Show frame time (ms)" }
        QQC2.CheckBox { id: hideIdle; text: "Show nothing while no game is running" }
    }
}
