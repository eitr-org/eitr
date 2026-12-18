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
    details: Component {
        Column {
            spacing: 10
            GameButton {
                app: match.app; width: parent.width; selected: !match.english
                text: Eitr.I18n.tr("Brazilian Dama")
                onClicked: { match.english = false; match.app.reset() }
            }
            GameButton {
                app: match.app; width: parent.width; selected: match.english
                text: Eitr.I18n.tr("English Checkers")
                onClicked: { match.english = true; match.app.reset() }
            }
        }
    }
}
