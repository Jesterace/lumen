import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager
import "entries.js" as Entries

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation

    readonly property var entries: Entries.read(Plasmoid.configuration.entries, Plasmoid.configuration.title, Plasmoid.configuration.launchers)
    property int clickedIndex: -1
    property string clickedName: ""
    property double clickedAt: 0

    function save(list) { Plasmoid.configuration.entries = Entries.write(list) }

    Plasmoid.contextualActions: [
        PlasmaCore.Action {
            text: "Remove " + root.clickedName + " from Shelf"
            icon.name: "list-remove"
            visible: root.clickedName.length > 0
            onTriggered: {
                root.save(root.entries.filter((e, i) => i !== root.clickedIndex))
                root.clickedName = ""
            }
        }
    ]

    Component.onCompleted: {
        const configure = Plasmoid.internalAction("configure")
        if (configure) configure.text = "Edit Shelf Apps…"
    }

    // Turns dropped files into the app addresses Plasma uses.
    TaskManager.TasksModel { id: dropped }

    fullRepresentation: DropArea {
        Layout.fillWidth: true
        Layout.minimumWidth: 40
        Layout.minimumHeight: Math.max(24, column.implicitHeight)
        Layout.preferredHeight: Layout.minimumHeight
        Layout.maximumHeight: Layout.minimumHeight

        onDropped: drop => {
            const before = Entries.urls(root.entries)
            dropped.launcherList = []
            for (const url of drop.urls) {
                if (url.toString().endsWith(".desktop")) dropped.requestAddLauncher(url)
            }
            const added = Array.from(dropped.launcherList).map(u => String(u).split("\n").pop()).filter(u => !before.includes(u))
            if (added.length) root.save(root.entries.concat(added.map(url => ({ type: "app", url: url }))))
            drop.accept(Qt.CopyAction)
        }

        // Right-clicking a heading or a gap must not offer to remove the last clicked app.
        MouseArea {
            anchors.fill: parent
            acceptedButtons: Qt.RightButton
            // A right-click on an app also lands here, just after the app has noted its name.
            onPressed: event => { if (Date.now() - root.clickedAt > 100) root.clickedName = ""; event.accepted = false }
        }

        ColumnLayout {
            id: column
            anchors { left: parent.left; right: parent.right; top: parent.top }
            spacing: 1

            Repeater {
                model: root.entries
                delegate: Loader {
                    id: slot
                    required property int index
                    required property var modelData
                    Layout.fillWidth: true
                    Layout.topMargin: modelData.type === "header" && index > 0 ? 5 : 0
                    Layout.bottomMargin: modelData.type === "header" ? 3 : 0
                    sourceComponent: modelData.type === "app" ? appRow : modelData.name ? heading : line

                    Component { id: heading; Heading { text: slot.modelData.name } }

                    Component {
                        id: line
                        Item {
                            implicitHeight: 6
                            Rectangle { y: 2; width: parent.width; height: 1; color: "#8393a3" }
                            Rectangle { y: 3; width: parent.width; height: 1; color: "#f3f6f9" }
                        }
                    }

                    Component {
                        id: appRow
                        Rectangle {
                            id: row
                            readonly property string label: slot.modelData.name || app.name
                            visible: app.found   // an app that was uninstalled takes no space
                            implicitHeight: app.found ? 32 : 0
                            radius: 3
                            color: mouse.pressed ? "#40000000" : mouse.containsMouse || activeFocus ? "#59ffffff" : "transparent"
                            activeFocusOnTab: true
                            Accessible.role: Accessible.Button
                            Accessible.name: label
                            Accessible.onPressAction: app.start()
                            Keys.onReturnPressed: app.start()
                            Keys.onSpacePressed: app.start()

                            AppInfo { id: app; url: slot.modelData.url }

                            RowLayout {
                                anchors { fill: parent; leftMargin: 6; rightMargin: 6 }
                                spacing: 9
                                Kirigami.Icon {
                                    Layout.preferredWidth: 22
                                    Layout.preferredHeight: 22
                                    source: slot.modelData.icon || app.icon
                                }
                                PC.Label {
                                    Layout.fillWidth: true
                                    text: row.label
                                    textFormat: Text.PlainText
                                    elide: Text.ElideRight
                                }
                            }
                            MouseArea {
                                id: mouse
                                anchors.fill: parent
                                hoverEnabled: true
                                acceptedButtons: Qt.LeftButton | Qt.RightButton
                                onPressed: event => {
                                    if (event.button === Qt.RightButton) {
                                        root.clickedIndex = slot.index
                                        root.clickedName = row.label
                                        root.clickedAt = Date.now()
                                        event.accepted = false
                                    }
                                }
                                onClicked: app.start()
                            }
                        }
                    }
                }
            }
        }
    }
}
