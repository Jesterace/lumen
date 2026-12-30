import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.ksysguard.sensors as Sensors
import org.kde.plasma.plasma5support as P5Support

// A text readout in the style of Conky. Lines with nothing to show hide themselves.
PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation

    readonly property color label: "#8fd8e8"
    readonly property color value: "#eef2f6"
    readonly property color quiet: "#8d9daa"

    property var cpuHistory: []
    property var gpuHistory: []
    property var downHistory: []
    property var upHistory: []
    property var disks: []
    property var busy: []

    // ---- readings from Plasma's own monitor ----
    component Reading: Sensors.Sensor {
        updateRateLimit: 1500
        readonly property real number: Number(value) || 0
    }
    Reading { id: cpu; sensorId: "cpu/all/usage" }
    Reading { id: cpuTemp; sensorId: "cpu/all/averageTemperature" }
    Reading { id: ramUsed; sensorId: "memory/physical/used" }
    Reading { id: ramTotal; sensorId: "memory/physical/total" }
    Reading { id: down; sensorId: "network/all/download" }
    Reading { id: up; sensorId: "network/all/upload" }
    Reading { id: uptime; sensorId: "os/system/uptime"; updateRateLimit: 20000 }

    // Laptops often have two graphics chips. Show the first one that reports a temperature.
    Instantiator {
        id: gpus
        model: 4
        delegate: QtObject {
            required property int index
            property Reading temp: Reading { sensorId: "gpu/gpu" + index + "/temperature" }
            property Reading usage: Reading { sensorId: "gpu/gpu" + index + "/usage" }
        }
    }
    property var gpu: null
    function findGpu() {
        if (gpu) return
        for (let i = 0; i < gpus.count; ++i) {
            const g = gpus.objectAt(i)
            if (g && g.temp.number > 0) { gpu = g; return }
        }
    }

    Timer {
        interval: 1500
        repeat: true
        running: true
        triggeredOnStart: true
        onTriggered: {
            root.findGpu()
            const add = (list, n, size) => list.concat([n]).slice(-size)
            root.cpuHistory = add(root.cpuHistory, cpu.number, 60)
            root.downHistory = add(root.downHistory, down.number, 24)
            root.upHistory = add(root.upHistory, up.number, 24)
            if (root.gpu) root.gpuHistory = add(root.gpuHistory, root.gpu.usage.number, 24)
        }
    }

    // ---- disks and busiest apps, read from the system now and then ----
    readonly property string diskCommand: "LC_ALL=C df -lP -B1 -x tmpfs -x devtmpfs -x efivarfs -x overlay -x squashfs -x iso9660 2>/dev/null"
    readonly property string busyCommand: "nproc; cat /proc/[0-9]*/stat 2>/dev/null"
    property var lastTicks: null
    property real lastTime: 0

    P5Support.DataSource {
        id: shell
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            const text = data["stdout"] || ""
            if (source === root.diskCommand) root.readDisks(text)
            else root.readBusy(text)
        }
    }
    Timer { interval: 60000; repeat: true; running: true; triggeredOnStart: true; onTriggered: shell.connectSource(root.diskCommand) }
    Timer { interval: 4000; repeat: true; running: true; triggeredOnStart: true; onTriggered: shell.connectSource(root.busyCommand) }

    function readDisks(text) {
        const seen = {}, found = []
        for (const row of text.split("\n").slice(1)) {
            const m = row.match(/^(.+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+\d+%\s+(\/.*)$/)
            if (!m || seen[m[1]] || m[5].startsWith("/boot") || m[5] === "/efi" || Number(m[2]) < 4e9) continue
            seen[m[1]] = true
            found.push({ name: m[5] === "/" ? "/" : m[5].split("/").pop().toUpperCase(), used: Number(m[3]), total: Number(m[2]), root: m[5] === "/" })
        }
        found.sort((a, b) => b.root - a.root || b.total - a.total)
        disks = found.slice(0, 3)
    }

    function readBusy(text) {
        const rows = text.split("\n"), cores = Number(rows[0]) || 1, now = Date.now(), ticks = {}
        for (let i = 1; i < rows.length; ++i) {
            const end = rows[i].lastIndexOf(")")
            if (end < 0) continue
            const f = rows[i].slice(end + 2).split(" ")
            ticks[parseInt(rows[i]) + ":" + f[19]] = { name: rows[i].slice(rows[i].indexOf("(") + 1, end), t: Number(f[11]) + Number(f[12]) }
        }
        if (lastTicks) {
            const total = {}, scale = 100 / ((now - lastTime) / 1000 * 100 * cores)
            for (const id in ticks) {
                const spent = ticks[id].t - (lastTicks[id] ? lastTicks[id].t : ticks[id].t)
                if (spent <= 0) continue
                let name = ticks[id].name
                if (/^(Isolated|Web Content|WebExtensions|Privileged Cont|Socket Process|RDD Process|Utility Process)/.test(name)) name = "firefox"
                total[name] = (total[name] || 0) + spent * scale
            }
            busy = Object.keys(total).map(n => ({ name: n, percent: total[n] })).sort((a, b) => b.percent - a.percent).slice(0, 3)
        }
        lastTicks = ticks
        lastTime = now
    }

    // ---- wording ----
    function percent(n) { return Math.round(n) + "%" }
    function size(bytes) {
        const t = bytes >= 999.5 * 1073741824
        const n = bytes / (t ? 1099511627776 : 1073741824)
        return (n >= 99.95 ? n.toFixed(0) : n.toFixed(1)) + (t ? "T" : "G")
    }
    function rate(n) {
        if (n < 1024) return Math.round(n) + " B/s"
        if (n < 1023.5 * 1024) return Math.round(n / 1024) + " K/s"
        return (n / 1048576).toFixed(n < 104857600 ? 1 : 0) + " M/s"
    }
    function duration(s) {
        const d = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600), m = Math.floor(s % 3600 / 60)
        return d ? d + "d " + h + "h" : h ? h + "h " + m + "m" : m + "m"
    }
    function heat(t) { return t >= 90 ? "#ff8f86" : t >= 80 ? "#ffc861" : value }

    component Mono: Text {
        color: root.value
        font.family: "monospace"
        font.pixelSize: 11
        textFormat: Text.PlainText
        elide: Text.ElideRight
    }
    component Line: RowLayout {
        property string name
        property string middle
        property string last
        property color lastColor: root.value
        property var history: null
        property real peak: 0
        Layout.fillWidth: true
        spacing: 4
        Accessible.role: Accessible.StaticText
        Accessible.name: name + " " + middle + " " + last
        Mono { text: parent.name; color: root.label; Layout.preferredWidth: 32; Layout.maximumWidth: 32 }
        Mono { text: parent.middle; Layout.fillWidth: !parent.history; Layout.preferredWidth: parent.history ? 52 : -1 }
        Graph { visible: parent.history !== null; Layout.fillWidth: true; Layout.preferredHeight: 10; points: parent.history || []; slots: 24; peak: parent.peak }
        Mono { text: parent.last; visible: text.length > 0; color: parent.lastColor; horizontalAlignment: Text.AlignRight }
    }
    component Rule: Rectangle { Layout.fillWidth: true; Layout.topMargin: 2; Layout.bottomMargin: 2; implicitHeight: 1; color: "#33465a" }

    component Graph: Canvas {
        property var points: []
        property int slots: 60
        property real peak: 100       // 0 means scale to the highest point
        property bool grid: false
        onPointsChanged: requestPaint()
        onWidthChanged: requestPaint()
        onPaint: {
            const c = getContext("2d"), w = width, h = height
            c.reset()
            if (grid) {
                c.strokeStyle = "#33465a"; c.lineWidth = 1; c.beginPath()
                for (let i = 1; i < 4; ++i) {
                    const gy = Math.round(h * i / 4) + .5, gx = Math.round(w * i / 4) + .5
                    c.moveTo(0, gy); c.lineTo(w, gy); c.moveTo(gx, 0); c.lineTo(gx, h)
                }
                c.stroke()
            }
            if (points.length < 2) return
            const max = peak > 0 ? peak : Math.max(10240, ...points)
            const x = i => w - (points.length - 1 - i) * w / (slots - 1)
            const y = v => h - 1 - (h - 2) * Math.min(1, v / max)
            const line = () => { for (let i = 0; i < points.length; ++i) c.lineTo(x(i), y(points[i])) }
            c.beginPath(); c.moveTo(x(0), h); line(); c.lineTo(w, h); c.closePath()
            c.fillStyle = "#2f6f86"; c.fill()
            c.beginPath(); c.moveTo(x(0), y(points[0])); line()
            c.strokeStyle = "#8fd8e8"; c.lineWidth = grid ? 1.5 : 1; c.stroke()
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
                implicitHeight: lines.implicitHeight + 11
                color: "#17212b"
                border.color: "#66747f"

                ColumnLayout {
                    id: lines
                    anchors { left: parent.left; right: parent.right; top: parent.top; margins: 1 }
                    spacing: 0

                    Graph { Layout.fillWidth: true; Layout.preferredHeight: 44; grid: true; points: root.cpuHistory }

                    ColumnLayout {
                        Layout.fillWidth: true
                        Layout.margins: 5
                        Layout.bottomMargin: 0
                        spacing: 1

                        Line { name: "CPU"; middle: root.percent(cpu.number); last: cpuTemp.number > 0 ? Math.round(cpuTemp.number) + "°" : ""; lastColor: root.heat(cpuTemp.number) }
                        Line {
                            visible: root.gpu !== null
                            name: "GPU"; middle: root.gpu ? root.percent(root.gpu.usage.number) : ""
                            last: root.gpu ? Math.round(root.gpu.temp.number) + "°" : ""
                            lastColor: root.heat(root.gpu ? root.gpu.temp.number : 0)
                            history: root.gpuHistory; peak: 100
                        }
                        Rule {}
                        Line { name: "RAM"; middle: root.size(ramUsed.number) + "/" + root.size(ramTotal.number); last: root.percent(ramTotal.number ? 100 * ramUsed.number / ramTotal.number : 0) }
                        Repeater {
                            model: root.disks
                            delegate: Line {
                                required property var modelData
                                name: modelData.name.slice(0, 4); middle: root.size(modelData.used) + "/" + root.size(modelData.total)
                                last: root.percent(100 * modelData.used / modelData.total)
                                lastColor: modelData.used / modelData.total >= .9 ? "#ffc861" : root.value
                            }
                        }
                        Rule {}
                        Line { name: "DOWN"; middle: root.rate(down.number); history: root.downHistory }
                        Line { name: "UP"; middle: root.rate(up.number); history: root.upHistory }
                        Rule {}
                        Repeater {
                            model: 3   // always three lines, so nothing jumps
                            delegate: Line {
                                required property int index
                                readonly property var app: root.busy[index]
                                name: index === 0 ? "TOP" : ""; middle: app ? app.name : "-"
                                last: app ? (app.percent < 1 ? "<1%" : root.percent(app.percent)) : ""
                            }
                        }
                        Rule {}
                        RowLayout {
                            Layout.fillWidth: true
                            Mono { text: "UPTIME"; color: root.label; Layout.fillWidth: true }
                            Mono { text: root.duration(uptime.number) }
                        }
                    }
                }
            }
        }
    }
}
