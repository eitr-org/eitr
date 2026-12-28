// Keep only model state and settings. Cursors, drags, pending promotions,
// worker tickets and the wall clock belong to the current window.
function pack(game, level, elapsed, progress) {
    if (!game.boardState || game.boardState.result) return null
    const settings = {}
    for (const key of ["computer","human","flipped","english","chinese","sizeChoice","kind","cube","pencil"])
        if (game[key] !== undefined) settings[key] = game[key]
    // Rebuild the legal dice sequences and tile geometry from their inputs.
    function compact(position) {
        if (position.choices) return Object.assign({},position,{choices:undefined})
        if (position.tiles) return Object.assign({},position,{tiles:undefined})
        return position
    }
    const history = (game.history || []).slice(-24).map(compact)
    const snapshot = {level,elapsed,progress,settings,history,state:compact(game.boardState)}
    if (game.solution) snapshot.solution = game.solution
    // Long games accumulate repetition keys and engine transcripts in each position.
    while (history.length && JSON.stringify(snapshot).length>360000)
        history.splice(0,Math.ceil(history.length/2))
    return snapshot
}

function restore(game, snapshot) {
    for (const key of Object.keys(snapshot.settings)) game[key] = snapshot.settings[key]
    if (game.history !== undefined) game.history = snapshot.history
    if (snapshot.solution) game.solution = snapshot.solution
    if (game.resumeGame) game.resumeGame(snapshot.state)
    else game.boardState = snapshot.state
}
