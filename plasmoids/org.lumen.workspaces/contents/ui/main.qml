import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager
import org.kde.plasma.workspace.dbus as DBus

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation
    TaskManager.VirtualDesktopInfo { id: desktops }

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
            Heading { Layout.fillWidth: true; text: "Workspaces" }
            GridLayout {
                Layout.fillWidth: true
                columns: 3
                rowSpacing: 4
                columnSpacing: 4
                uniformCellWidths: true
                Repeater {
                    model: desktops.desktopIds
                    delegate: Rectangle {
                        id: button
                        required property int index
                        required property var modelData
                        readonly property bool current: modelData === desktops.currentDesktop
                        Layout.fillWidth: true
                        Layout.maximumWidth: (column.width - 8) / 3
                        implicitHeight: 38
                        radius: 3
                        border.color: "#5c6a77"
                        color: current ? Kirigami.Theme.highlightColor : mouse.containsMouse || activeFocus ? "#ffffff" : "#dde4ea"
                        activeFocusOnTab: true
                        Accessible.role: Accessible.Button
                        Accessible.name: desktops.desktopNames[index] || "Workspace " + (index + 1)
                        Accessible.onPressAction: go()
                        Keys.onReturnPressed: go()
                        Keys.onSpacePressed: go()
                        function go() {
                            DBus.SessionBus.asyncCall({
                                service: "org.kde.KWin",
                                path: "/VirtualDesktopManager",
                                iface: "org.freedesktop.DBus.Properties",
                                member: "Set",
                                arguments: [new DBus.string("org.kde.KWin.VirtualDesktopManager"), new DBus.string("current"), new DBus.variant(String(modelData))],
                                signature: "(ssv)"
                            })
                        }
                        Rectangle {   // bevel highlight
                            anchors { left: parent.left; right: parent.right; top: parent.top; margins: 1; leftMargin: 3; rightMargin: 3 }
                            height: 1
                            color: "white"
                            opacity: button.current ? .35 : 1
                        }
                        Text {
                            anchors.centerIn: parent
                            text: button.index + 1
                            color: button.current ? Kirigami.Theme.highlightedTextColor : "#18222c"
                            font.bold: true
                        }
                        MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; onClicked: button.go() }
                    }
                }
            }
        }
    }
}
