import QtQuick

Rectangle {
    id: root
    color: "#F0EDF2"

    // KSplash actualiza stage durante el arranque; se conserva la propiedad esperada.
    property int stage

    Image {
        anchors.fill: parent
        source: "file:///usr/share/wallpapers/ZankouriaLight/contents/images/1920x1080.png"
        fillMode: Image.PreserveAspectCrop
        asynchronous: true
    }

    Rectangle {
        anchors.fill: parent
        color: "#F0EDF2"
        opacity: 0.25
    }

    Rectangle {
        id: card
        width: Math.min(root.width * 0.42, 400)
        height: width
        anchors.centerIn: parent
        radius: 28
        color: "#F214121A"
        border.color: "#3A3444"
        border.width: 1

        Column {
            anchors.centerIn: parent
            spacing: 16

            Image {
                anchors.horizontalCenter: parent.horizontalCenter
                source: "images/symbol.svg"
                sourceSize.width: 128
                sourceSize.height: 128
                width: 128
                height: 128
                asynchronous: true
                Accessible.name: "Zankouria Linux"
                Accessible.role: Accessible.Graphic
            }

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: "ZANKOURIA"
                color: "#D5D7E0"
                font.pixelSize: 30
                font.bold: true
                font.letterSpacing: 3
                Accessible.name: text
                Accessible.role: Accessible.StaticText
            }

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: "LINUX"
                color: "#D99AAE"
                font.pixelSize: 16
                font.letterSpacing: 6
                Accessible.name: text
                Accessible.role: Accessible.StaticText
            }
        }
    }
}
