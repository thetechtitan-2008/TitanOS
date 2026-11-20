// TitanOS experimental installer slideshow: static, local assets only.
// This does not replace Calamares installation or disk-safety controls.
import QtQuick 2.0;
import calamares.slideshow 1.0;

Presentation {
    id: presentation

    Slide {
        Image {
            id: cosmos
            source: "file:///usr/share/plymouth/themes/titanos/titan-cosmos-boot.png"
            width: 720
            height: 370
            fillMode: Image.PreserveAspectCrop
            anchors.centerIn: parent
        }
        Rectangle {
            anchors.fill: cosmos
            color: "#070b1a"
            opacity: 0.48
        }
        Text {
            anchors.horizontalCenter: cosmos.horizontalCenter
            anchors.verticalCenter: cosmos.verticalCenter
            anchors.verticalCenterOffset: -46
            text: qsTr("TitanOS")
            color: "#f4f5ff"
            font.pixelSize: 48
            font.bold: true
            font.letterSpacing: 5
        }
        Text {
            anchors.horizontalCenter: cosmos.horizontalCenter
            anchors.verticalCenter: cosmos.verticalCenter
            anchors.verticalCenterOffset: 16
            text: qsTr("Powered by Abhiram R Ajay")
            color: "#86e3ea"
            font.pixelSize: 21
            font.bold: true
            font.letterSpacing: 2
        }
        Text {
            anchors.horizontalCenter: cosmos.horizontalCenter
            anchors.bottom: cosmos.bottom
            anchors.bottomMargin: 20
            width: 640
            wrapMode: Text.WordWrap
            horizontalAlignment: Text.AlignHCenter
            text: qsTr("Installing TitanOS 0.4 Alpha on your virtual disk. Please keep this window open until the installer finishes.")
            color: "#e7e8ff"
            font.pixelSize: 16
        }
    }
}
