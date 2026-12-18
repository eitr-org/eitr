const width = 24, height = 20
function food(body,walls) {
    const empty = []
    for (let pos=0; pos<width*height; pos++) if (!body.includes(pos) && !walls.includes(pos)) empty.push(pos)
    return empty.length ? empty[Math.floor(Math.random()*empty.length)] : -1
}
function initial(level) {
    const body = [252,251,250,249], walls = []
    if (level>=2) {
        for (let col=7; col<17; col++) walls.push(5*width+col,14*width+col)
        if (level===3) for (let row=7; row<13; row++) walls.push(row*width+4,row*width+19)
    }
    return {body,walls,wrap:level===0,score:0,interval:[200,155,118,88][level],
        direction:1,pending:[],food:food(body,walls),result:"",width,height}
}
function turn(state,direction) {
    const queue = state.pending, previous = queue.length ? queue[queue.length-1] : state.direction
    if (state.result || queue.length>=2 || Math.abs(direction)===Math.abs(previous) ||
        ![1,-1,width,-width].includes(direction)) return state
    return Object.assign({},state,{pending:queue.concat(direction)})
}
function tick(state) {
    if (state.result) return state
    const direction = state.pending[0] || state.direction, head = state.body[0]
    const col = head%width+(Math.abs(direction)===1 ? direction : 0)
    const row = Math.floor(head/width)+Math.trunc(direction/width)
    const pos = ((row+height)%height)*width+(col+width)%width
    const eating = pos===state.food, body = state.body.slice()
    if (!eating) body.pop()
    if ((!state.wrap && (col<0 || col>=width || row<0 || row>=height)) ||
        state.walls.includes(pos) || body.includes(pos)) return Object.assign({},state,{result:"lost"})
    body.unshift(pos)
    const next = Object.assign({},state,{body,direction,pending:state.pending.slice(1)})
    if (eating) {
        next.score+=10
        next.food = food(body,state.walls)
        next.interval = Math.max(55,state.interval-2)
        if (next.food<0) next.result = "won"
    }
    return next
}
