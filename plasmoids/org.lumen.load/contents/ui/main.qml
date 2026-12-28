import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.components as PC
import org.kde.kirigami as Kirigami
import org.kde.ksysguard.sensors as Sensors

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation
    property var history: []

    Sensors.Sensor { id: cpu; sensorId: "cpu/all/usage"; updateRateLimit: 1000 }
    Sensors.Sensor { id: memory; sensorId: "memory/physical/usedPercent"; updateRateLimit: 2000 }
    Sensors.Sensor { id: disk; sensorId: "disk/all/usedPercent"; updateRateLimit: 10000 }

    Timer {
        interval: 1500
        repeat: true
        running: true
        triggeredOnStart: true
        onTriggered: root.history = root.history.concat([Number(cpu.value) || 0]).slice(-60)
    }

    component Meter: RowLayout {
        property string name
        property var sensor
        readonly property real percent: Math.max(0, Math.min(100, Number(sensor.value) || 0))
        spacing: 6
        Accessible.role: Accessible.ProgressBar
        Accessible.name: name + " " + Math.round(percent) + "%"
        PC.Label { text: parent.name; Layout.preferredWidth: 60; elide: Text.ElideRight }
        Rectangle {
            Layout.fillWidth: true
            implicitHeight: 13
            color: "white"
            border.color: "#66747f"
            Rectangle {
                x: 1; y: 1
                height: parent.height - 2
                width: (parent.width - 2) * parent.parent.percent / 100
                color: Kirigami.Theme.highlightColor
            }
        }
    }

    fullRepresentation: Item {
        Layout.fillWidth: true
        Layout.minimumWidth: 40
        Layout.minimumHeight: column.implicitHeight + 8
        Layout.preferredHeight: column.implicitHeight + 8
        Layout.maximumHeight: column.implicitHeight + 8

        ColumnLayout {
            id: column
            anchors { left: parent.left; right: parent.right; top: parent.top; topMargin: 4 }
            spacing: 6

            Heading { Layout.fillWidth: true; text: "System load" }

            Rectangle {
                Layout.fillWidth: true
                implicitHeight: 70
                color: "#17212b"
                border.color: "#66747f"
                Accessible.role: Accessible.Graphic
                Accessible.name: "Processor " + Math.round(Number(cpu.value) || 0) + "%"

                Canvas {
                    id: graph
                    anchors { fill: parent; margins: 1 }
                    property var points: root.history
                    onPointsChanged: requestPaint()
                    onWidthChanged: requestPaint()
                    onPaint: {
                        const c = getContext("2d"), w = width, h = height
                        c.reset()
                        c.strokeStyle = "#33465a"; c.lineWidth = 1
                        c.beginPath()
                        for (let i = 1; i < 4; ++i) {
                            const gy = Math.round(h * i / 4) + .5, gx = Math.round(w * i / 4) + .5
                            c.moveTo(0, gy); c.lineTo(w, gy); c.moveTo(gx, 0); c.lineTo(gx, h)
                        }
                        c.stroke()
                        if (points.length < 2) return
                        const x = i => w - (points.length - 1 - i) * w / 59
                        const y = v => h - 1 - (h - 4) * Math.min(100, v) / 100
                        const line = () => { for (let i = 0; i < points.length; ++i) c.lineTo(x(i), y(points[i])) }
                        c.beginPath(); c.moveTo(x(0), h); line(); c.lineTo(w, h); c.closePath()
                        c.fillStyle = "#2f6f86"; c.fill()
                        c.beginPath(); c.moveTo(x(0), y(points[0])); line()
                        c.strokeStyle = "#8fd8e8"; c.lineWidth = 1.5; c.stroke()
                    }
                }
            }
            Meter { Layout.fillWidth: true; name: "Memory"; sensor: memory }
            Meter { Layout.fillWidth: true; name: "Disk"; sensor: disk }
        }
    }
}
