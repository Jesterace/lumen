import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.workspace.calendar as PlasmaCalendar

PlasmoidItem {
    id: root
    property date now: new Date()
    toolTipMainText: Qt.locale().toString(now, "dddd")
    toolTipSubText: now.toLocaleDateString(Qt.locale(), Locale.LongFormat)

    // The recessed box is shared with the system tray when the tray sits directly to the left.
    // It is placed behind the tray's own cell in the panel. If the panel is ever built
    // differently, trayCell stays null and the clock keeps a box of its own.
    readonly property Item cell: parent
    property Item trayCell: null

    function findTray() {
        let found = null
        try {
            if (Plasmoid.formFactor === 2 && cell && cell.parent) {
                let nearest = null
                for (const other of cell.parent.children) {
                    if (other === cell || !other.visible || !other.applet || !other.applet.plasmoid) continue
                    if (other.x < cell.x && (!nearest || other.x > nearest.x)) nearest = other
                }
                if (nearest && nearest.applet.plasmoid.pluginName === "org.kde.plasma.systemtray"
                    && cell.x - (nearest.x + nearest.width) < 20) found = nearest
            }
        } catch (e) {
            found = null
        }
        if (trayCell !== found) trayCell = found
    }
    onCellChanged: Qt.callLater(findTray)
    Component.onCompleted: Qt.callLater(findTray)
    Connections {
        target: root.cell
        ignoreUnknownSignals: true
        function onXChanged() { Qt.callLater(root.findTray) }
        function onParentChanged() { Qt.callLater(root.findTray) }
    }
    Connections {
        target: root.cell ? root.cell.parent : null
        ignoreUnknownSignals: true
        function onChildrenChanged() { Qt.callLater(root.findTray) }
    }

    component Sunken: Rectangle {
        color: "#e6ebf0"
        border.color: "#66747f"
        Rectangle { x: 1; y: 1; width: parent.width - 2; height: 1; color: "#a9b5c0" }
        Rectangle { x: 1; y: 1; width: 1; height: parent.height - 2; color: "#a9b5c0" }
    }
    Sunken {
        parent: root.trayCell ? root.trayCell : root
        visible: root.trayCell !== null
        z: -1
        x: -3
        y: root.trayCell && root.cell ? root.cell.y - root.trayCell.y : 0
        width: root.trayCell && root.cell ? root.cell.x + root.cell.width - root.trayCell.x + 1 : 0
        height: root.cell ? root.cell.height : 0
    }

    // Checks every second, but only redraws when the minute changes. This also survives sleep.
    Timer {
        interval: 1000
        repeat: true
        running: true
        onTriggered: {
            root.findTray()
            const t = new Date()
            if (t.getMinutes() !== root.now.getMinutes() || Math.abs(t - root.now) > 60000) root.now = t
        }
    }

    preferredRepresentation: compactRepresentation

    compactRepresentation: MouseArea {
        id: button
        readonly property bool vertical: Plasmoid.formFactor === 3
        property bool wasOpen: false
        Layout.minimumWidth: vertical ? 0 : row.implicitWidth + 20
        Layout.preferredWidth: Layout.minimumWidth
        Layout.maximumWidth: vertical ? Infinity : Layout.minimumWidth
        Layout.minimumHeight: vertical ? 30 : 0
        Layout.preferredHeight: vertical ? 30 : -1
        hoverEnabled: true
        activeFocusOnTab: true
        Accessible.role: Accessible.Button
        Accessible.name: day.text + " " + time.text
        Keys.onReturnPressed: root.expanded = !root.expanded
        Keys.onSpacePressed: root.expanded = !root.expanded
        onPressed: wasOpen = root.expanded
        onClicked: root.expanded = !wasOpen

        // Clock-only box. It is hidden while the shared box below is in use.
        Sunken {
            anchors { fill: parent; rightMargin: 2 }
            visible: !root.trayCell
            color: button.containsMouse || root.expanded ? "#f4f7fa" : "#e6ebf0"
        }
        Rectangle {   // hover and focus mark inside the shared box
            anchors { fill: parent; rightMargin: 4; topMargin: 2; bottomMargin: 2 }
            visible: root.trayCell !== null
            color: button.containsMouse || root.expanded ? "#f4f7fa" : "transparent"
            border.color: button.activeFocus ? "#2f5d8c" : "transparent"
        }
        Row {
            id: row
            anchors.centerIn: parent
            anchors.horizontalCenterOffset: -1
            spacing: 10
            Text {
                id: day
                text: Qt.locale().toString(root.now, "ddd d MMM")
                color: "#18222c"
                font.family: Qt.application.font.family
                font.pixelSize: 13
                textFormat: Text.PlainText
            }
            Text {
                id: time
                text: Qt.locale().toString(root.now, Qt.locale().timeFormat(Locale.ShortFormat))
                color: "#18222c"
                font.family: Qt.application.font.family
                font.pixelSize: 13
                font.bold: true
                textFormat: Text.PlainText
            }
        }
    }

    fullRepresentation: Item {
        Layout.minimumWidth: 340
        Layout.minimumHeight: 340
        Layout.preferredWidth: 340
        Layout.preferredHeight: 340
        PlasmaCalendar.MonthView {
            id: month
            anchors { fill: parent; margins: 4 }
            today: root.now
            firstDayOfWeek: Qt.locale().firstDayOfWeek
            eventPluginsManager: PlasmaCalendar.EventPluginsManager {}
        }
        Connections {
            target: root
            function onExpandedChanged() { if (root.expanded) month.resetToToday() }
        }
    }
}
