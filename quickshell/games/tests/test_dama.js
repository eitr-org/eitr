const assert = require("node:assert/strict")
const game = require("./model")("Dama")
function setup(pieces,english=false,turn=1) {
    const board = Object.assign(Array(64).fill(0),pieces)
    return game.position({board,turn,english,quiet:0})
}
function paths(state) { return state.moves.map(move => move.path.join("-")).join(",") }
assert.equal(game.initial(true).turn,-1)
assert.equal(game.initial(false).moves.length,7)
for (const english of [false,true]) {
    const start = game.initial(english)
    const dark = pos => (pos%8 + (pos>>3))%2 === 1
    assert.ok(dark(56) && start.board[56]===1)
    assert.ok(dark(7) && start.board[7]===-1)
    let white = 0, black = 0
    for (let pos=0; pos<64; pos++) {
        if (start.board[pos]) {
            assert.ok(dark(pos))
            if (start.board[pos]>0) white++
            else black++
        }
    }
    assert.equal(white,12)
    assert.equal(black,12)
    assert.ok(start.moves.every(move => move.path.every(dark)))
}
assert.equal(paths(setup({42:1,1:-1})),"42-33,42-35")
assert.equal(paths(setup({42:1,51:-1})),"42-60")
assert.equal(paths(setup({42:1,51:-1},true)),"42-33,42-35")
const pieces = {42:1,33:-1,35:-1,21:-1,46:1}
assert.equal(paths(setup(pieces)),"42-28-14")
assert.equal(paths(setup(pieces,true)),"42-24,42-28-14")
assert.equal(paths(setup({56:2,35:-1})),"56-28,56-21,56-14,56-7")
assert.equal(paths(setup({56:2,1:-1},true)),"56-49")
assert.ok(paths(setup({56:2,1:-1})).includes("56-7"))
assert.ok(setup({35:2,26:-1,44:-1}).moves.every(move => move.taken.length===1))
for (const english of [false,true]) {
    const state = setup({17:1,10:-1,12:-1},english)
    assert.equal(paths(state),english ? "17-3" : "17-3-21")
    assert.equal(game.play(state,state.moves[0]).board[english ? 3 : 21],english ? 2 : 1)
}
assert.equal(setup({8:1,1:-1}).result,"black")
for (const [position,limit] of [
    [{56:2,1:-2},4],[{56:2,1:-2,3:-2},10],[{56:2,1:-2,3:-1},10],
    [{56:2,1:-2,3:-1,44:1},10],[{56:2,1:-2,3:-2,44:2},10],
    [{56:2,1:-2,3:-2,5:-2},10],[{56:2,1:-2,3:-2,5:-1},10],[{56:2,1:-2,3:-1,5:-1},10],
    [{58:2,1:-2,3:-2,5:-2},0],[{60:2,7:-2,1:-1,3:-1},10]
]) assert.equal(setup(position).limit,limit)
let state = setup({56:2,1:-2})
for (const to of [49,10,42,19]) state = game.play(state,state.moves.find(move => move.path[1]===to))
assert.equal(state.result,"draw")
for (const english of [false,true]) {
    const fresh = setup({56:2,1:-2,5:-1,7:-1,3:-1},english)
    fresh.quiet = english ? 79 : 39
    assert.equal(game.play(fresh,fresh.moves[0]).result,"draw")
    const repeated = game.play(fresh,fresh.moves[0])
    fresh.keys = repeated.keys.concat(repeated.keys)
    assert.equal(game.play(fresh,fresh.moves[0]).result,"repeat")
    assert.ok(fresh.moves.includes(game.choose(fresh,1)))
}
