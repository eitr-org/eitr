const assert = require("node:assert/strict")
const game = require("./model")("Mahjong")
function replay(state) {
    const start = state
    for (const pair of state.path) {
        assert.ok(game.matches(state,...pair))
        state = game.remove(state,...pair)
    }
    assert.equal(state.left,0)
    assert.equal(state.result,"won")
    assert.ok(start.left>0)
}
for (let kind=0;kind<3;kind++) for (let level=0;level<4;level++) {
    for (let sample=0;sample<5;sample++) {
        let state = game.initial(kind,level)
        assert.equal(state.left,[144,72,40][kind])
        if (!kind) {
            assert.equal(game.available(state.tiles,state.board).length,35)
            assert.equal([0,1,2,3,4].map(layer => state.tiles.filter(tile => tile.z===layer).length).join(","),"87,36,16,4,1")
        }
        const pair = game.hint(state)
        assert.ok(game.matches(state,...pair))
        assert.equal(game.remove(state,pair[0],pair[0]),state)
        if (level<2) replay(state)
        state = game.remove(state,...pair)
        const faces = state.board.slice().sort().join(",")
        while (state.shuffles) state = game.shuffle(state)
        assert.equal(state.board.slice().sort().join(","),faces)
        assert.equal(game.shuffle(state),state)
        replay(state)
    }
}
