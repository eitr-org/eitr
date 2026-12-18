const width = 10, height = 20
const shapes = [
    [[0,1],[1,1],[2,1],[3,1]], [[0,0],[1,0],[0,1],[1,1]],
    [[0,1],[1,1],[2,1],[1,0]], [[0,0],[0,1],[1,1],[2,1]],
    [[2,0],[0,1],[1,1],[2,1]], [[1,0],[2,0],[0,1],[1,1]], [[0,0],[1,0],[1,1],[2,1]]
]
function cells(piece) {
    const size = piece.kind===0 ? 4 : piece.kind===1 ? 2 : 3
    return shapes[piece.kind].map(offset => {
        let col = offset[0], row = offset[1]
        for (let turn=0; turn<piece.rotation; turn++) {
            const old = col
            col = size-1-row
            row = old
        }
        return [piece.x+col,piece.y+row]
    })
}
function fits(board,piece) {
    return cells(piece).every(point => point[0]>=0 && point[0]<width && point[1]>=-2 &&
        point[1]<height && !board[point[1]*width+point[0]])
}
function piece(kind) { return {kind,x:kind===1 ? 4 : 3,y:0,rotation:0} }
function spawn(state,kind) {
    const queue = state.queue.slice()
    if (queue.length<5) {
        const bag = [0,1,2,3,4,5,6]
        while (bag.length) queue.push(bag.splice(Math.floor(Math.random()*bag.length),1)[0])
    }
    const active = piece(kind===undefined ? queue.shift() : kind)
    return Object.assign({},state,{queue,active,result:fits(state.board,active) ? "" : "lost"})
}
function initial(level) {
    return spawn({width,height,board:Array(width*height).fill(0),queue:[],hold:-1,held:false,lines:0,
        score:0,interval:[850,600,390,220][level]})
}
function offset(active,dx,dy,rotate) {
    return {x:active.x+dx,y:active.y+dy,kind:active.kind,rotation:(active.rotation+4+(rotate || 0))%4}
}
function ghost(state) {
    let active = state.active
    while (fits(state.board,offset(active,0,1))) active = offset(active,0,1)
    return active
}
function lock(state) {
    const board = state.board.slice()
    for (const point of cells(state.active)) {
        if (point[1]<0) return Object.assign({},state,{result:"lost"})
        board[point[1]*width+point[0]] = state.active.kind+1
    }
    let cleared = 0
    for (let row=height-1; row>=0; row--) {
        if (board.slice(row*width,(row+1)*width).includes(0)) continue
        board.splice(row*width,width)
        board.unshift(...Array(width).fill(0))
        cleared++
        row++
    }
    const lines = state.lines+cleared, tier = Math.floor(state.lines/10)
    const score = state.score+[0,100,300,500,850][cleared]*(1+tier)
    const interval = Math.max(65,Math.floor(lines/10)>tier ? Math.round(state.interval*0.83) : state.interval)
    return spawn(Object.assign({},state,{board,score,lines,interval,held:false}))
}
function move(state,action) {
    if (state.result) return state
    const active = state.active
    if (action==="hold") {
        if (state.held) return state
        return spawn(Object.assign({},state,{hold:active.kind,held:true}),state.hold<0 ? undefined : state.hold)
    }
    if (action==="drop") {
        const landed = ghost(state)
        return lock(Object.assign({},state,{active:landed,score:state.score+2*(landed.y-active.y)}))
    }
    if (action==="rotate" || action==="reverse") {
        for (const kick of [[0,0],[-1,0],[1,0],[-2,0],[2,0],[0,-1],[0,-2],[-1,-1],[1,-1]]) {
            const rotated = offset(active,kick[0],kick[1],action==="rotate" ? 1 : -1)
            if (fits(state.board,rotated)) return Object.assign({},state,{active:rotated})
        }
        return state
    }
    const down = action==="down" || action==="tick"
    const next = offset(active,action==="left" ? -1 : action==="right" ? 1 : 0,down ? 1 : 0)
    if (!fits(state.board,next)) return down ? lock(state) : state
    return Object.assign({},state,{active:next,score:state.score+(action==="down" ? 1 : 0)})
}
function frame(state) {
    const board = state.board.slice()
    if (!state.result) for (const piece of [ghost(state),state.active])
        for (const point of cells(piece)) board[point[1]*width+point[0]] = (piece===state.active ? 1 : -1)*(piece.kind+1)
    return board
}
