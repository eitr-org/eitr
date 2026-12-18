const fs = require("node:fs")
const vm = require("node:vm")
const path = require("node:path")
module.exports = function load(name) {
    const scope = { Math, Date }
    vm.runInNewContext(fs.readFileSync(path.join(__dirname,"..",name+".js"),"utf8"),scope,{filename:name})
    return scope
}
