function flips(board,turn,pos) {
    if (board[pos]!==0) return []
    const taken = []
    for (let dx=-1; dx<=1; dx++) for (let dy=-1; dy<=1; dy++) {
        if (!dx && !dy) continue
        const start = taken.length
        let col = pos%8+dx, row = (pos>>3)+dy
        while (col>=0 && col<8 && row>=0 && row<8 && board[row*8+col]===-turn) {
            taken.push(row*8+col)
            col+=dx
            row+=dy
        }
        if (col<0 || col>=8 || row<0 || row>=8 || board[row*8+col]!==turn) taken.length = start
    }
    return taken
}
function legal(board,turn) {
    const moves = []
    for (let pos=0; pos<64; pos++) {
        const taken = flips(board,turn,pos)
        if (taken.length) moves.push({pos,taken})
    }
    return moves
}
function position(board,turn,last) {
    let moves = legal(board,turn)
    const passed = !moves.length
    if (passed) {
        turn = -turn
        moves = legal(board,turn)
    }
    const white = board.filter(piece => piece===1).length
    const black = board.filter(piece => piece===-1).length
    const result = moves.length ? "" : white===black ? "draw" : white>black ? "white" : "black"
    return {board,turn,moves,last,passed,white,black,result}
}
function initial() {
    const board = Array(64).fill(0)
    board[27] = board[36] = 1
    board[28] = board[35] = -1
    return position(board,-1,[])
}
function play(state,pos) {
    const move = state.moves.find(candidate => candidate.pos===pos)
    if (!move) return state
    const board = state.board.slice()
    for (const square of move.taken) board[square] = state.turn
    board[pos] = state.turn
    return position(board,-state.turn,[pos])
}
function weight(pos) {
    const col = Math.min(pos%8,7-pos%8), row = Math.min(pos>>3,7-(pos>>3))
    if (!col && !row) return 160
    if (row+col===1) return -26
    if (row===1 && col===1) return -55
    if (!row || !col) return 17
    return row===1 || col===1 ? -5 : 4
}
function evaluate(state) {
    const margin = state.white-state.black
    if (state.result) return Math.sign(margin)*10000+margin
    const mobility = state.moves.length-legal(state.board,-state.turn).length
    let score = 9*mobility*state.turn + (state.black+state.white>50 ? 4 : -1)*margin
    for (let pos=0; pos<64; pos++) score+=state.board[pos]*weight(pos)
    return score
}
function choose(state,level) {
    if (!state.moves.length) return -1
    if (!level) return state.moves[Math.floor(Math.random()*state.moves.length)].pos
    const deadline = Date.now()+[0,180,450,1100][level]
    let expired = false, count = 0, best = state.moves[0].pos
    function search(node,depth,alpha,beta) {
        if (++count%64===0 && Date.now()>=deadline) expired = true
        if (expired || !depth || node.result) return evaluate(node)*node.turn
        const moves = node.moves.slice().sort((first,second) => weight(second.pos)-weight(first.pos))
        for (const move of moves) {
            const next = play(node,move.pos)
            // A forced pass leaves the maximizing side unchanged.
            const value = next.turn===node.turn ? search(next,depth-1,alpha,beta) : -search(next,depth-1,-beta,-alpha)
            alpha = Math.max(alpha,value)
            if (alpha>=beta || expired) break
        }
        return alpha
    }
    for (let depth=1; depth<=[1,3,6,13][level]; depth++) {
        let high = -Infinity, candidate = best
        for (const move of state.moves) {
            const next = play(state,move.pos)
            const value = next.turn===state.turn ? search(next,depth-1,high,Infinity) : -search(next,depth-1,-Infinity,-high)
            if (expired) return best
            if (value>high) { high = value; candidate = move.pos }
        }
        best = candidate
        if (Math.abs(high)>=10000 || depth>=64-state.white-state.black) break
    }
    return best
}
if (typeof WorkerScript!=="undefined")
    WorkerScript.onMessage = function(request) {
        WorkerScript.sendMessage({id:request.id,pos:choose(request.state,request.level)})
    }
