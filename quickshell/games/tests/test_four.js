const assert = require("node:assert/strict")
const game = require("./model")("Four")
function play(columns) { return columns.reduce((state,col) => game.play(state,col),game.initial()) }
for (const path of [[0,0,1,1,2,2,3],[0,1,0,1,0,1,0],[0,1,1,2,4,2,2,3,4,3,5,3,3]]) {
    const won = play(path)
    assert.equal(won.result,"white")
    assert.equal(game.play(won,4),won)
    assert.equal(play(path.map(col => 6-col)).result,"white")
}
const full = play([3,3,3,3,3,3])
assert.equal(game.play(full,3),full)
assert.equal(game.line(Array.from({length:42},(value,index) => [5,6,7,8].includes(index) ? 1 : 0),7,1).length,0)
for (let level=0;level<4;level++) {
    assert.equal(game.choose(play([0,6,1,6,2,5]),level),3)
    if (level) assert.equal(game.choose(play([0,5,1,5,2]),level),3)
    assert.notEqual(game.choose(full,level),3)
}
assert.equal(game.choose(game.initial(),3),3)
