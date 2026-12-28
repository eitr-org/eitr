const assert = require("node:assert/strict")
const fs = require("node:fs")
const path = require("node:path")
const os = require("node:os")
const {execFileSync} = require("node:child_process")
const load = require("./model")
const snapshot = load("Snapshot")
const home = fs.mkdtempSync(path.join(os.tmpdir(),"eitr-games-"))
function helper(args, data) {
    return execFileSync("python3",[path.join(__dirname,"../records.py"),...args], {
        input:JSON.stringify(data), encoding:"utf8",
        env:{...process.env,HOME:home,XDG_STATE_HOME:home,PYTHONPATH:path.join(__dirname,"../../../distro/lib")}
    })
}
function example(name) {
    const rules = load(name)
    const game = {history:[]}
    let state, next
    if (["Chess","Dama","Four","Reversi","Go"].includes(name)) {
        Object.assign(game,{human:-1,computer:true,flipped:true,english:name==="Dama"})
        if (name==="Go") {
            Object.assign(game,{sizeChoice:13,chinese:true})
            state = rules.initial(13,true,1,true)
            next = rules.play(state,0)
        } else {
            state = name==="Dama" ? rules.initial(true) : rules.initial()
            next = rules.play(state,name==="Four" ? 3 : name==="Reversi" ? 19 : state.moves[0])
        }
    } else if (name==="Mines") {
        next = rules.initial(1)
        rules.click(next,0,false)
        rules.click(next,next.cells.indexOf(-1),true)
    } else if (name==="Solitaire") {
        state = rules.deal(1)
        next = rules.apply(state,{from:7,to:8})
        game.solution = []
        game.history.push({boardState:state,solution:[]})
        state = null
    } else if (name==="Sudoku") {
        state = rules.generate(1)
        game.pencil = true
        const blank = state.board.indexOf(0)
        state = rules.enter(state,blank,state.answer[blank],false,false)
        next = rules.enter(state,state.board.indexOf(0),4,true,false)
    } else if (name==="Mahjong") {
        game.kind = 1
        state = rules.initial(game.kind,1)
        next = rules.remove(state,...rules.hint(state))
    } else if (name==="Backgammon") {
        game.cube = true
        state = rules.initial(true)
        const first = state.choices[0].path[0]
        next = rules.play(state,first.from,first.to)
    } else if (name==="Snake") {
        next = rules.tick(rules.turn(rules.initial(1),-24))
    } else if (name==="Blocks") {
        next = rules.move(rules.move(rules.initial(1),"hold"),"drop")
    }
    if (state) game.history.push(state)
    game.boardState = next
    return game
}
try {
    const originals = {}
    for (const name of ["Chess","Dama","Four","Reversi","Go","Mines","Solitaire","Sudoku","Mahjong","Backgammon","Snake","Blocks"]) {
        const game = example(name)
        const data = snapshot.pack(game,1,79342,true)
        const id = name.toLowerCase()
        originals[id] = JSON.parse(JSON.stringify(data))
        helper(["save",id],data)
        assert.equal(snapshot.pack({...game,boardState:{...game.boardState,result:"won"}},1,100,true),null)
    }
    const loaded = JSON.parse(helper(["load"])).games
    assert.deepEqual(loaded,originals)
    for (const [id,data] of Object.entries(loaded)) {
        const game = {history:[],selected:-1}
        snapshot.restore(game,data)
        assert.deepEqual(JSON.parse(JSON.stringify(snapshot.pack(game,data.level,data.elapsed,data.progress))),originals[id])
        assert.equal(game.selected,-1)
        helper(["save",id],null)
    }
    const finished = JSON.parse(helper(["load"])).games
    assert.equal(Object.keys(finished).length,12)
    assert.ok(Object.values(finished).every(value => value===null))
} finally {
    fs.rmSync(home,{recursive:true,force:true})
}
