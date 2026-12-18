// The official TypeScript SDK (v2) as a server, with the tools of tests/fixture/server.sur,
// for our client. stdio by default; `--http PORT` for Streamable HTTP; `--modern-only`.
import { McpServer, ResourceTemplate, createMcpHandler, inputRequired, acceptedContent, inputResponse } from '@modelcontextprotocol/server';
import { serveStdio } from '@modelcontextprotocol/server/stdio';
import { toNodeHandler } from '@modelcontextprotocol/node';
import { createServer } from 'node:http';
import * as z from 'zod/v4';

const argv = process.argv.slice(2);
const modernOnly = argv.includes('--modern-only');

function build() {
    const server = new McpServer({ name: 'ts2-server', version: '1.0.0' }, { instructions: 'A server for tests.' });
    const text = t => ({ content: [{ type: 'text', text: t }] });
    server.registerTool('add', { description: 'Adds two numbers.', inputSchema: z.object({ a: z.number().int(), b: z.number().int() }) }, async ({ a, b }) => text(String(a + b)));
    server.registerTool('echo', { description: 'Sends the text back.', inputSchema: z.object({ text: z.string() }) }, async ({ text: t }) => text(t));
    server.registerTool('big', { description: 'Makes a text.', inputSchema: z.object({ bytes: z.number().int().default(10000) }) }, async ({ bytes }) => text('0123456789abcdef'.repeat(Math.ceil(bytes / 16)).slice(0, bytes)));
    server.registerTool('stats', {
        description: 'Sum and product.',
        inputSchema: z.object({ a: z.number().int(), b: z.number().int() }),
        outputSchema: z.object({ sum: z.number(), product: z.number() }),
    }, async ({ a, b }) => ({ content: [{ type: 'text', text: JSON.stringify({ sum: a + b, product: a * b }) }], structuredContent: { sum: a + b, product: a * b } }));
    server.registerTool('fail', { description: 'Always fails.', inputSchema: z.object({}) }, async () => ({ content: [{ type: 'text', text: 'this tool always fails' }], isError: true }));
    server.registerTool('slow', { description: 'Works in steps.', inputSchema: z.object({ steps: z.number().int().default(10), stepMs: z.number().int().default(20) }) }, async ({ steps, stepMs }, ctx) => {
        const token = ctx.mcpReq._meta?.progressToken;
        for (let i = 1; i <= steps; i++) {
            if (ctx.mcpReq.signal.aborted) {
                return text('cancelled');
            }
            await new Promise(r => setTimeout(r, stepMs));
            if (token !== undefined) {
                await ctx.mcpReq.notify({ method: 'notifications/progress', params: { progressToken: token, progress: i, total: steps, message: `step ${i}` } });
            }
        }
        return text(`done ${steps}`);
    });
    server.registerTool('ask', { description: 'Asks for a name.', inputSchema: z.object({}) }, async (_args, ctx) => {
        const answer = acceptedContent(ctx.mcpReq.inputResponses, 'who', z.object({ name: z.string() }));
        if (!answer) {
            return inputRequired({ inputRequests: { who: inputRequired.elicit({ message: 'What is your name?', requestedSchema: { type: 'object', properties: { name: { type: 'string' } }, required: ['name'] } }) } });
        }
        return text(`hello ${answer.name}`);
    });
    server.registerTool('summarize', { description: 'Asks the model.', inputSchema: z.object({ text: z.string() }) }, async ({ text: t }, ctx) => {
        const r = inputResponse(ctx.mcpReq.inputResponses, 'q');
        if (r.kind !== 'sampling') {
            return inputRequired({ inputRequests: { q: inputRequired.createMessage({ messages: [{ role: 'user', content: { type: 'text', text: t } }], maxTokens: 50 }) } });
        }
        return text(`the model said: ${r.result.content.text}`);
    });
    server.registerTool('roots', { description: 'Lists roots.', inputSchema: z.object({}) }, async (_args, ctx) => {
        const r = inputResponse(ctx.mcpReq.inputResponses, 'r');
        if (r.kind !== 'roots') {
            return inputRequired({ inputRequests: { r: inputRequired.listRoots() } });
        }
        return text(r.roots.map(x => x.uri).join(','));
    });
    server.registerResource('a', 'mem://a', { description: 'The a resource.', mimeType: 'text/plain' }, async uri => ({ contents: [{ uri: uri.href, text: 'hello from a' }] }));
    server.registerResource('item', new ResourceTemplate('mem://item/{id}', { list: undefined }), { description: 'An item.' }, async (uri, { id }) => ({ contents: [{ uri: uri.href, text: `item ${id}` }] }));
    server.registerPrompt('greet', { description: 'Greets someone.', argsSchema: z.object({ who: z.string() }) }, async ({ who }) => ({ messages: [{ role: 'user', content: { type: 'text', text: `Say hello to ${who}.` } }] }));
    return server;
}

const options = modernOnly ? { legacy: 'reject' } : {};
const pi = argv.indexOf('--http');
if (pi >= 0) {
    const handler = createMcpHandler(build, options);
    const nodeHandler = toNodeHandler(handler);
    const http = createServer((req, res) => { void nodeHandler(req, res); });
    http.listen(Number(argv[pi + 1]), '127.0.0.1', () => {
        console.log(`listening ${http.address().port}`);
    });
} else {
    serveStdio(build, options);
}
