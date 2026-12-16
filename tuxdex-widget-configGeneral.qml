import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_showCpu: cpu.checked
    property alias cfg_showCpuTemp: cpuTemp.checked
    property alias cfg_showRam: ram.checked
    property alias cfg_showGpu: gpu.checked
    property alias cfg_showGpuTemp: gpuTemp.checked
    property alias cfg_showVram: vram.checked
    property alias cfg_showNet: net.checked
    property alias cfg_showPower: power.checked
    property alias cfg_showBattery: battery.checked
    property alias cfg_showFan: fan.checked
    property alias cfg_showLabels: labels.checked
    property alias cfg_showBars: bars.checked
    property alias cfg_warnAbove: warn.value
    property alias cfg_fontScale: scale.value
    property alias cfg_interval: interval.value

    Kirigami.FormLayout {
        QQC2.CheckBox { id: cpu; Kirigami.FormData.label: "Show:"; text: "CPU usage" }
        QQC2.CheckBox { id: cpuTemp; text: "CPU temperature" }
        QQC2.CheckBox { id: ram; text: "RAM" }
        QQC2.CheckBox { id: gpu; text: "GPU usage" }
        QQC2.CheckBox { id: gpuTemp; text: "GPU temperature" }
        QQC2.CheckBox { id: vram; text: "GPU memory (VRAM)" }
        QQC2.CheckBox { id: net; text: "Network (download / upload)" }
        QQC2.CheckBox { id: power; text: "Power consumption (measured on battery, else estimated)" }
        QQC2.CheckBox { id: battery; text: "Battery" }
        QQC2.CheckBox { id: fan; text: "Fan speed" }
        QQC2.CheckBox { id: labels; Kirigami.FormData.label: "Appearance:"; text: "Show names (CPU, RAM, …)" }
        QQC2.CheckBox { id: bars; text: "Show bars in the popup / on the desktop" }
        QQC2.SpinBox { id: warn; Kirigami.FormData.label: "Highlight in red from (0 = off):"; from: 0; to: 100 }
        QQC2.SpinBox { id: scale; Kirigami.FormData.label: "Text size (%):"; from: 50; to: 250; stepSize: 10 }
        QQC2.SpinBox { id: interval; Kirigami.FormData.label: "Update every (seconds):"; from: 1; to: 60 }
    }
}
