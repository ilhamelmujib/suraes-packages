// The official TypeScript SDK (v2, 2026-07-28) as a client of our server.
//   node client.mjs --stdio PROGRAM [ARGS…] [--mode auto|legacy|modern]
//   node client.mjs --http URL [--mode …]
import { Client, StreamableHTTPClientTransport } from '@modelcontextprotocol/client';
import { StdioClientTransport } from '@modelcontextprotocol/client/stdio';

const argv = process.argv.slice(2);
let mode = 'auto';
const mi = argv.indexOf('--mode');
if (mi >= 0) {
    mode = argv[mi + 1];
    argv.splice(mi, 2);
}
const versionNegotiation = mode === 'legacy' ? { mode: 'legacy' } : mode === 'modern' ? { mode: { pin: '2026-07-28' } } : { mode: 'auto' };
const client = new Client({ name: 'ts2-client', version: '1.0.0' }, {
    versionNegotiation,
    capabilities: { sampling: {}, elicitation: { form: {} }, roots: {} },
});
client.setRequestHandler('elicitation/create', async () => ({ action: 'accept', content: { name: 'Ada' } }));
client.setRequestHandler('sampling/createMessage', async () => ({ role: 'assistant', content: { type: 'text', text: '42' }, model: 'test' }));
client.setRequestHandler('roots/list', async () => ({ roots: [{ uri: 'file:///work' }] }));

let transport;
if (argv[0] === '--stdio') {
    transport = new StdioClientTransport({ command: argv[1], args: argv.slice(2), stderr: 'inherit' });
} else {
    transport = new StreamableHTTPClientTransport(new URL(argv[1]));
}
await client.connect(transport);

function check(name, cond, extra) {
    if (!cond) {
        console.log(`FAIL ${name} ${extra === undefined ? '' : JSON.stringify(extra)}`);
        process.exitCode = 1;
    } else {
        console.log(`ok ${name}`);
    }
}

const discover = client.getDiscoverResult?.();
console.log(`era ${discover ? 'modern' : 'legacy'}`);
if (mode === 'legacy') check('legacy era', !discover);
if (mode === 'modern') check('modern era', !!discover);
check('server name', client.getServerVersion()?.name === 'suraes-fixture', client.getServerVersion());
check('instructions', client.getInstructions() === 'A server for tests.', client.getInstructions());

const tools = await client.listTools();
check('listTools', tools.tools.some(t => t.name === 'add') && tools.tools.length >= 8, tools.tools.map(t => t.name));
const add = await client.callTool({ name: 'add', arguments: { a: 2, b: 40 } });
check('add', add.content[0].text === '42', add);
const echo = await client.callTool({ name: 'echo', arguments: { text: 'héllo wörld' } });
check('echo', echo.content[0].text === 'héllo wörld', echo);
const fail = await client.callTool({ name: 'fail', arguments: {} });
check('isError', fail.isError === true, fail);
const stats = await client.callTool({ name: 'stats', arguments: { a: 3, b: 4 } });
check('structuredContent', stats.structuredContent?.sum === 7 && stats.structuredContent?.product === 12, stats);
const big = await client.callTool({ name: 'big', arguments: { bytes: 10000 } });
check('big', big.content[0].text.length === 10000);
const res = await client.readResource({ uri: 'mem://a' });
check('readResource', res.contents[0].text === 'hello from a', res);
const item = await client.readResource({ uri: 'mem://item/9' });
check('template', item.contents[0].text === 'item 9', item);
const rl = await client.listResources();
check('listResources', rl.resources[0].uri === 'mem://a', rl);
const tl = await client.listResourceTemplates();
check('listResourceTemplates', tl.resourceTemplates[0].uriTemplate === 'mem://item/{id}', tl);
const prompt = await client.getPrompt({ name: 'greet', arguments: { who: 'Ada' } });
check('getPrompt', prompt.messages[0].content.text === 'Say hello to Ada.', prompt);
const pl = await client.listPrompts();
check('listPrompts', pl.prompts[0].name === 'greet', pl);

const seen = [];
const slow = await client.callTool({ name: 'slow', arguments: { steps: 4, stepMs: 10 } }, { onprogress: p => seen.push(p.progress) });
check('progress', slow.content[0].text === 'done 4' && seen.length === 4, { slow, seen });

const ask = await client.callTool({ name: 'ask', arguments: {} });
check('elicitation', ask.content[0].text === 'hello Ada', ask);
const sample = await client.callTool({ name: 'summarize', arguments: { text: 'what?' } });
check('sampling', sample.content[0].text === 'the model said: 42', sample);
const roots = await client.callTool({ name: 'roots', arguments: {} });
check('roots', roots.content[0].text === 'file:///work', roots);

// cancellation: abort a long call; the tool must stop
const ac = new AbortController();
const long = client.callTool({ name: 'slow', arguments: { steps: 500, stepMs: 10 } }, { signal: ac.signal }).then(() => 'finished', () => 'aborted');
setTimeout(() => ac.abort(), 200);
check('abort', (await long) === 'aborted');
await new Promise(r => setTimeout(r, 300));
const after = await client.callTool({ name: 'add', arguments: { a: 1, b: 1 } });
check('after abort', after.content[0].text === '2', after);

await client.close();
