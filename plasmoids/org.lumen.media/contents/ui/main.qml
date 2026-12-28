import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.mpris as Mpris

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation

    Mpris.Mpris2Model { id: players }
    readonly property var player: players.currentPlayer
    readonly property bool playing: player ? player.playbackStatus === Mpris.PlaybackStatus.Playing : false
    readonly property bool hasTrack: player ? player.playbackStatus !== Mpris.PlaybackStatus.Stopped && player.track.length > 0 : false
    readonly property string title: hasTrack ? player.track : "Nothing playing"
    readonly property string by: hasTrack ? (player.artist || player.identity || "") : ""
    readonly property real progress: hasTrack && player.length > 0 ? Math.max(0, Math.min(1, player.position / player.length)) : 0

    toolTipMainText: title
    toolTipSubText: hasTrack ? [player.artist, player.album, player.identity].filter(t => t).join("\n") : ""

    Timer {
        interval: 1000
        repeat: true
        running: root.playing
        onTriggered: if (root.player) root.player.updatePosition()
    }

    component Key: Rectangle {
        id: key
        property string shape
        property string label
        signal used()
        Layout.fillWidth: true
        implicitHeight: 28
        radius: 3
        border.color: enabled ? "#5c6a77" : "#97a4b0"
        activeFocusOnTab: true
        gradient: Gradient {
            GradientStop { position: 0; color: area.pressed ? "#a9b6c2" : area.containsMouse || key.activeFocus ? "#ffffff" : "#f3f6f9" }
            GradientStop { position: 1; color: area.pressed ? "#bfcad4" : area.containsMouse || key.activeFocus ? "#d0dae2" : "#bcc7d1" }
        }
        Accessible.role: Accessible.Button
        Accessible.name: label
        Accessible.onPressAction: used()
        Keys.onReturnPressed: used()
        Keys.onSpacePressed: used()
        Image {
            anchors.centerIn: parent
            width: 14; height: 14
            sourceSize: Qt.size(28, 28)
            opacity: key.enabled ? 1 : .35
            source: "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='14' height='14' viewBox='0 0 14 14'><path d='" + key.shape + "' fill='rgb(24,34,44)'/></svg>"
        }
        MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; onClicked: key.used() }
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

            Heading { Layout.fillWidth: true; text: "Now playing" }

            Rectangle {
                Layout.fillWidth: true
                implicitHeight: 54
                color: "#17212b"
                border.color: "#66747f"

                Rectangle {
                    id: cover
                    x: 5; y: 5
                    width: 44; height: 44
                    color: "#26323d"
                    clip: true
                    Image {
                        id: art
                        anchors.fill: parent
                        source: root.hasTrack ? root.player.artUrl : ""
                        sourceSize: Qt.size(88, 88)
                        fillMode: Image.PreserveAspectCrop
                        asynchronous: true
                        visible: status === Image.Ready
                    }
                    Kirigami.Icon {
                        anchors.centerIn: parent
                        width: 32; height: 32
                        visible: !art.visible && root.hasTrack
                        source: root.player && root.player.iconName ? root.player.iconName : "audio-x-generic"
                    }
                    Image {
                        anchors.centerIn: parent
                        width: 24; height: 24
                        visible: !root.hasTrack
                        source: "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 16 16'><path d='M6 12V3.500l7-1.500v8.500' fill='none' stroke='rgb(102,116,127)' stroke-width='1.300'/><path d='M6 12.200a2 2 0 1 1-4 0a2 2 0 1 1 4 0zM13 10.700a2 2 0 1 1-4 0a2 2 0 1 1 4 0z' fill='rgb(102,116,127)'/></svg>"
                    }
                }
                Column {
                    anchors { left: cover.right; leftMargin: 8; right: parent.right; rightMargin: 6; verticalCenter: parent.verticalCenter }
                    spacing: 2
                    Text {
                        width: parent.width
                        text: root.title
                        textFormat: Text.PlainText
                        elide: Text.ElideRight
                        maximumLineCount: 1
                        color: root.hasTrack ? "#eef2f6" : "#a9b6c2"
                        font.family: Qt.application.font.family
                        font.pixelSize: 13
                        font.bold: root.hasTrack
                    }
                    Text {
                        width: parent.width
                        visible: text.length > 0
                        text: root.by
                        textFormat: Text.PlainText
                        elide: Text.ElideRight
                        maximumLineCount: 1
                        color: "#8fd8e8"
                        font.family: Qt.application.font.family
                        font.pixelSize: 12
                    }
                }
                MouseArea {   // click the track to bring its player to the front
                    anchors.fill: parent
                    enabled: root.player ? root.player.canRaise : false
                    cursorShape: enabled ? Qt.PointingHandCursor : Qt.ArrowCursor
                    onClicked: root.player.Raise()
                }
            }

            Rectangle {
                Layout.fillWidth: true
                implicitHeight: 9
                color: "white"
                border.color: "#66747f"
                Rectangle { x: 1; y: 1; height: parent.height - 2; width: (parent.width - 2) * root.progress; color: Kirigami.Theme.highlightColor }
                MouseArea {
                    anchors { fill: parent; topMargin: -3; bottomMargin: -3 }
                    enabled: root.hasTrack && root.player.canSeek && root.player.length > 0
                    onClicked: event => root.player.position = Math.round(root.player.length * Math.max(0, Math.min(1, event.x / width)))
                }
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: 4
                Key { shape: "M2 2h2v10H2zM12 2v10L5 7z"; label: "Previous"; enabled: root.player ? root.player.canGoPrevious : false; onUsed: root.player.Previous() }
                Key { shape: root.playing ? "M3 2h3v10H3zM8 2h3v10H8z" : "M3 1.500L12 7 3 12.500z"; label: root.playing ? "Pause" : "Play"; enabled: root.player ? (root.playing ? root.player.canPause : root.player.canPlay) : false; onUsed: root.player.PlayPause() }
                Key { shape: "M10 2h2v10h-2zM2 2l7 5-7 5z"; label: "Next"; enabled: root.player ? root.player.canGoNext : false; onUsed: root.player.Next() }
            }
        }
    }
}
