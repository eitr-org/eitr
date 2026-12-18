// Positive men (1) and kings (2) play up the board. English black opens.
var diagonals = [-9,-7,7,9]
function valid(from,to) { return to>=0 && to<64 && Math.abs(from%8-to%8)===1 }
function legal(state) {
    const board = state.board.slice(), turn = state.turn, english = state.english
    const captures = [], quiet = []
    function explore(piece,path,taken) {
        const pos = path[path.length-1], flying = !english && Math.abs(piece)===2
        let extended = false
        for (const step of diagonals) {
            const back = Math.abs(piece)===1 && turn*step>0
            if (english && back) continue
            let target = pos+step
            while (valid(target-step,target) && !board[target]) {
                if (!taken.length && !back && !captures.length)
                    quiet.push({path:[pos,target],taken:[]})
                if (!flying) break
                target += step
            }
            // Jumped pieces remain blockers until the entire turn ends.
            if (!valid(target-step,target) || board[target]*turn>=0 || taken.includes(target)) continue
            for (let dest=target+step; valid(dest-step,dest) && !board[dest]; dest+=step) {
                extended = true
                explore(piece,path.concat(dest),taken.concat(target))
                if (!flying) break
            }
        }
        if (!extended && taken.length) captures.push({path:path,taken:taken})
    }
    for (let from=0; from<64; from++) {
        const piece = board[from]
        if (piece*turn<=0) continue
        board[from] = 0
        explore(piece,[from],[])
        board[from] = piece
    }
    if (!captures.length) return quiet
    if (english) return captures
    const most = captures.reduce((best,move) => Math.max(best,move.taken.length),0)
    return captures.filter(move => move.taken.length===most)
}
function advance(state,move) {
    const board = state.board.slice(), from = move.path[0], to = move.path[move.path.length-1]
    const piece = board[from]
    board[from] = 0
    for (const pos of move.taken) board[pos] = 0
    board[to] = (to>>3)===(piece>0 ? 0 : 7) ? state.turn*2 : piece
    return {board:board,turn:-state.turn,english:state.english,last:move.path,
        quiet:move.taken.length || Math.abs(piece)===1 ? 0 : state.quiet+1}
}
function mainDiagonal(pos) { return pos%8+(pos>>3)===7 }
// CBD CODEX 2020 art. 59 D-F. Normalize the lone king to white.
function blockade(king,opponents,turn) {
    const rotate = index => turn>0 ? index : 63-index
    if (!mainDiagonal(opponents.king)) return false
    const pos = rotate(king), file = pos%8, rank = 7-(pos>>3)
    const men = opponents.men.map(rotate)
    // a5-e1, e1-h4 or c1-h6, with both opposing men still behind the guard.
    if (file+rank===4 && men.every(index => index%8+7-(index>>3)>4)) return true
    return [4,2].some(delta => file-rank===delta && men.every(index => index%8-7+(index>>3)<delta))
}
function limit(board) {
    const sides = [{men:[],kings:0},{men:[],kings:0}]
    for (let pos=0; pos<64; pos++) {
        const piece = board[pos]
        if (!piece) continue
        const group = sides[piece>0 ? 0 : 1]
        if (Math.abs(piece)===1) group.men.push(pos)
        else { group.kings++; group.king = pos }
    }
    if (sides.some(group => !group.kings)) return 0
    for (let index=0; index<2; index++) {
        const lone = sides[index], other = sides[1-index]
        if (lone.kings+lone.men.length !== 1) continue
        const count = other.kings+other.men.length
        if (count===1) return 4
        if (count===2 || (count===3 && (mainDiagonal(lone.king) ||
            (other.men.length===2 && blockade(lone.king,other,index===0 ? 1 : -1))))) return 10
    }
    return sides.every(group => group.kings===2 && !group.men.length) ||
        sides.every(group => group.kings===1 && group.men.length===1) ? 10 : 0
}
function position(state,previous) {
    state.moves = legal(state)
    const key = state.turn+":"+state.board.join(",")
    state.keys = (previous ? previous.keys : []).concat(key)
    state.limit = state.english ? 0 : limit(state.board)
    state.count = previous && previous.limit===state.limit ? previous.count+1 : 0
    state.result = !state.moves.length ? (state.turn>0 ? "black" : "white") :
        state.keys.filter(value => value===key).length>=3 ? "repeat" :
        state.quiet>=(state.english ? 80 : 40) || (state.limit && state.count>=state.limit) ? "draw" : ""
    return state
}
function initial(english) {
    const board = Array(64).fill(0)
    for (let index=0; index<64; index++)
        if ((index%8+(index>>3))%2) board[index] = index<24 ? -1 : index>=40 ? 1 : 0
    return position({board:board,english:english,turn:english ? -1 : 1,quiet:0,last:[]})
}
function play(state,move) { return position(advance(state,move),state) }
function options(state,path) {
    return state.moves.filter(move => path.every((pos,index) => move.path[index]===pos))
}
function evaluate(state) {
    let score = 0
    for (let pos=0; pos<64; pos++) {
        const piece = state.board[pos]
        if (!piece) continue
        const row = pos>>3, center = 7-Math.abs(3.5-pos%8)-Math.abs(3.5-row)
        const value = Math.abs(piece)===2 ? (state.english ? 170 : 325)+center*3 :
            100+center*2+(piece>0 ? 7-row : row)*4+(row===0 || row===7 ? 8 : 0)
        score += piece>0 ? value : -value
    }
    return score*state.turn
}
function choose(state,level) {
    const depth = [1,4,7,12][level], noise = [140,25,6,1][level]
    const deadline = Date.now()+[75,160,420,950][level]
    let nodes = 0, expired = false, best = state.moves[0]
    function search(node,left,alpha,beta) {
        if (++nodes%128===0 && Date.now()>=deadline) expired = true
        if (expired) return 0
        const moves = legal(node)
        if (!moves.length) return -10000-left
        if (node.quiet>=(node.english ? 80 : 40)) return 0
        if (left<=0 && (!moves[0].taken.length || left<=-4 || level===0)) return evaluate(node)
        for (const move of moves) {
            alpha = Math.max(alpha,-search(advance(node,move),left-1,-beta,-alpha))
            if (alpha>=beta || expired) break
        }
        return alpha
    }
    for (let iteration=1; iteration<=depth; iteration++) {
        let winner = best, score = -Infinity
        for (const move of [best].concat(state.moves.filter(candidate => candidate!==best))) {
            const next = play(state,move)
            const value = next.result && next.moves.length ? 0 : -search(next,iteration-1,-Infinity,Infinity)
            if (expired) return best
            const adjusted = value+noise*Math.random()
            if (adjusted>score) { score = adjusted; winner = move }
        }
        best = winner
    }
    return best
}
if (typeof WorkerScript !== "undefined")
    WorkerScript.onMessage = function(request) {
        WorkerScript.sendMessage({id:request.id,move:choose(request.state,request.level)})
    }
function preview(state,path) {
    if (path.length<2) return state.board
    const board = state.board.slice(), piece = board[path[0]]
    board[path[0]] = 0
    board[path[path.length-1]] = piece
    return board
}
