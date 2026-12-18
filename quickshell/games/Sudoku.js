var cells = Array.from({length:81},(value,index) => index)
var units = []
for (let index=0; index<9; index++) {
    units.push(cells.filter(pos => Math.floor(pos/9)===index))
    units.push(cells.filter(pos => pos%9===index))
    units.push(cells.filter(pos => Math.floor(pos/27)*3+Math.floor(pos%9/3)===index))
}
var peers = cells.map(pos => cells.filter(other => pos!==other &&
    units.some(unit => unit.includes(pos) && unit.includes(other))))
function candidates(board,pos) {
    let mask = 1022
    for (const other of peers[pos]) mask &= ~(1<<board[other])
    return mask
}
function conflict(board,pos) {
    return !!board[pos] && peers[pos].some(other => board[other]===board[pos])
}
function size(mask) {
    let count = 0
    while (mask) { count++; mask &= mask-1 }
    return count
}
function solutions(input,limit) {
    if (cells.some(pos => conflict(input,pos))) return 0
    const board = input.slice()
    let count = 0
    function visit() {
        let best = -1, choices = 0, fewest = 10
        for (let pos=0; pos<81; pos++) {
            if (board[pos]) continue
            const mask = candidates(board,pos), length = size(mask)
            if (!length) return
            if (length<fewest) { best = pos; choices = mask; fewest = length }
            if (length===1) break
        }
        if (best<0) { count++; return }
        for (let digit=1; digit<=9 && count<(limit || 2); digit++) {
            if (!(choices & (1<<digit))) continue
            board[best] = digit
            visit()
        }
        board[best] = 0
    }
    visit()
    return count
}
// Grade by the most advanced step our deterministic solver needs.
// A hidden single is the only remaining position for a digit in a unit.
function grade(input) {
    const board = input.slice()
    const masks = cells.map(pos => board[pos] ? 0 : candidates(board,pos))
    function place(pos,digit) {
        board[pos] = digit
        masks[pos] = 0
        for (const other of peers[pos]) masks[other] &= ~(1<<digit)
    }
    let technique = 0
    while (board.includes(0)) {
        const single = masks.findIndex(mask => mask && !(mask & (mask-1)))
        if (single>=0) { place(single,Math.log2(masks[single])); continue }
        let progress = false
        for (const unit of units) {
            for (let digit=1; digit<=9; digit++) {
                const options = unit.filter(pos => masks[pos] & (1<<digit))
                if (options.length===1) {
                    place(options[0],digit)
                    progress = true
                    technique = Math.max(technique,1)
                    break
                }
            }
            if (progress) break
        }
        if (progress) continue
        for (const unit of units) {
            for (const pos of unit) {
                const pair = masks[pos]
                if (size(pair)!==2 || unit.filter(other => masks[other]===pair).length!==2) continue
                for (const other of unit) if (masks[other]!==pair && (masks[other] & pair)) {
                    masks[other] &= ~pair
                    progress = true
                }
            }
            for (let digit=1; digit<=9; digit++) {
                const options = unit.filter(pos => masks[pos] & (1<<digit))
                if (options.length<2 || options.length>3) continue
                for (const other of peers[options[0]]) {
                    if (!unit.includes(other) && (masks[other] & (1<<digit)) &&
                        options.every(pos => peers[pos].includes(other))) {
                        masks[other] &= ~(1<<digit)
                        progress = true
                    }
                }
            }
        }
        if (!progress) return 3
        technique = 2
    }
    return technique
}
function shuffle(values) {
    for (let index=values.length-1; index>0; index--) {
        const next = Math.floor(Math.random()*(index+1))
        const temp = values[index]
        values[index] = values[next]
        values[next] = temp
    }
    return values
}
function axis() {
    const result = []
    for (const band of shuffle([0,1,2]))
        for (const line of shuffle([0,1,2])) result.push(band*3+line)
    return result
}
function generate(level) {
    const target = [43,35,30,26][level]
    for (;;) {
        const digits = shuffle([1,2,3,4,5,6,7,8,9]), rows = axis(), cols = axis()
        const answer = cells.map(pos => {
            const row = rows[Math.floor(pos/9)]
            return digits[(row*3+Math.floor(row/3)+cols[pos%9])%9]
        })
        const board = answer.slice()
        let left = 81
        for (const pos of shuffle(cells.slice())) {
            board[pos] = 0
            if (solutions(board)!==1) board[pos] = answer[pos]
            else if (--left===target) break
        }
        if (left!==target) continue
        const technique = grade(board)
        if (technique!==level) continue
        return {answer,board,givens:board.slice(),notes:Array(81).fill(0),technique,hints:[6,4,2,1][level],result:""}
    }
}
function enter(state,pos,digit,pencil,hint) {
    if (state.result || state.givens[pos] || (hint && !state.hints)) return state
    const board = state.board.slice(), notes = state.notes.slice()
    if (hint) digit = state.answer[pos]
    if (pencil && digit && !hint) {
        if (board[pos]) return state
        notes[pos] ^= 1<<digit
    } else {
        if (board[pos]===digit && !notes[pos]) return state
        board[pos] = digit
        notes[pos] = 0
        for (const other of peers[pos]) notes[other] &= ~(1<<digit)
    }
    const result = cells.every(cell => board[cell]===state.answer[cell]) ? "won" : ""
    return Object.assign({},state,{board,notes,hints:state.hints-(hint ? 1 : 0),result})
}
function hint(state,pos) {
    if (state.result) return state
    if (state.board[pos]===state.answer[pos])
        pos = cells.find(cell => state.board[cell]!==state.answer[cell])
    return enter(state,pos,0,false,true)
}
if (typeof WorkerScript!=="undefined")
    WorkerScript.onMessage = function(request) {
        WorkerScript.sendMessage({id:request.id,state:generate(request.level)})
    }
