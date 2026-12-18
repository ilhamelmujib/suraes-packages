// The official TypeScript SDK v1 as a server (stdio, or `--http PORT` with sessions), for our client.
import { McpServer, ResourceTemplate } from '@modelcontextprotocol/sdk/server/mcp.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import { StreamableHTTPServerTransport } from '@modelcontextprotocol/sdk/server/streamableHttp.js';
import { createServer } from 'node:http';
import { randomUUID } from 'node:crypto';
import { z } from 'zod';
import { ElicitResultSchema, CreateMessageResultSchema, ListRootsResultSchema } from '@modelcontextprotocol/sdk/types.js';

function build() {
    const server = new McpServer({ name: 'ts1-server', version: '1.0.0' }, { instructions: 'A server for tests.' });
    const text = t => ({ content: [{ type: 'text', text: t }] });
    server.registerTool('add', { description: 'Adds two numbers.', inputSchema: { a: z.number().int(), b: z.number().int() } }, async ({ a, b }) => text(String(a + b)));
    server.registerTool('echo', { description: 'Sends the text back.', inputSchema: { text: z.string() } }, async ({ text: t }) => text(t));
    server.registerTool('big', { description: 'Makes a text.', inputSchema: { bytes: z.number().int().default(10000) } }, async ({ bytes }) => text('0123456789abcdef'.repeat(Math.ceil(bytes / 16)).slice(0, bytes)));
    server.registerTool('stats', { description: 'Sum and product.', inputSchema: { a: z.number().int(), b: z.number().int() }, outputSchema: { sum: z.number(), product: z.number() } },
        async ({ a, b }) => ({ content: [{ type: 'text', text: JSON.stringify({ sum: a + b, product: a * b }) }], structuredContent: { sum: a + b, product: a * b } }));
    server.registerTool('fail', { description: 'Always fails.', inputSchema: {} }, async () => ({ content: [{ type: 'text', text: 'this tool always fails' }], isError: true }));
    server.registerTool('slow', { description: 'Works in steps.', inputSchema: { steps: z.number().int().default(10), stepMs: z.number().int().default(20) } }, async ({ steps, stepMs }, extra) => {
        const token = extra._meta?.progressToken;
        for (let i = 1; i <= steps; i++) {
            if (extra.signal.aborted) {
                return text('cancelled');
            }
            await new Promise(r => setTimeout(r, stepMs));
            if (token !== undefined) {
                await extra.sendNotification({ method: 'notifications/progress', params: { progressToken: token, progress: i, total: steps, message: `step ${i}` } });
            }
        }
        return text(`done ${steps}`);
    });
    server.registerTool('ask', { description: 'Asks for a name.', inputSchema: {} }, async (_a, extra) => {
        const r = await extra.sendRequest({ method: 'elicitation/create', params: { message: 'What is your name?', requestedSchema: { type: 'object', properties: { name: { type: 'string' } }, required: ['name'] } } }, ElicitResultSchema);
        return text(r.action === 'accept' ? `hello ${r.content.name}` : 'no name');
    });
    server.registerTool('summarize', { description: 'Asks the model.', inputSchema: { text: z.string() } }, async ({ text: t }, extra) => {
        const r = await extra.sendRequest({ method: 'sampling/createMessage', params: { messages: [{ role: 'user', content: { type: 'text', text: t } }], maxTokens: 50 } }, CreateMessageResultSchema);
        return text(`the model said: ${r.content.text}`);
    });
    server.registerTool('roots', { description: 'Lists roots.', inputSchema: {} }, async (_a, extra) => {
        const r = await extra.sendRequest({ method: 'roots/list' }, ListRootsResultSchema);
        return text(r.roots.map(x => x.uri).join(','));
    });
    server.registerResource('a', 'mem://a', { description: 'The a resource.', mimeType: 'text/plain' }, async uri => ({ contents: [{ uri: uri.href, text: 'hello from a' }] }));
    server.registerResource('item', new ResourceTemplate('mem://item/{id}', { list: undefined }), { description: 'An item.' }, async (uri, { id }) => ({ contents: [{ uri: uri.href, text: `item ${id}` }] }));
    server.registerPrompt('greet', { description: 'Greets someone.', argsSchema: { who: z.string() } }, async ({ who }) => ({ messages: [{ role: 'user', content: { type: 'text', text: `Say hello to ${who}.` } }] }));
    return server;
}

const argv = process.argv.slice(2);
const pi = argv.indexOf('--http');
if (pi >= 0) {
    const sessions = new Map();
    const http = createServer(async (req, res) => {
        const chunks = [];
        for await (const c of req) chunks.push(c);
        const raw = Buffer.concat(chunks).toString();
        const body = raw ? JSON.parse(raw) : undefined;
        const sid = req.headers['mcp-session-id'];
        let transport = sid ? sessions.get(sid) : undefined;
        if (!transport) {
            transport = new StreamableHTTPServerTransport({ sessionIdGenerator: () => randomUUID(), onsessioninitialized: id => sessions.set(id, transport) });
            await build().connect(transport);
        }
        await transport.handleRequest(req, res, body);
    });
    http.listen(Number(argv[pi + 1]), '127.0.0.1', () => console.log(`listening ${http.address().port}`));
} else {
    await build().connect(new StdioServerTransport());
}
