// The official TypeScript SDK v1 (2025-11-25 and older) as a client of our server.
//   node client.mjs --stdio PROGRAM [ARGS…]      node client.mjs --http URL
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { StreamableHTTPClientTransport } from '@modelcontextprotocol/sdk/client/streamableHttp.js';
import { ElicitRequestSchema, CreateMessageRequestSchema, ListRootsRequestSchema } from '@modelcontextprotocol/sdk/types.js';

const argv = process.argv.slice(2);
const client = new Client({ name: 'ts1-client', version: '1.0.0' }, { capabilities: { sampling: {}, elicitation: {}, roots: {} } });
client.setRequestHandler(ElicitRequestSchema, async () => ({ action: 'accept', content: { name: 'Ada' } }));
client.setRequestHandler(CreateMessageRequestSchema, async () => ({ role: 'assistant', content: { type: 'text', text: '42' }, model: 'test' }));
client.setRequestHandler(ListRootsRequestSchema, async () => ({ roots: [{ uri: 'file:///work' }] }));
const transport = argv[0] === '--stdio'
    ? new StdioClientTransport({ command: argv[1], args: argv.slice(2), stderr: 'inherit' })
    : new StreamableHTTPClientTransport(new URL(argv[1]));
await client.connect(transport);

function check(name, cond, extra) {
    if (!cond) {
        console.log(`FAIL ${name} ${extra === undefined ? '' : JSON.stringify(extra)}`);
        process.exitCode = 1;
    } else {
        console.log(`ok ${name}`);
    }
}
console.log(`version ${transport.protocolVersion ?? client.transport?.protocolVersion ?? '?'}`);
check('server name', client.getServerVersion()?.name === 'suraes-fixture', client.getServerVersion());
check('instructions', client.getInstructions() === 'A server for tests.');
const tools = await client.listTools();
check('listTools', tools.tools.some(t => t.name === 'add') && tools.tools.length >= 8);
check('add', (await client.callTool({ name: 'add', arguments: { a: 2, b: 40 } })).content[0].text === '42');
check('echo', (await client.callTool({ name: 'echo', arguments: { text: 'héllo wörld' } })).content[0].text === 'héllo wörld');
check('isError', (await client.callTool({ name: 'fail', arguments: {} })).isError === true);
const stats = await client.callTool({ name: 'stats', arguments: { a: 3, b: 4 } });
check('structuredContent', stats.structuredContent?.sum === 7, stats);
check('big', (await client.callTool({ name: 'big', arguments: { bytes: 10000 } })).content[0].text.length === 10000);
check('readResource', (await client.readResource({ uri: 'mem://a' })).contents[0].text === 'hello from a');
check('template', (await client.readResource({ uri: 'mem://item/9' })).contents[0].text === 'item 9');
check('listResources', (await client.listResources()).resources[0].uri === 'mem://a');
check('listResourceTemplates', (await client.listResourceTemplates()).resourceTemplates[0].uriTemplate === 'mem://item/{id}');
check('getPrompt', (await client.getPrompt({ name: 'greet', arguments: { who: 'Ada' } })).messages[0].content.text === 'Say hello to Ada.');
const seen = [];
const slow = await client.callTool({ name: 'slow', arguments: { steps: 4, stepMs: 10 } }, undefined, { onprogress: p => seen.push(p.progress) });
check('progress', slow.content[0].text === 'done 4' && seen.length === 4, { slow, seen });
check('elicitation', (await client.callTool({ name: 'ask', arguments: {} })).content[0].text === 'hello Ada');
check('sampling', (await client.callTool({ name: 'summarize', arguments: { text: 'what?' } })).content[0].text === 'the model said: 42');
check('roots', (await client.callTool({ name: 'roots', arguments: {} })).content[0].text === 'file:///work');
const ac = new AbortController();
const long = client.callTool({ name: 'slow', arguments: { steps: 500, stepMs: 10 } }, undefined, { signal: ac.signal }).then(() => 'finished', () => 'aborted');
setTimeout(() => ac.abort(), 200);
check('abort', (await long) === 'aborted');
await new Promise(r => setTimeout(r, 300));
check('after abort', (await client.callTool({ name: 'add', arguments: { a: 1, b: 1 } })).content[0].text === '2');
await client.close();
