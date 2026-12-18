// The benchmark server on the official TypeScript SDK v2. No arguments: stdio; `--http PORT`.
import { McpServer, createMcpHandler } from '@modelcontextprotocol/server';
import { serveStdio } from '@modelcontextprotocol/server/stdio';
import { toNodeHandler } from '@modelcontextprotocol/node';
import { createServer } from 'node:http';
import * as z from 'zod/v4';

const unit = '0123456789abcdef';
function build() {
    const server = new McpServer({ name: 'bench', version: '0.1.0' });
    const text = t => ({ content: [{ type: 'text', text: t }] });
    server.registerTool('echo', { description: 'Sends the text back.', inputSchema: z.object({ text: z.string() }) }, async ({ text: t }) => text(t));
    server.registerTool('add', { description: 'Adds two numbers.', inputSchema: z.object({ a: z.number().int(), b: z.number().int() }) }, async ({ a, b }) => text(String(a + b)));
    server.registerTool('big', { description: 'Makes a text.', inputSchema: z.object({ bytes: z.number().int().default(10000) }) }, async ({ bytes }) => text(unit.repeat(Math.ceil(bytes / 16)).slice(0, bytes)));
    return server;
}
const argv = process.argv.slice(2);
const pi = argv.indexOf('--http');
if (pi >= 0) {
    const nodeHandler = toNodeHandler(createMcpHandler(build));
    createServer((req, res) => { void nodeHandler(req, res); }).listen(Number(argv[pi + 1]), '127.0.0.1');
} else {
    serveStdio(build);
}
