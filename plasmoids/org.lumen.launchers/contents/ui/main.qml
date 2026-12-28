import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation
    property var clickedUrl: ""
    property string clickedName: ""

    function save() { Plasmoid.configuration.launchers = tasks.launcherList }

    Plasmoid.contextualActions: [
        PlasmaCore.Action {
            text: "Remove " + root.clickedName + " from Shelf"
            icon.name: "list-remove"
            visible: root.clickedName.length > 0
            onTriggered: { tasks.requestRemoveLauncher(root.clickedUrl); root.save(); root.clickedName = "" }
        }
    ]

    TaskManager.TasksModel {
        id: tasks
        hideActivatedLaunchers: false
        separateLaunchers: true
        sortMode: TaskManager.TasksModel.SortManual
        groupMode: TaskManager.TasksModel.GroupDisabled
        Component.onCompleted: launcherList = Plasmoid.configuration.launchers
    }

    fullRepresentation: DropArea {
        Layout.fillWidth: true
        Layout.minimumWidth: 40
        Layout.minimumHeight: column.implicitHeight
        Layout.preferredHeight: column.implicitHeight
        Layout.maximumHeight: column.implicitHeight

        onDropped: drop => {
            for (const url of drop.urls) {
                if (url.toString().endsWith(".desktop")) tasks.requestAddLauncher(url)
            }
            root.save()
            drop.accept(Qt.CopyAction)
        }

        ColumnLayout {
            id: column
            anchors { left: parent.left; right: parent.right; top: parent.top }
            spacing: 1

            Heading {
                Layout.fillWidth: true
                Layout.bottomMargin: 3
                text: Plasmoid.configuration.title
            }

            Repeater {
                model: tasks
                delegate: Rectangle {
                    id: row
                    required property int index
                    required property var model
                    readonly property bool launcher: model.IsLauncher === true
                    visible: launcher
                    Layout.fillWidth: true
                    Layout.preferredHeight: launcher ? 32 : 0
                    radius: 3
                    color: mouse.pressed ? "#40000000" : mouse.containsMouse || activeFocus ? "#59ffffff" : "transparent"
                    activeFocusOnTab: launcher
                    Accessible.role: Accessible.Button
                    Accessible.name: model.AppName || model.display || ""
                    Accessible.onPressAction: start()
                    Keys.onReturnPressed: start()
                    Keys.onSpacePressed: start()

                    function start() { tasks.requestNewInstance(tasks.makeModelIndex(index)) }

                    RowLayout {
                        anchors { fill: parent; leftMargin: 6; rightMargin: 6 }
                        spacing: 9
                        Kirigami.Icon {
                            Layout.preferredWidth: 22
                            Layout.preferredHeight: 22
                            source: row.model.decoration
                        }
                        PC.Label {
                            Layout.fillWidth: true
                            text: row.model.AppName || row.model.display || ""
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
                                root.clickedUrl = row.model.LauncherUrlWithoutIcon
                                root.clickedName = row.model.AppName || row.model.display
                                event.accepted = false
                            }
                        }
                        onClicked: row.start()
                    }
                }
            }
        }
    }
}
