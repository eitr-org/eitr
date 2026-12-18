var levels = [[9,9,10],[16,16,40],[30,16,99],[30,20,145]]
function initial(level) {
    const spec = levels[level], size = spec[0]*spec[1]
    return {cols:spec[0],rows:spec[1],mines:spec[2],remaining:size-spec[2],flags:0,
        cells:Array(size).fill(0), open:Array(size).fill(false), marked:Array(size).fill(false),
        ready:false, result:"", blast:-1}
}
function around(state,pos) {
    const cells = []
    for (let row=-1; row<=1; row++)
        for (let col=-1; col<=1; col++) {
            const next = pos+row*state.cols+col, file = pos%state.cols+col
            if (next>=0 && next<state.cells.length && file>=0 && file<state.cols && next!==pos) cells.push(next)
        }
    return cells
}
function plant(state,first) {
    const safe = around(state,first).concat(first)
    const pool = state.cells.map((value,index) => index).filter(index => !safe.includes(index))
    for (let count=0; count<state.mines; count++) {
        const choice = Math.floor(Math.random()*pool.length), mine = pool[choice]
        pool[choice] = pool[pool.length-1]
        pool.pop()
        state.cells[mine] = -1
        for (const pos of around(state,mine)) if (state.cells[pos]>=0) state.cells[pos]++
    }
    state.ready = true
}
function click(state,pos,flag) {
    if (state.result || pos<0 || pos>=state.cells.length) return
    if (flag) {
        if (state.open[pos]) return
        state.marked[pos] = !state.marked[pos]
        state.flags += state.marked[pos] ? 1 : -1
        return
    }
    if (state.marked[pos]) return
    if (!state.ready) plant(state,pos)
    let queue = [pos]
    if (state.open[pos]) {
        queue = around(state,pos)
        if (queue.filter(index => state.marked[index]).length!==state.cells[pos]) return
    }
    while (queue.length) {
        const next = queue.pop()
        if (state.open[next] || state.marked[next]) continue
        if (state.cells[next]<0) {
            state.blast = next
            state.result = "lost"
            return
        }
        state.open[next] = true
        state.remaining--
        if (!state.cells[next]) queue = queue.concat(around(state,next))
    }
    if (!state.remaining) {
        state.result = "won"
        state.flags = state.mines
        state.marked = state.cells.map(value => value<0)
    }
}
