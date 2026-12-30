import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Layouts
import org.kde.kcmutils as KCM
import org.kde.kirigami as Kirigami
import org.kde.iconthemes as IconThemes
import "entries.js" as Entries

KCM.ScrollViewKCM {
    id: page
    title: "Apps"

    // Filled in by Plasma. Only cfg_entries is ever changed here.
    property string cfg_entries
    property string cfg_entriesDefault
    property string cfg_title
    property string cfg_titleDefault
    property var cfg_launchers: []
    property var cfg_launchersDefault: []
    property string written: "\n"   // what this page saved last, to tell its own changes from outside ones

    function load() {
        rows.clear()
        for (const e of Entries.read(cfg_entries, cfg_title, cfg_launchers)) rows.append(e)
    }
    function all() {
        const list = []
        for (let i = 0; i < rows.count; ++i) list.push(Entries.clean(rows.get(i)))
        return list
    }
    function changed() {
        written = Entries.write(all())
        cfg_entries = written
    }
    function add(entry) {
        rows.append(Entries.clean(entry))
        changed()
        view.positionViewAtEnd()
    }

    onCfg_entriesChanged: if (ready && cfg_entries !== written) load()
    property bool ready: false
    Component.onCompleted: { load(); ready = true }

    ListModel { id: rows }

    IconThemes.IconDialog {
        id: iconDialog
        property int row: -1
        onAccepted: {
            if (iconName && row >= 0 && row < rows.count) { rows.setProperty(row, "icon", iconName); page.changed() }
        }
    }
    AppPicker { id: picker; onPicked: url => page.add({ type: "app", url: url }) }

    header: QQC.Label {
        text: "Drag the handles to change the order. Clear a name to go back to the app's own. A header with no name is a plain line."
        wrapMode: Text.WordWrap
    }

    view: ListView {
        id: view
        model: rows
        clip: true
        reuseItems: false
        moveDisplaced: Transition { NumberAnimation { properties: "y"; duration: Kirigami.Units.shortDuration } }

        delegate: Item {
            id: cell
            required property int index
            required property string type
            required property string url
            required property string name
            required property string icon
            readonly property bool app: type === "app"
            AppInfo { id: info; url: cell.url }
            width: ListView.view.width
            height: item.implicitHeight

            QQC.ItemDelegate {
                id: item
                width: cell.width
                hoverEnabled: false
                down: false
                contentItem: RowLayout {
                    spacing: Kirigami.Units.smallSpacing

                    Kirigami.ListItemDragHandle {
                        id: handle
                        // newer versions draw a text over the handle in some styles; older ones have no such setting
                        Component.onCompleted: if (handle.text !== undefined) handle.text = ""
                        Accessible.name: "Reorder"
                        listItem: item
                        listView: view
                        onMoveRequested: (from, to) => { rows.move(from, to, 1); page.changed() }
                    }
                    QQC.Button {
                        objectName: "icon"
                        visible: cell.app
                        implicitWidth: Kirigami.Units.gridUnit * 2.2
                        implicitHeight: implicitWidth
                        Accessible.name: "Change icon"
                        QQC.ToolTip.text: "Change icon"
                        QQC.ToolTip.visible: hovered
                        contentItem: Item {
                            Kirigami.Icon {
                                anchors.centerIn: parent
                                width: 22; height: 22
                                source: cell.icon || info.icon || "application-x-executable"
                            }
                        }
                        onClicked: { iconDialog.row = cell.index; iconDialog.open() }
                    }
                    QQC.Label {
                        visible: !cell.app
                        text: cell.name ? "Header" : "Line"
                        font.bold: true
                        horizontalAlignment: Text.AlignHCenter
                        Layout.preferredWidth: Kirigami.Units.gridUnit * 3.5
                    }
                    QQC.TextField {
                        objectName: "name"
                        Layout.fillWidth: true
                        text: cell.name
                        placeholderText: cell.app ? info.name || "Not installed: " + cell.url.replace("applications:", "") : "No text, shows a plain line"
                        Accessible.name: cell.app ? "Name" : "Header text"
                        onTextEdited: { rows.setProperty(cell.index, "name", text); page.changed() }
                    }
                    QQC.ToolButton {
                        objectName: "reset"
                        visible: cell.app
                        enabled: cell.name.length > 0 || cell.icon.length > 0
                        icon.name: "edit-undo"
                        Accessible.name: "Use the app's own name and icon"
                        QQC.ToolTip.text: Accessible.name
                        QQC.ToolTip.visible: hovered
                        onClicked: {
                            rows.setProperty(cell.index, "name", "")
                            rows.setProperty(cell.index, "icon", "")
                            page.changed()
                        }
                    }
                    QQC.ToolButton {
                        objectName: "remove"
                        icon.name: "edit-delete-remove"
                        Accessible.name: "Remove"
                        QQC.ToolTip.text: "Remove from Shelf"
                        QQC.ToolTip.visible: hovered
                        onClicked: { rows.remove(cell.index); page.changed() }
                    }
                }
            }
        }
    }

    footer: RowLayout {
        QQC.Button { objectName: "addApp"; text: "Add App…"; icon.name: "list-add"; onClicked: picker.open() }
        QQC.Button { objectName: "addHeader"; text: "Add Header"; icon.name: "list-add"; onClicked: page.add({ type: "header", name: "Utilities" }) }
        QQC.Button { objectName: "addLine"; text: "Add Line"; icon.name: "list-add"; onClicked: page.add({ type: "header" }) }
        Item { Layout.fillWidth: true }
    }
}
