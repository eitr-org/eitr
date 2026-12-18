pragma ComponentBehavior: Bound
import QtQuick
import QtQml.WorkerScript

Duel {
    id: match
    required property url workerSource
    discs: true
    signal playAt(int pos)
    onRequestMove: worker.sendMessage({id:generation,state:boardState,level:app.level})
    onSelected: pos => playAt(gravity ? pos%columns : pos)
    WorkerScript {
        id: worker
        source: match.workerSource
        onMessage: response => {
            if (response.id===match.generation && match.thinking) match.playAt(response.pos)
        }
    }
}
