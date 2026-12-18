const assert = require("node:assert/strict")
const game = require("./model")("Solitaire")
let seed = 518
game.Math = Object.create(Math)
game.Math.random = () => ((seed = Math.imul(seed,1664525)+1013904223 >>> 0)/4294967296)
for (let level=0; level<4; level++) {
    let state = game.deal(level)
    assert.equal(new Set(state.piles.flat()).size,52)
    assert.equal(state.draw,level ? 3 : 1)
    assert.equal(state.passes,[0,0,3,1][level])
    const original = state.piles[7].join()
    for (let pass=1; pass<=4; pass++) {
        while (state.piles[7].length) {
            const before = state
            state = game.apply(state,{from:7})
            assert.equal(state.piles[7].length,before.piles[7].length-state.draw)
            assert.equal(game.top(state.piles[8]),before.piles[7][before.piles[7].length-state.draw])
        }
        if (state.passes===pass) { assert.ok(!game.canDraw(state)); break }
        assert.ok(game.canDraw(state))
        state = game.apply(state,{from:7})
        assert.equal(state.piles[7].join(),original)
    }
}
for (const level of [0,1]) {
    assert.equal(game.attempt(level,0),null)
    let proof
    for (let count=0; count<60 && !proof; count++) proof = game.attempt(level,150)
    assert.ok(proof)
    let state = proof.state
    assert.equal(game.hint(state,proof.solution),proof.solution[0])
    for (const move of proof.solution) {
        assert.ok(move.from===7 ? game.canDraw(state) : game.valid(state,move.from,move.index,move.to))
        state = game.apply(state,move)
    }
    assert.equal(state.result,"won")
}
const state = game.deal(0)
state.piles[0] = [5]
state.piles[1] = [7,17]
assert.ok(!game.valid(state,1,0,0))
assert.ok(game.valid(state,1,1,0))
assert.equal(game.apply(state,{from:1,index:1,to:0}).hidden[1],0)
assert.ok(!game.fits(4,5))
assert.ok(!game.fits(17,6))
assert.ok(game.fits(12,undefined))
assert.ok(!game.fits(11,undefined))
state.hidden.fill(0)
state.piles.forEach(pile => pile.splice(0))
for (let suit=0; suit<4; suit++)
    for (let rank=12; rank>=0; rank--) state.piles[suit].push(suit*13+rank)
assert.equal(game.finish(state).result,"won")
assert.equal(state.moves,0)
