pragma ComponentBehavior: Bound
import QtQuick
import Eitr as Eitr
import "Reversi.js" as Reversi

DiscDuel {
    id: match
    workerSource: "Reversi.js"
    human: -1
    autoFlip: false
    startCell: 19
    targets: boardState ? boardState.moves.map(move => move.pos) : []
    message: boardState && boardState.passed ? Eitr.I18n.tr("Opponent passed") : ""
    onRestart: boardState = Reversi.initial()
    onPlayAt: pos => {
        const next = Reversi.play(boardState,pos)
        if (next!==boardState) commit(next)
    }
    details: Component {
        Row {
            spacing: 6
            anchors.horizontalCenter: parent.horizontalCenter
            GameLabel { app: match.app; height: 32; text: Eitr.I18n.tr("Black") }
            Stone { piece: -1; width: 24; height: width; anchors.verticalCenter: parent.verticalCenter; plain: true }
            GameLabel { app: match.app; height: 32; font.pixelSize: 20; text: match.boardState ? match.boardState.black : 0 }
            GameLabel { app: match.app; height: 32; text: Eitr.I18n.tr("White") }
            Stone { piece: 1; width: 24; height: width; anchors.verticalCenter: parent.verticalCenter; plain: true }
            GameLabel { app: match.app; height: 32; font.pixelSize: 20; text: match.boardState ? match.boardState.white : 0 }
        }
    }
}
