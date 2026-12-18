const assert = require("node:assert/strict")
const game = require("./model")("Backgammon")
const start = game.initial(false)
assert.equal(game.borne(start.board,1),0)
assert.equal(game.borne(start.board,-1),0)
assert.notEqual(start.dice[0],start.dice[1])
assert.equal(game.canDouble(start),false)
assert.equal(game.dice(2,2).length,4)
let board = Array(26).fill(0)
board[24]=1
board[5]=2
board[23]=-2
board[22]=-1
assert.equal(game.steps(board,1,1).length,0)
const enter = game.steps(board,1,2)
assert.equal(enter.length,1)
assert.equal(enter[0].from,24)
const hit = game.apply(board,1,enter[0])
assert.equal(hit[22],1)
assert.equal(hit[25],-1)
board[22]=-2
assert.equal(game.sequences(board,1,[1,2]).length,0)
board=Array(26).fill(0)
board[0]=1
assert.equal(game.sequences(board,1,[1,5])[0].path[0].die,5)
board[3]=1
assert.equal(game.steps(board,1,6)[0].from,3)
assert.equal(game.steps(board,1,6).length,1)
board[8]=1
assert.ok(!game.steps(board,1,6).some(move => move.to===-1))
const ready={...start,turn:1,cube:true,dice:[],choices:[]}
const offered=game.doubleOffer(ready)
assert.equal(game.respond(offered,true).owner,-1)
assert.equal(game.respond(offered,true).value,2)
assert.equal(game.respond(offered,false).result,"white")
board=Array(26).fill(0)
board[25]=-1
board[17]=-14
assert.equal(game.endTurn(ready,board,[0,-1]).points,3)
board[25]=0
board[17]=-15
assert.equal(game.endTurn(ready,board,[0,-1]).points,2)
board[17]=-14
assert.equal(game.endTurn(ready,board,[0,-1]).points,1)
for (let level=0;level<4;level++) {
    const rolled=game.roll({...ready,turn:-1},2,4)
    const path=game.choose(rolled,level)
    assert.ok(rolled.choices.some(choice => JSON.stringify(choice.path)===JSON.stringify(path)))
    let next=rolled
    for (const step of path) next=game.play(next,step.from,step.to)
    assert.equal(next.turn,1)
    assert.equal(next.dice.length,0)
}
