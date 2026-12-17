import QtQuick

Rectangle {
    id: root
    color: "#F4F1F7"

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
        color: "#F4F1F7"
        opacity: 0.20
    }

    Rectangle {
        id: card
        width: Math.min(root.width * 0.42, 400)
        height: width
        anchors.centerIn: parent
        radius: 28
        color: "#F2201D29"
        border.color: "#75608F"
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
                color: "#ECEAF2"
                font.pixelSize: 30
                font.bold: true
                font.letterSpacing: 3
                Accessible.name: text
                Accessible.role: Accessible.StaticText
            }

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: "LINUX"
                color: "#DCA8C2"
                font.pixelSize: 16
                font.letterSpacing: 6
                Accessible.name: text
                Accessible.role: Accessible.StaticText
            }
        }
    }
}
