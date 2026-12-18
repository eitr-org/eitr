pragma ComponentBehavior: Bound
import QtQuick
import Eitr as Eitr
import "Four.js" as Four

DiscDuel {
    id: match
    gravity: true
    autoFlip: false
    columns: 7
    rows: 6
    startCell: 3
    workerSource: "Four.js"
    onRestart: boardState = Four.initial()
    onPlayAt: pos => {
        const next = Four.play(boardState,pos)
        if (next!==boardState) commit(next)
    }
    details: Component {
        GameLabel {
            app: match.app; text: Eitr.I18n.tr("Choose a column")
            wrapMode: Text.Wrap; horizontalAlignment: Text.AlignHCenter
        }
    }
}
