// Squares run from a8 to h1. Uppercase pieces are white.
var start = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
var rays = [-9,-7,7,9,-8,-1,1,8]
var jumps = [-17,-15,-10,-6,6,10,15,17]

function square(name) { return name === "-" ? -1 : (8-Number(name[1]))*8+"abcdefgh".indexOf(name[0]) }
function coord(index) { return index < 0 ? "-" : "abcdefgh"[index%8]+(8-(index>>3)) }
function side(piece) { return !piece || piece === "." ? 0 : piece === piece.toUpperCase() ? 1 : -1 }
function inside(from,to,limit) {
    return to >= 0 && to < 64 && Math.abs(from%8-to%8) <= limit
}
function parse(fen) {
    const fields = (fen || start).split(" ")
    return {board:fields[0].replace(/\//g,"").replace(/[1-8]/g, count => ".".repeat(Number(count))).split(""),
        turn:fields[1] === "w" ? 1 : -1, rights:fields[2].replace("-",""), ep:square(fields[3]),
        quiet:Number(fields[4]), number:Number(fields[5]), captured:[], last:[]}
}
function fen(state) {
    const rows = []
    for (let row=0; row<64; row+=8)
        rows.push(state.board.slice(row,row+8).join("").replace(/\.+/g, empty => String(empty.length)))
    return [rows.join("/"), state.turn > 0 ? "w" : "b", state.rights || "-", coord(state.ep),
        state.quiet, state.number].join(" ")
}
function attacked(board, target, enemy) {
    for (const offset of jumps) {
        const pos = target+offset
        if (inside(target,pos,2) && board[pos] === (enemy>0 ? "N" : "n")) return true
    }
    for (const step of rays) {
        const diagonal = Math.abs(step) === 7 || Math.abs(step) === 9
        for (let pos=target+step; inside(pos-step,pos,1); pos+=step) {
            if (board[pos] === ".") continue
            if (side(board[pos]) === enemy) {
                const kind = board[pos].toLowerCase()
                if (kind === "q" || kind === (diagonal ? "b" : "r")) return true
                if (pos === target+step && (kind === "k" ||
                    (kind === "p" && diagonal && step*enemy>0))) return true
            }
            break
        }
    }
    return false
}
function check(state, turn) {
    return attacked(state.board,state.board.indexOf(turn>0 ? "K" : "k"),-turn)
}
function apply(state, move) {
    const board = state.board.slice(), from = move.from, to = move.to, piece = board[from]
    const pawn = piece.toLowerCase() === "p"
    const victim = pawn && to === state.ep ? to+8*state.turn : to
    const taken = board[victim]
    board[victim] = board[from] = "."
    board[to] = move.promote ? (state.turn>0 ? move.promote.toUpperCase() : move.promote) : piece
    if (piece.toLowerCase() === "k" && Math.abs(from-to) === 2) {
        const rook = to>from ? from+3 : from-4
        board[(from+to)/2] = board[rook]
        board[rook] = "."
    }
    let rights = state.rights
    if (rights) {
        const loss = {0:"q",4:"kq",7:"k",56:"Q",60:"KQ",63:"K"}
        for (const right of (loss[from] || "")+(loss[to] || "")) rights = rights.replace(right,"")
    }
    return {board:board, turn:-state.turn, rights:rights, ep:pawn && Math.abs(from-to)===16 ? (from+to)/2 : -1,
        quiet:pawn || taken !== "." ? 0 : state.quiet+1, number:state.number+(state.turn<0 ? 1 : 0),
        captured:taken === "." ? state.captured : state.captured.concat(taken), last:[from,to]}
}
function legal(state) {
    const board = state.board, turn = state.turn, moves = []
    function add(from,to,promote) {
        const move = {from:from,to:to,promote:promote || ""}
        if (!check(apply(state,move),turn)) moves.push(move)
    }
    function pawn(from,to) {
        if (to<8 || to>=56) {
            for (const kind of "qrbn") add(from,to,kind)
        } else add(from,to)
    }
    for (let from=0; from<64; from++) {
        if (side(board[from]) !== turn) continue
        const kind = board[from].toLowerCase()
        if (kind === "p") {
            const front = from-turn*8
            if (board[front] === ".") {
                pawn(from,front)
                if ((from>>3) === (turn>0 ? 6 : 1) && board[front-turn*8] === ".") add(from,front-turn*8)
            }
            for (const to of [front-1,front+1])
                if (inside(from,to,1) && (side(board[to])===-turn || state.ep===to)) pawn(from,to)
            continue
        }
        if (kind === "k" && state.rights && from === (turn>0 ? 60 : 4) && !attacked(board,from,-turn)) {
            for (const dir of [-1,1]) {
                const right = dir>0 ? "K" : "Q"
                if (state.rights.includes(turn>0 ? right : right.toLowerCase()) &&
                    board[from+(dir>0 ? 3 : -4)] === (turn>0 ? "R" : "r") &&
                    board[from+dir] === "." && board[from+dir*2] === "." &&
                    (dir>0 || board[from-3] === ".") && !attacked(board,from+dir,-turn)) add(from,from+dir*2)
            }
        }
        const knight = kind === "n"
        const steps = knight ? jumps : kind==="r" ? rays.slice(4) : kind==="b" ? rays.slice(0,4) : rays
        for (const step of steps) {
            for (let to=from+step; inside(to-step,to,knight ? 2 : 1); to+=step) {
                if (side(board[to]) === turn) break
                add(from,to)
                if (knight || kind === "k" || board[to] !== ".") break
            }
        }
    }
    return moves
}
function uci(move) { return coord(move.from)+coord(move.to)+move.promote }
function key(state,moves) {
    const parts = fen(state).split(" ").slice(0,4)
    if (state.ep>=0 && !moves.some(move => move.to===state.ep && state.board[move.from].toLowerCase()==="p"))
        parts[3] = "-"
    return parts.join(" ")
}
function insufficient(board) {
    const pieces = board.join("").toLowerCase().replace(/[k.]/g,"")
    if (/[prq]/.test(pieces)) return false
    if (pieces.length<=1) return true
    if (pieces.includes("n")) return false
    const colors = board.map((piece,index) => piece.toLowerCase()==="b" ? (index+(index>>3))%2 : -1)
    return !(colors.includes(0) && colors.includes(1))
}
function position(state, history) {
    state.moves = legal(state)
    state.check = check(state,state.turn)
    state.keys = (history || []).concat(key(state,state.moves))
    state.result = !state.moves.length ? (state.check ? (state.turn>0 ? "black" : "white") : "stalemate")
        : insufficient(state.board) ? "material" : state.quiet>=100 ? "fifty"
        : state.keys.filter(value => value === state.keys[state.keys.length-1]).length>=3 ? "repeat" : ""
    return state
}
function initial(source) { const state = position(parse(source)); state.line = []; return state }
function play(state,move) {
    const next = position(apply(state,move),state.keys)
    next.line = state.line.concat(uci(move))
    return next
}
function settings(level) {
    return "setoption name UCI_LimitStrength value "+(level<3 ? "true" : "false")+"\n"+
        (level<3 ? "setoption name UCI_Elo value "+[1320,1600,2100][level]+"\n" : "")
}
function search(state,level) {
    return "position startpos moves "+state.line.join(" ")+"\ngo movetime "+[180,360,600,900][level]+"\n"
}
function reply(state,line,level) {
    const found = state.moves.find(move => uci(move) === line.split(" ")[1])
    if (!found || level !== 0 || Math.random()>=0.55) return found
    return state.moves[Math.floor(Math.random()*state.moves.length)]
}
