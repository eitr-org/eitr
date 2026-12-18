const assert = require("node:assert/strict")
const game = require("./model")("Blocks")
for (let level=0;level<4;level++) {
    const state = game.initial(level)
    assert.equal(new Set([state.active.kind,...state.queue]).size,7)
    const hold = game.move(state,"hold")
    assert.equal(hold.hold,state.active.kind)
    assert.equal(game.move(hold,"hold"),hold)
    const dropped = game.move(hold,"drop")
    assert.equal(dropped.board.filter(Boolean).length,4)
    assert.equal(dropped.held,false)
    assert.equal(game.move(dropped,"hold").active.kind,hold.hold)
    for (let kind=0;kind<7;kind++) {
        const active = game.piece(kind)
        assert.equal(new Set(game.cells(active).map(point => point.join())).size,4)
        let rotated = {...state,active}
        for (let turn=0;turn<4;turn++) rotated=game.move(rotated,"rotate")
        assert.deepEqual(rotated.active,active)
    }
}
const state = game.initial(0)
const wall = {...state,active:{kind:0,x:-2,y:2,rotation:1}}
assert.ok(game.fits(state.board,wall.active))
assert.equal(game.move(wall,"rotate").active.x,0)
state.board.fill(2,180)
for (const pos of [184,185,194,195]) state.board[pos]=0
const cleared = game.move({...state,active:game.piece(1)},"drop")
assert.equal(cleared.lines,2)
assert.ok(cleared.score>=300)
assert.equal(cleared.board.filter(Boolean).length,0)
state.board.fill(1,0,20)
assert.equal(game.spawn(state).result,"lost")
