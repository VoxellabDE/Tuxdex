import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_interval: interval.value
    property alias cfg_notify: notify.checked
    property alias cfg_showBadge: badge.checked
    property alias cfg_listLength: listLength.value

    Kirigami.FormLayout {
        QQC2.SpinBox { id: interval; Kirigami.FormData.label: "Check every (minutes):"; from: 5; to: 1440 }
        QQC2.CheckBox { id: notify; Kirigami.FormData.label: "Notifications:"; text: "Notify when new updates are available" }
        QQC2.CheckBox { id: badge; Kirigami.FormData.label: "Appearance:"; text: "Show the number on the bell" }
        QQC2.SpinBox { id: listLength; Kirigami.FormData.label: "Packages shown in the list:"; from: 3; to: 40 }
    }
}
