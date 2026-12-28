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
    sideMetrics: boardState ? [Eitr.I18n.tr("Discs"), boardState.white, boardState.black] : []
}
