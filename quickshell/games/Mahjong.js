// Coordinates are in half-tile units, so the Turtle's head, tail and cap
// can overlap two adjacent rows or columns.
function layout(kind) {
    const tiles = []
    function layer(widths,z) {
        widths.forEach((count,row) => {
            for (let col=0; col<count; col++)
                tiles.push({x:14-count+2*col,y:8-widths.length+2*row,z})
        })
    }
    if (kind===0) {
        layer([12,8,10,12,12,10,8,12],0)
        for (const x of [0,26,28]) tiles.push({x,y:7,z:0})
        layer([6,6,6,6,6,6],1)
        layer([4,4,4,4],2)
        layer([2,2],3)
        layer([1],4)
    } else if (kind===1) {
        layer([6,8,10,10,8,6],0)
        layer([4,6,6,4],1)
        layer([2,2],2)
    } else {
        layer([8,8,8,8],0)
        layer([4,4],1)
    }
    for (const tile of tiles) {
        tile.above = []
        tile.left = []
        tile.right = []
        tiles.forEach((other,index) => {
            if (Math.abs(other.y-tile.y)>=2) return
            const dx = other.x-tile.x
            if (other.z>tile.z && Math.abs(dx)<2) tile.above.push(index)
            if (other.z===tile.z && Math.abs(dx)===2) (dx<0 ? tile.left : tile.right).push(index)
        })
    }
    return tiles
}
function free(tiles,board,pos) {
    const tile = tiles[pos]
    if (!tile || board[pos]<0) return false
    const occupied = index => board[index]>=0
    return !tile.above.some(occupied) && (!tile.left.some(occupied) || !tile.right.some(occupied))
}
function available(tiles,board) {
    const moves = []
    for (let pos=0; pos<board.length; pos++) if (free(tiles,board,pos)) moves.push(pos)
    return moves
}
function draw(pool) { return pool.splice(Math.floor(Math.random()*pool.length),1)[0] }
function peel(tiles,board) {
    const remaining = board.slice(), path = []
    let count = board.filter(face => face>=0).length
    while (count) {
        const moves = available(tiles,remaining)
        if (moves.length<2) return null
        // Clear raised tiles early to avoid stranding a vertical stack.
        const ranked = moves.map(pos => ({pos,rank:tiles[pos].z*2+Math.random()*3}))
        ranked.sort((first,second) => second.rank-first.rank)
        const pair = [ranked[0].pos,ranked[1].pos]
        for (const pos of pair) remaining[pos] = -1
        path.push(pair)
        count-=2
    }
    return path
}
function arrange(state,pairs,guarantee) {
    const board = state.board.slice()
    let path = null
    if (guarantee) for (let attempt=0; attempt<8 && !path; attempt++) path = peel(state.tiles,board)
    if (guarantee && !path) {
        // A player can leave the last matching tiles directly stacked.
        // Repack those survivors into the footprint of a fresh solvable deal.
        const full = board.map(face => 0)
        path = peel(state.tiles,full)
        if (!path) return null
        path = path.slice(-pairs.length)
        board.fill(-1)
    }
    if (path) {
        for (const pair of path) board[pair[0]] = board[pair[1]] = draw(pairs)
    } else {
        const bag = pairs.concat(pairs)
        for (let pos=0; pos<board.length; pos++) if (board[pos]>=0) board[pos] = draw(bag)
    }
    return Object.assign({},state,{board,path:path || [],left:board.filter(face => face>=0).length})
}
function initial(kind,level) {
    const tiles = layout(kind), faces = Array.from({length:36},(value,index) => index)
    const pairs = []
    while (pairs.length<tiles.length/2) {
        const bag = faces.slice()
        while (bag.length && pairs.length<tiles.length/2) pairs.push(draw(bag))
    }
    const state = {tiles,board:tiles.map(tile => 0),shuffles:[5,3,2,1][level],result:""}
    let deal
    do { deal = arrange(state,pairs.slice(),level<2) } while (!deal || !hint(deal).length)
    return deal
}
function shuffle(state) {
    if (!state.shuffles || state.result) return state
    const faces = state.board.filter(face => face>=0).sort((first,second) => first-second)
    const pairs = faces.filter((face,index) => index%2===0)
    const next = arrange(state,pairs,true)
    if (!next) return state
    next.shuffles--
    return next
}
function matches(state,first,second) {
    return first!==second && state.board[first]===state.board[second] &&
        free(state.tiles,state.board,first) && free(state.tiles,state.board,second)
}
function hint(state) {
    for (const pair of state.path) if (matches(state,pair[0],pair[1])) return pair
    const seen = {}
    for (const pos of available(state.tiles,state.board)) {
        const face = state.board[pos]
        if (seen[face]!==undefined) return [seen[face],pos]
        seen[face] = pos
    }
    return []
}
function remove(state,first,second) {
    if (!matches(state,first,second)) return state
    const board = state.board.slice()
    board[first] = board[second] = -1
    const next = Object.assign({},state,{board,left:state.left-2})
    next.result = !next.left ? "won" : !next.shuffles && !hint(next).length ? "lost" : ""
    return next
}
