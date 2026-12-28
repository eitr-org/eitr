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
    placeable: pos => !!boardState && boardState.board[pos%columns]===0
    onRestart: boardState = Four.initial()
    onPlayAt: pos => {
        const next = Four.play(boardState,pos)
        if (next!==boardState) commit(next)
    }
    metrics: boardState ? [Eitr.I18n.tr("Moves"), boardState.count+" / 42"] : []
}
