const assert = require("node:assert/strict")
const chess = require("./model")("Chess")
function perft(state,depth) {
    const moves = chess.legal(state)
    return depth === 1 ? moves.length : moves.reduce((total,move) =>
        total+perft(chess.apply(state,move),depth-1),0)
}
for (const [fen,counts] of [
    [chess.start,[20,400,8902,197281]],
    ["r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",[48,2039,97862]],
    ["8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1",[14,191,2812,43238]],
    ["r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1",[6,264,9467]],
    ["rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8",[44,1486,62379]]
]) {
    const state = chess.parse(fen)
    assert.equal(chess.fen(state),fen)
    counts.forEach((count,index) => assert.equal(perft(state,index+1),count,fen))
}
function sequence(line,fen) {
    return line.split(" ").reduce((state,code) => {
        const move = state.moves.find(candidate => chess.uci(candidate) === code)
        assert.ok(move,code)
        return chess.play(state,move)
    },chess.initial(fen))
}
assert.equal(sequence("f2f3 e7e5 g2g4 d8h4").result,"black")
assert.equal(sequence("g1f3 g8f6 f3g1 f6g8 g1f3 g8f6 f3g1 f6g8").result,"repeat")
assert.equal(sequence("e2e4 a7a6 e4e5 f7f5 e5f6").captured.join(""),"p")
assert.equal(sequence("e1g1","4k3/8/8/8/8/8/8/4K2R w K - 0 1").board[61],"R")
assert.equal(chess.initial("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1").result,"stalemate")
assert.equal(chess.initial("7k/8/6K1/8/8/8/8/B7 w - - 0 1").result,"material")
assert.equal(sequence("a1a2","7k/8/6K1/8/8/8/8/R7 w - - 99 1").result,"fifty")
for (const kind of "qrbn")
    assert.equal(sequence("a7a8"+kind,"7k/P7/6K1/8/8/8/8/8 w - - 0 1").board[0],kind.toUpperCase())
assert.match(chess.settings(3),/false/)
assert.match(chess.settings(0),/1320/)
assert.equal(chess.reply(chess.initial(),"bestmove e1e8",2),undefined)
assert.match(chess.search(sequence("e2e4"),1),/moves e2e4\ngo movetime 360/)
