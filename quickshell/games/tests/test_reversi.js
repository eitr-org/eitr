const assert = require("node:assert/strict")
const game = require("./model")("Reversi")
const start = game.initial()
assert.equal(start.moves.map(move => move.pos).join(","),"19,26,37,44")
assert.equal(game.play(start,0),start)
assert.equal(game.play(start,19).black,4)
const rays = Array(64).fill(0)
for (const step of [-9,-8,-7,-1,1,7,8,9]) { rays[27+step]=1; rays[27+2*step]=-1 }
assert.equal(game.flips(rays,-1,27).length,8)
const board = Array(64).fill(1)
board[0]=0
board[1]=-1
const passed = game.position(board,-1,[])
assert.ok(passed.passed)
assert.equal(passed.turn,1)
assert.equal(game.play(passed,0).result,"white")
assert.equal(game.position(Array(32).fill(1).concat(Array(32).fill(-1)),1,[]).result,"draw")
for (let level=0;level<4;level++) {
    const pos = game.choose(start,level)
    assert.ok(start.moves.some(move => move.pos===pos))
    assert.equal(game.choose(passed,level),0)
}
