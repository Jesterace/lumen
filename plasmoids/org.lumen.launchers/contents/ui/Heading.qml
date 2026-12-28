import QtQuick

Rectangle {
    property alias text: label.text
    implicitHeight: label.implicitHeight + 8
    implicitWidth: label.implicitWidth + 16
    radius: 3
    color: "#4c6075"
    Text {
        id: label
        anchors { fill: parent; leftMargin: 8; rightMargin: 8 }
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
        color: "white"
        font.family: Qt.application.font.family
        font.pointSize: Qt.application.font.pointSize
        font.bold: true
        textFormat: Text.PlainText
    }
}
