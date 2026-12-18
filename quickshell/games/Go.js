const letters = "ABCDEFGHJKLMNOPQRST"
function vertex(size,pos) {
    return pos===-1 ? "pass" : letters[pos%size]+(size-Math.floor(pos/size))
}
function parse(size,text) {
    const token = text.trim().toUpperCase()
    if (token==="PASS") return -1
    const col = letters.indexOf(token[0]), row = size-Number(token.slice(1))
    return /^[A-HJ-T][1-9][0-9]?$/.test(token) && col>=0 && col<size && row>=0 && row<size ? row*size+col : -2
}
function color(side) { return side===1 ? "white" : "black" }
function stars(size) {
    const gap = size===9 ? 2 : 3, far = size-1-gap, mid = (size-1)/2
    const points = [gap*size+far,far*size+gap,gap*size+gap,far*size+far,mid*size+mid]
    if (size===19) points.push(mid*size+gap,mid*size+far,gap*size+mid,far*size+mid)
    return points
}
function initial(size,chinese,level,computer) {
    const board = Array(size*size).fill(0), handicap = computer ? [3,2,0,0][level] : 0
    const setup = stars(size).slice(0,handicap)
    for (const pos of setup) board[pos] = -1
    return {size,chinese,setup,board,turn:handicap ? 1 : -1,komi:handicap ? 0.5 : chinese ? 7.5 : 6.5,
        last:[],line:[],previous:"",captured:[0,0],passes:0,review:false,dead:[],result:""}
}
function neighbors(pos,size) {
    const points = []
    if (pos%size) points.push(pos-1)
    if (pos%size<size-1) points.push(pos+1)
    if (pos>=size) points.push(pos-size)
    if (pos<size*(size-1)) points.push(pos+size)
    return points
}
function group(board,size,pos) {
    const stones = [pos], edges = new Set()
    for (let index=0; index<stones.length; index++) {
        for (const other of neighbors(stones[index],size)) {
            if (board[other]!==board[pos]) edges.add(board[other])
            else if (!stones.includes(other)) stones.push(other)
        }
    }
    return {stones,edges}
}
function play(state,pos) {
    if (state.result || state.review || (pos!==-1 && state.board[pos]!==0)) return state
    const board = state.board.slice(), captured = state.captured.slice(), side = state.turn
    if (pos!==-1) {
        board[pos] = side
        for (const other of neighbors(pos,state.size)) {
            if (board[other]!==-side) continue
            const chain = group(board,state.size,other)
            if (chain.edges.has(0)) continue
            for (const taken of chain.stones) board[taken] = 0
            captured[side>0 ? 1 : 0]+=chain.stones.length
        }
        if (!group(board,state.size,pos).edges.has(0) || board.join(",")===state.previous) return state
    }
    const passes = pos===-1 ? state.passes+1 : 0
    const line = state.line.concat("play "+color(side)+" "+vertex(state.size,pos))
    return Object.assign({},state,{board,captured,passes,line,previous:state.board.join(","),turn:-side,
        last:pos<0 ? [] : [pos],review:passes===2})
}
function mark(state,pos) {
    if (!state.review || !state.board[pos] || state.result) return state
    const chain = group(state.board,state.size,pos).stones
    const dead = state.dead.includes(pos) ? state.dead.filter(cell => !chain.includes(cell)) : state.dead.concat(chain)
    return Object.assign({},state,{dead})
}
function score(state) {
    const board = state.board.slice(), territory = Array(board.length).fill(0), seen = new Set()
    const totals = state.chinese ? [0,0] : state.captured.slice()
    totals[1]+=state.komi
    for (const pos of state.dead) {
        if (!state.chinese) totals[board[pos]>0 ? 0 : 1]++
        board[pos] = 0
    }
    for (let pos=0; pos<board.length; pos++) {
        if (board[pos]) {
            if (state.chinese) totals[board[pos]>0 ? 1 : 0]++
        } else if (!seen.has(pos)) {
            const region = group(board,state.size,pos)
            const owner = region.edges.size===1 ? (region.edges.has(1) ? 1 : -1) : 0
            for (const cell of region.stones) {
                seen.add(cell)
                territory[cell] = owner
                if (owner) totals[owner>0 ? 1 : 0]++
            }
        }
    }
    return {territory,totals,board}
}
function finish(state) {
    if (!state.review) return state
    const tally = score(state)
    return Object.assign({},state,tally,{review:false,dead:[],result:tally.totals[0]>tally.totals[1] ? "black" : "white"})
}
function setupCommands(state) {
    return ["boardsize "+state.size,"clear_board","komi "+state.komi]
        .concat(state.setup.map(pos => "play black "+vertex(state.size,pos)),state.line)
}
function engine(level,chinese) {
    return ["sh","-c",'exec gnugo "$@"',"gnugo","--mode","gtp","--level",String([1,4,7,10][level]),
        chinese ? "--chinese-rules" : "--japanese-rules"]
}
function reply(state,text) {
    if (text.trim().toLowerCase()==="resign") return Object.assign({},state,{result:color(-state.turn)})
    return play(state,parse(state.size,text))
}
