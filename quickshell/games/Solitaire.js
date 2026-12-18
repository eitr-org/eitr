// Tableau 0..6, stock 7, waste 8, foundations 9..12. Cards are suit*13+rank (0 = ace).
function rank(card) { return card%13 }
function suit(card) { return Math.floor(card/13) }
function top(pile) { return pile[pile.length-1] }
function deal(level) {
    const deck = Array.from({length:52}, (value,index) => index)
    for (let index=51; index>0; index--) {
        const pick = Math.floor(Math.random()*(index+1)), card = deck[pick]
        deck[pick] = deck[index]
        deck[index] = card
    }
    const piles = []
    for (let col=0; col<7; col++) piles.push(deck.splice(0,col+1))
    return {piles:piles.concat([deck,[],[],[],[],[]]),hidden:[0,1,2,3,4,5,6],
        draw:level===0 ? 1 : 3, passes:[0,0,3,1][level], pass:1, moves:0, result:""}
}
function canDraw(state) {
    return state.piles[7].length>0 || (state.piles[8].length>0 && (!state.passes || state.pass<state.passes))
}
function source(state,from,index) {
    const pile = state.piles[from]
    return from!==7 && index>=0 && index<pile.length && (from<7 ? index>=state.hidden[from] : index===pile.length-1)
}
function fits(card,target) {
    return target===undefined ? rank(card)===12 : rank(card)+1===rank(target) && suit(card)%2!==suit(target)%2
}
function valid(state,from,index,to) {
    if (from===to || to<0 || to===7 || to===8 || !source(state,from,index)) return false
    const pile = state.piles[from], card = pile[index]
    if (to>=9) return to===9+suit(card) && index===pile.length-1 && rank(card)===state.piles[to].length
    return fits(card,top(state.piles[to]))
}
function apply(state,move) {
    const piles = state.piles.slice(), hidden = state.hidden.slice()
    const next = {piles:piles,hidden:hidden,draw:state.draw,passes:state.passes,pass:state.pass,
        moves:state.moves+1,result:""}
    const from = move.from, to = move.to
    if (from===7) {
        if (piles[7].length) {
            piles[8] = piles[8].concat(piles[7].slice(-state.draw).reverse())
            piles[7] = piles[7].slice(0,-state.draw)
        } else {
            piles[7] = piles[8].slice().reverse()
            piles[8] = []
            next.pass++
        }
    } else {
        piles[to] = piles[to].concat(piles[from].slice(move.index))
        piles[from] = piles[from].slice(0,move.index)
        if (from<7 && hidden[from]>0 && piles[from].length===hidden[from]) hidden[from]--
        if (to>=9 && piles.slice(9).every(pile => pile.length===13)) next.result = "won"
    }
    return next
}
function foundation(state,from) {
    const pile = state.piles[from], index = pile.length-1, to = 9+suit(top(pile))
    return valid(state,from,index,to) ? {from:from,index:index,to:to} : null
}
function candidates(state,solving) {
    const moves = []
    for (let from=0; from<(solving ? 9 : 13); from++) {
        const pile = state.piles[from]
        if (from===7 || !pile.length) continue
        const home = foundation(state,from)
        if (home) {
            home.priority = rank(top(pile))<2 ? 100 : 35
            moves.push(home)
        }
        const first = from<7 ? state.hidden[from] : pile.length-1
        for (let index=first; index<pile.length; index++) {
            let empty = false
            for (let to=0; to<7; to++) {
                if (!valid(state,from,index,to)) continue
                if (!state.piles[to].length) {
                    if (empty || (from<7 && index===0)) continue
                    empty = true
                }
                const reveal = from<7 && index===first && index>0
                moves.push({from:from,index:index,to:to,priority:reveal ? 70+index :
                    from===8 ? 30 : from>=9 ? -10 : index===first ? 12 : 0})
            }
        }
    }
    if (canDraw(state)) moves.push({from:7,to:8,priority:5})
    return moves.sort((left,right) => right.priority-left.priority)
}
function signature(state) {
    return state.piles.map(pile => pile.join(",")).join("/")+":"+state.hidden.join(",")
}
// A bounded search is a certificate of winnability, never a proof of impossibility.
// Ignore moves back from foundations, symmetric empty columns and repeated passes.
function solve(state,budget) {
    const seen = new Set(), deadline = Date.now()+budget, path = []
    function visit(current) {
        if (current.result==="won") return true
        if (path.length>=220 || seen.size>=2600 || Date.now()>=deadline) return false
        const key = signature(current)
        if (seen.has(key)) return false
        seen.add(key)
        for (const move of candidates(current,true)) {
            path.push(move)
            if (visit(apply(current,move))) return true
            path.pop()
        }
        return false
    }
    return visit(state) ? path : null
}
function hint(state,solution) {
    if (solution && solution.length) return solution[0]
    const moves = candidates(state,false)
    return moves.length ? moves[0] : null
}
function finish(state) {
    if (state.hidden.some(count => count) || state.piles[7].length || state.piles[8].length) return state
    while (!state.result) {
        let move = null
        for (let col=0; col<7 && !move; col++) move = foundation(state,col)
        if (!move) break
        state = apply(state,move)
    }
    return state
}
function attempt(level,budget) {
    const state = deal(level)
    const solution = level<2 ? solve(state,budget) : []
    return solution ? {state:state,solution:solution} : null
}
if (typeof WorkerScript !== "undefined")
    WorkerScript.onMessage = function(request) {
        const result = attempt(request.level,120)
        WorkerScript.sendMessage({id:request.id,deal:result})
    }
function continuation(solution,move) {
    const first = solution[0]
    return first && first.from===move.from && first.to===move.to && first.index===move.index ? solution.slice(1) : []
}
