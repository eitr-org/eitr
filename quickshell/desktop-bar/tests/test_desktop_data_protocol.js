const assert = require('assert');
const { createClient } = require('../DesktopDataProtocol.js');
const frames = [];
const client = createClient(frame => frames.push(frame), () => {});
client.receive(JSON.stringify({v: 1, op: 'hello', epoch: 'first'}));
const token = client.observe('account.picture', 'sheet');
client.receive(JSON.stringify({v: 1, op: 'state', epoch: 'first', topic: 'account.picture', seq: 1, status: 'ready', data: {path: null, initial: 'A', name: 'Astrid'}, ageMs: 0}));
assert.strictEqual(client.states['account.picture'].data.path, null);
let error = '';
client.accountAction('save', {source: '/mock/image.png'}, 'sheet', message => { error = message; });
client.died();
assert.strictEqual(error, 'outcome-unknown');
const actions = frames.filter(frame => frame.op === 'action').length;
client.receive(JSON.stringify({v: 1, op: 'hello', epoch: 'second'}));
assert.strictEqual(frames.filter(frame => frame.op === 'action').length, actions);
client.release(token);
assert.strictEqual(client.count('account.picture'), 0);
console.log('account actions never replay');

{
    const replies = [];
    const id = client.displayAction('brightness', {value: 73, maximum: 100}, 'panel',
        (code, data) => replies.push([code, data.value]));
    assert.deepStrictEqual(frames.at(-1), {v: 1, op: 'action', topic: 'display', name: 'brightness',
        args: {value: 73, maximum: 100}, id});
    client.receive(JSON.stringify({v: 1, op: 'reply', epoch: 'second', topic: 'display', id, data: {value: 72}}));
    client.displayAction('brightness-moment', {value: 50}, 'moment', code => replies.push(code));
    client.died();
    const count = frames.length;
    client.receive(JSON.stringify({v: 1, op: 'hello', epoch: 'third'}));
    assert.strictEqual(frames.length, count);
    assert.deepStrictEqual(replies, [['', 72], 'outcome-unknown']);
    console.log('brightness replies reach their owner and writes never replay');
}

// Every query DesktopData.qml forwards must exist on the client it forwards to.
const forwarded = require('fs').readFileSync(require('path').join(__dirname, '../services/DesktopData.qml'), 'utf8')
    .match(/client\.(query\w+|accountAction|displayAction|cancelQuery)\(/g).map(call => call.slice(7, -1));
for (const name of forwarded) assert.strictEqual(typeof client[name], 'function', `client.${name} is not exported`);
console.log('every forwarded query is exported');

// A reply on every query topic reaches its callback (window and speed were dropped once).
for (const [name, args] of [['queryWindow', ['info', {}]], ['querySpeed', ['disk', {}]], ['queryAudio', ['ports', {}]]]) {
    let replied = null;
    const replyClient = createClient(() => {}, () => {});
    replyClient.receive(JSON.stringify({v: 1, op: 'hello', epoch: 'reply'}));
    const id = replyClient[name](...args, 'owner', (error, data) => { replied = data; });
    replyClient.receive(JSON.stringify({v: 1, op: 'reply', epoch: 'reply', topic: id.split('-')[0], id: id, error: '', data: {ok: true}}));
    assert.deepStrictEqual(replied, {ok: true}, `${name} reply was dropped`);
}
console.log('every query topic receives its reply');

// The client accepts exactly the state topics the broker publishes, so a new topic
// cannot reach the broker and be dropped here (the keyboard layouts once were).
{
    const { stateTopics } = require('../DesktopDataProtocol.js');
    const { execFileSync } = require('child_process');
    const path = require('path');
    const scripts = path.join(__dirname, '..', 'scripts');
    const brokerTopics = JSON.parse(execFileSync('python3', ['-c',
        'import json, sys; sys.path.insert(0, sys.argv[1]); import bar_data_topics; print(json.dumps(sorted(bar_data_topics.TOPICS)))',
        scripts]).toString());
    assert.deepStrictEqual([...stateTopics].sort(), brokerTopics);
    const keyboard = createClient(() => {}, () => {});
    keyboard.receive(JSON.stringify({v: 1, op: 'hello', epoch: 'k'}));
    keyboard.observe('keyboard.layouts', 'menu');
    keyboard.receive(JSON.stringify({v: 1, op: 'state', epoch: 'k', topic: 'keyboard.layouts', seq: 1, status: 'ready', data: {layouts: [{index: 0, label: 'English (US)', code: 'US'}], active: 0}, ageMs: 0}));
    assert.strictEqual(keyboard.states['keyboard.layouts'].data.active, 0);
    console.log('state topics match the broker');
}
