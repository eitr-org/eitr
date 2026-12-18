const assert = require("node:assert/strict")
const mines = require("./model")("Mines")
for (let level=0; level<4; level++) {
    for (const first of [0,8,29,54,80]) {
        const board = mines.initial(level)
        mines.click(board,first,true)
        mines.click(board,first)
        assert.equal(board.ready,false)
        mines.click(board,first,true)
        mines.click(board,first)
        assert.equal(board.cells[first],0)
        assert.ok(mines.around(board,first).every(index => board.open[index]))
        assert.equal(board.cells.filter(value => value===-1).length,board.mines)
        for (let index=0; index<board.cells.length; index++) {
            if (board.cells[index]<0) continue
            assert.equal(board.cells[index],mines.around(board,index).filter(pos => board.cells[pos]<0).length)
            mines.click(board,index)
        }
        assert.equal(board.result,"won")
        assert.equal(board.flags,board.mines)
    }
}
for (const flag of [1,9]) {
    const board = mines.initial(0)
    board.ready = true
    board.cells.fill(1)
    board.cells[1] = -1
    board.open[0] = true
    mines.click(board,0)
    assert.equal(board.open[10],false)
    mines.click(board,flag,true)
    mines.click(board,0)
    assert.equal(board.result,flag===1 ? "" : "lost")
    assert.equal(board.open[10],true)
}
