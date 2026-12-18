var order = [3,2,4,1,5,0,6]
function landing(board,col) {
    if (col<0 || col>=7) return -1
    for (let pos=35+col; pos>=0; pos-=7) if (!board[pos]) return pos
    return -1
}
function line(board,pos,side) {
    for (const step of [1,7,6,8]) {
        const run = [pos]
        for (const direction of [-step,step]) {
            let prev = pos
            for (let cell=pos+direction; board[cell]===side && Math.abs(cell%7-prev%7)<=1; cell+=direction) {
                run.push(cell)
                prev = cell
            }
        }
        if (run.length>=4) return run
    }
    return []
}
function initial() { return {board:Array(42).fill(0),turn:1,last:[],result:"",count:0} }
function play(state,col) {
    const board = state.board.slice(), pos = landing(board,col)
    if (state.result || pos<0) return state
    board[pos] = state.turn
    const run = line(board,pos,state.turn), count = state.count+1
    return {board,turn:-state.turn,count,last:run.length ? run : [pos],
        result:run.length ? (state.turn>0 ? "white" : "black") : count===42 ? "draw" : ""}
}

// Seven bits per column including a sentinel. Each key encodes
// the current player's stones plus the occupancy mask (adding a constant gives the next playable bits).
function choose(state,level) {
    if (state.result) return -1
    const board = state.board.slice(), tops = order.map((value,index) => landing(board,index))
    const windows = []
    for (let start=0; start<42; start++) for (const delta of [1,7,6,8]) {
        if (start+3*delta>=42 || (delta===6 && start%7<3) || ((delta===1 || delta===8) && start%7>3)) continue
        windows.push([start,start+delta,start+2*delta,start+3*delta])
    }
    const powers = [], bits = [0,0]
    let mask = 0
    for (let pos=0; pos<42; pos++) {
        const bit = Math.pow(2,pos%7*7+5-Math.floor(pos/7))
        powers.push(bit)
        if (board[pos]) { mask+=bit; bits[board[pos]>0 ? 1 : 0]+=bit }
    }
    function evaluate(side) {
        let score = 0
        for (const cells of windows) {
            let own = 0, other = 0, open = 0
            for (let index=0; index<4; index++) {
                const pos = cells[index]
                if (board[pos]===side) own++
                else if (board[pos]) other++
                else open = pos
            }
            if (own && other) continue
            const value = own || other
            if (value) score+=(own ? 1 : -1)*(value===3 ? (tops[open%7]===open ? 90 : 22) : value===2 ? 5 : 1)
        }
        return score
    }
    function wins(pos,side) {
        for (const step of [1,7,6,8]) {
            let count = 1
            for (let sign=-1; sign<=1; sign+=2) {
                const delta = step*sign
                for (let cell=pos+delta; board[cell]===side && Math.abs(cell%7-(cell-delta)%7)<=1; cell+=delta) count++
            }
            if (count>=4) return true
        }
        return false
    }
    const legal = order.filter(col => tops[col]>=0)
    if (!legal.length) return -1
    for (const side of [state.turn,-state.turn]) {
        const forced = legal.find(col => wins(tops[col],side))
        if (forced!==undefined && (level || side===state.turn)) return forced
    }
    if (!level && Math.random()<0.6) return legal[Math.floor(Math.random()*legal.length)]
    if (!state.count && level>=2) return 3
    const deadline = Date.now()+[60,220,600,1700][level]
    const cache = new Map()
    let nodes = 0, expired = false, best = legal[0]
    function search(side,depth,ply,alpha,beta) {
        if (++nodes%256===0 && Date.now()>=deadline) expired = true
        if (expired || state.count+ply===42) return 0
        const index = side>0 ? 1 : 0, key = bits[index]+mask
        const hit = cache.get(key), lower = alpha
        if (hit && hit.depth>=depth && (!hit.flag || (hit.flag>0 ? hit.score>=beta : hit.score<=alpha))) return hit.score
        let forced = -1, double = false
        for (const col of order) {
            const pos = tops[col]
            if (pos<0) continue
            if (wins(pos,side)) return 10000-ply
            if (wins(pos,-side)) {
                if (forced!==-1) double = true
                forced = col
            }
        }
        if (double) return ply-9999
        if (depth<=0 && forced<0) return evaluate(side)
        let score = -Infinity, choice = -1
        const first = hit ? hit.choice : 3
        for (let rank=-1; rank<7; rank++) {
            const col = rank<0 ? first : order[rank], pos = tops[col]
            if (pos<0 || (rank>=0 && col===first) || (forced>=0 && forced!==col)) continue
            board[pos] = side
            tops[col]-=7
            mask+=powers[pos]
            bits[index]+=powers[pos]
            const value = -search(-side,depth-1,ply+1,-beta,-alpha)
            bits[index]-=powers[pos]
            mask-=powers[pos]
            tops[col]+=7
            board[pos] = 0
            if (expired) return 0
            if (value>score) { score = value; choice = col }
            alpha = Math.max(alpha,score)
            if (alpha>=beta) break
        }
        if (!ply) best = choice
        if (cache.size<250000) cache.set(key,{depth,score,choice,flag:score<=lower ? -1 : score>=beta ? 1 : 0})
        return score
    }
    for (let depth=1; depth<=Math.min([2,5,9,42][level],42-state.count); depth++) {
        const score = search(state.turn,depth,0,-Infinity,Infinity)
        if (expired || Math.abs(score)>9000) break
    }
    return best
}
if (typeof WorkerScript!=="undefined")
    WorkerScript.onMessage = function(request) {
        WorkerScript.sendMessage({id:request.id,pos:choose(request.state,request.level)})
    }
