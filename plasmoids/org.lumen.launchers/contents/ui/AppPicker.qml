import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kitemmodels as Models
import org.kde.plasma.private.kicker as Kicker

Kirigami.Dialog {
    id: picker
    signal picked(string url)
    property var installed: null

    title: "Add an app"
    standardButtons: Kirigami.Dialog.NoButton
    preferredWidth: Kirigami.Units.gridUnit * 20
    preferredHeight: Kirigami.Units.gridUnit * 22
    onOpened: { search.clear(); search.forceActiveFocus() }

    // The same list as "All Applications" in Plasma's own menus.
    Kicker.RootModel {
        id: menu
        autoPopulate: false
        flat: true
        sorted: true
        showSeparators: false
        showAllApps: true
        showAllAppsCategorized: false
        showTopLevelItems: false
        showRecentApps: false
        showRecentDocs: false
        showPowerSession: false
        showFavoritesPlaceholder: false
        onRefreshed: picker.installed = modelForRow(0)
        Component.onCompleted: refresh()
    }

    header: Kirigami.SearchField {
        id: search
        placeholderText: "Search apps"
        onAccepted: if (list.count > 0) list.itemAtIndex(0)?.clicked()
    }

    ListView {
        id: list
        clip: true
        implicitHeight: picker.preferredHeight
        model: Models.KSortFilterProxyModel {
            sourceModel: picker.installed
            filterRoleName: "display"
            filterString: search.text
            filterCaseSensitivity: Qt.CaseInsensitive
        }
        delegate: QQC.ItemDelegate {
            required property var model
            width: ListView.view.width
            text: model.display
            onClicked: { picker.picked("applications:" + String(model.favoriteId).replace("applications:", "")); picker.close() }
            contentItem: RowLayout {
                spacing: Kirigami.Units.smallSpacing * 2
                Kirigami.Icon { source: model.decoration; Layout.preferredWidth: 22; Layout.preferredHeight: 22 }
                QQC.Label { text: model.display; textFormat: Text.PlainText; elide: Text.ElideRight; Layout.fillWidth: true }
            }
        }
    }
}
