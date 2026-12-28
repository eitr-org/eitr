pragma ComponentBehavior: Bound
import QtQuick
import QtQml.WorkerScript
import Eitr as Eitr
import "Dama.js" as Dama

Duel {
    id: match
    onRestart: boardState = Dama.initial(english)
    message: boardState && boardState.moves.length && boardState.moves[0].taken.length ? Eitr.I18n.tr("Capture required") : ""
    targets: boardState && path.length ? Dama.options(boardState,path).map(move => move.path[path.length]) : []
    pieces: boardState ? Dama.preview(boardState,path) : []
    soundFor: (previous,next) => next.board.filter(piece => !!piece).length<previous.board.filter(piece => !!piece).length ?
        "capture" : "move"
    grabbable: pos => !!boardState && path.length<2 && Dama.options(boardState,[pos]).length>0
    onSelected: pos => {
        if (targets.includes(pos)) {
            path = path.concat(pos)
            const move = Dama.options(boardState,path)[0]
            if (move.path.length===path.length) commit(Dama.play(boardState,move))
        } else if (path.length<2) path = path[0]===pos || !Dama.options(boardState,[pos]).length ? [] : [pos]
    }
    onRequestMove: worker.sendMessage({id:generation,state:boardState,level:app.level})
    WorkerScript {
        id: worker
        source: "Dama.js"
        onMessage: response => {
            if (response.id===match.generation && match.thinking)
                match.commit(Dama.play(match.boardState,response.move))
        }
    }
    sideMetrics: boardState ? [Eitr.I18n.tr("Pieces left"),
        pieces.filter(piece => piece>0).length, pieces.filter(piece => piece<0).length] : []
}
