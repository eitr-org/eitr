// Points 0..23, White travels toward 0. Bar slots 24 and 25 are signed
// like the points. Off-board checkers are implicit in the remaining total.
function bar(side) { return side>0 ? 24 : 25 }
function distance(pos,side) { return pos>=24 ? 25 : side>0 ? pos+1 : 24-pos }
function farthest(board,side) {
    let far = 0
    for (let pos=0; pos<26; pos++) if (board[pos]*side>0) far = Math.max(far,distance(pos,side))
    return far
}
function steps(board,side,die) {
    const far = farthest(board,side), moves = []
    for (let from=0; from<26; from++) {
        if (board[from]*side<=0 || (far===25 && from!==bar(side))) continue
        const dist = distance(from,side)
        if (dist<=die) {
            if (far<=6 && (dist===die || dist===far)) moves.push({from,to:-1,die})
        } else {
            const to = side>0 ? dist-die-1 : 24-dist+die
            if (board[to]*side>=-1) moves.push({from,to,die})
        }
    }
    return moves
}
function apply(board,side,move) {
    const next = board.slice()
    next[move.from]-=side
    if (move.to>=0) {
        if (next[move.to]===-side) {
            next[bar(-side)]-=side
            next[move.to] = 0
        }
        next[move.to]+=side
    }
    return next
}
function sequences(board,side,dice,unique) {
    const results = [], visited = new Set()
    let most = 0, highest = 0
    function expand(position,remaining,path) {
        if (unique) {
            const key = position.join(",")+"/"+remaining.join("")
            if (visited.has(key)) return
            visited.add(key)
        }
        let moved = false
        for (const die of new Set(remaining)) {
            const rest = remaining.slice()
            rest.splice(rest.indexOf(die),1)
            for (const move of steps(position,side,die)) {
                moved = true
                expand(apply(position,side,move),rest,path.concat(move))
            }
        }
        if (moved || !path.length || path.length<most) return
        most = path.length
        highest = Math.max(highest,path[0].die)
        results.push({board:position,path})
    }
    expand(board,dice,[])
    return results.filter(entry => entry.path.length===most && (most!==1 || entry.path[0].die===highest))
}
function dice(first,second) { return first===second ? [first,first,first,first] : [first,second] }
function die() { return Math.floor(Math.random()*6)+1 }
function roll(state,first,second) {
    if (state.result || state.dice.length || state.offer) return state
    const rolled = dice(first || die(),second || die())
    const choices = sequences(state.board,state.turn,rolled,false)
    return Object.assign({},state,{dice:rolled,choices,passed:0})
}
function initial(cube) {
    const board = Array(26).fill(0)
    for (const placement of [[23,2],[12,5],[7,3],[5,5]]) {
        board[placement[0]] = placement[1]
        board[23-placement[0]] = -placement[1]
    }
    const first = die()
    let second = die()
    while (second===first) second = die()
    return roll({board,turn:first>second ? 1 : -1,dice:[],choices:[],last:[],result:"",
        cube:!!cube,value:1,owner:0,offer:0,passed:0,points:0},first,second)
}
function borne(board,side) {
    return 15-board.reduce((total,count) => total+Math.max(0,count*side),0)
}
function victory(state,side,units) {
    return Object.assign({},state,{result:side>0 ? "white" : "black",points:state.value*units,offer:0})
}
function endTurn(state,board,last) {
    const side = state.turn
    const next = Object.assign({},state,{board,last,dice:[],choices:[],turn:-side,passed:last.length ? 0 : side})
    if (farthest(board,side)) return next
    return victory(next,side,borne(board,-side) ? 1 : farthest(board,-side)>=19 ? 3 : 2)
}
function pass(state) {
    return state.dice.length && !state.choices.length ? endTurn(state,state.board,[]) : state
}
function play(state,from,to) {
    if (state.result) return state
    const matches = state.choices.filter(entry => entry.path[0].from===from && entry.path[0].to===to)
    if (!matches.length) return state
    const move = matches[0].path[0], board = apply(state.board,state.turn,move)
    if (matches[0].path.length===1) return endTurn(state,board,[from,to])
    const choices = matches.filter(entry => entry.path[0].die===move.die)
        .map(entry => ({board:entry.board,path:entry.path.slice(1)}))
    const remaining = state.dice.slice()
    remaining.splice(remaining.indexOf(move.die),1)
    return Object.assign({},state,{board,dice:remaining,choices,last:[from,to]})
}
function canDouble(state) {
    return state.cube && !state.result && !state.offer && !state.dice.length &&
        (!state.owner || state.owner===state.turn) && state.value<64
}
function doubleOffer(state) { return canDouble(state) ? Object.assign({},state,{offer:state.turn}) : state }
function respond(state,take) {
    if (!state.offer) return state
    return take ? Object.assign({},state,{offer:0,owner:-state.offer,value:state.value*2}) : victory(state,state.offer,1)
}
function evaluate(board,side) {
    let score = 0
    for (const player of [side,-side]) {
        const far = farthest(board,player)
        if (!far) return player===side ? 10000 : -10000
        const contact = far+farthest(board,-player)>25
        let value = 0, prime = 0
        for (let pos=0; pos<26; pos++) {
            const count = board[pos]*player, dist = distance(pos,player)
            if (count<2 || pos>=24) prime = 0
            if (count<=0) continue
            value-=count*dist
            if (pos>=24) value-=count*16
            else if (contact) {
                if (count===1) value-=dist<12 ? 5 : 3
                else {
                    value+=(dist<=6 ? 5 : 2)+2*prime
                    prime++
                    value-=Math.max(0,count-4)*2
                }
            } else value-=Math.max(0,count-2)*0.8
        }
        score+=player===side ? value : -value
    }
    return score
}
// Consider all 21 unordered rolls with their true multiplicity. At greater
// depths extend only the most promising continuations to bound response time.
function choose(state,level) {
    const side = state.turn, deadline = Date.now()+[80,300,700,1500][level]
    let expired = false
    function ranked(board,player,roll) {
        const options = sequences(board,player,roll,true)
        if (!options.length) options.push({board,path:[]})
        for (const option of options) option.score = evaluate(option.board,player)
        return options.sort((first,second) => second.score-first.score)
    }
    function chance(board,player,depth) {
        let total = 0
        for (let first=1; first<=6; first++) for (let second=first; second<=6; second++) {
            if (Date.now()>deadline) { expired = true; return 0 }
            const replies = ranked(board,player,dice(first,second))
            let best = -Infinity
            for (const reply of replies.slice(0,depth>1 ? 2 : 1)) {
                const value = depth===1 || reply.score===10000 ? reply.score : -chance(reply.board,-player,depth-1)
                if (expired) return 0
                best = Math.max(best,value)
            }
            total+=best*(first===second ? 1 : 2)
        }
        return total/36
    }
    const options = ranked(state.board,side,state.dice)
    if (!level) return options[Math.floor(Math.random()*Math.min(4,options.length))].path
    let best = options[0]
    if (best.score===10000 || options.length===1) return best.path
    for (let depth=1; depth<=level; depth++) {
        const candidates = options.slice(0,depth===1 ? [0,3,6,10][level] : 2)
        for (const candidate of candidates) {
            candidate.expected = -chance(candidate.board,-side,depth)
            if (expired) return best.path
        }
        candidates.sort((first,second) => second.expected-first.expected)
        best = candidates[0]
        options.splice(0,candidates.length,...candidates)
    }
    return best.path
}
function computer(state,level) {
    if (state.offer) return respond(state,evaluate(state.board,-1)>-48)
    if (!state.dice.length && canDouble(state) && evaluate(state.board,-1)>30) return doubleOffer(state)
    const rolled = state.dice.length ? state : roll(state)
    if (!rolled.choices.length) return pass(rolled)
    let next = rolled
    for (const step of choose(rolled,level)) next = play(next,step.from,step.to)
    return next
}
if (typeof WorkerScript!=="undefined")
    WorkerScript.onMessage = function(request) {
        WorkerScript.sendMessage({id:request.id,state:computer(request.state,request.level)})
    }

function pips(board,side) {
    return board.reduce((total,count,pos) => total+Math.max(0,count*side)*distance(pos,side),0)
}
