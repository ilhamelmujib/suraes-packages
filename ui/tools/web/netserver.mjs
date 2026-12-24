// A test server for the web check's network scenes (CORS on, except for /nocors): JSON, an echo of
// the request, a slow answer, a server-sent event stream, an error status, a redirect, a large body.
// `node netserver.mjs [PORT]`; the check script starts it with `netServer(port)`.
import http from 'node:http';
import { fileURLToPath } from 'node:url';

const cors = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*', 'access-control-expose-headers': '*' };

export function netServer(port = 0) {
  const server = http.createServer(async (req, res) => {
    const url = new URL(req.url, 'http://x');
    const send = (status, body, type = 'application/json', extra = {}) => { res.writeHead(status, { 'content-type': type, ...cors, ...extra }); res.end(body); };
    if (req.method === 'OPTIONS') return send(204, '');
    const chunks = [];
    for await (const c of req) chunks.push(c);
    const body = Buffer.concat(chunks).toString();
    server.log.push(`${req.method} ${url.pathname}`);
    switch (url.pathname) {
      case '/json': return send(200, '{"hello":"world","n":42}', 'application/json', { 'x-answer': 'yes' });
      case '/echo': return send(200, JSON.stringify({ method: req.method, type: req.headers['content-type'] || '', test: req.headers['x-test'] || '', cookie: req.headers.cookie || '', body }));
      case '/slow': return setTimeout(() => send(200, '{"slow":true}'), +url.searchParams.get('ms') || 1500);
      case '/status': return send(+url.searchParams.get('code') || 500, '{"error":"on purpose"}');
      case '/redirect': return send(302, '', 'text/plain', { location: '/json' });
      case '/big': return send(200, Buffer.alloc(1 << 20, 97), 'application/octet-stream');
      case '/nocors': res.writeHead(200, { 'content-type': 'application/json' }); return res.end('{"secret":1}');
      case '/sse': {
        res.writeHead(200, { 'content-type': 'text/event-stream', 'cache-control': 'no-cache', ...cors });
        let i = 0;
        const timer = setInterval(() => {
          res.write(`event: message\ndata: {"i":${i}}\n\n`);
          if (++i === 5) { clearInterval(timer); res.write('data: [DONE]\n\n'); res.end(); }
        }, 250);
        req.on('close', () => clearInterval(timer));
        return;
      }
      case '/v1/chat/completions': {
        // an OpenAI-style stream: one word a chunk, then [DONE]
        res.writeHead(200, { 'content-type': 'text/event-stream', 'cache-control': 'no-cache', ...cors });
        const words = ['Hello', ' from', ' the', ' fake', ' model'];
        let i = 0;
        const timer = setInterval(() => {
          const chunk = { id: 'c1', object: 'chat.completion.chunk', created: 1, model: 'fake', choices: [{ index: 0, delta: i === 0 ? { role: 'assistant', content: words[0] } : { content: words[i] }, finish_reason: i === words.length - 1 ? 'stop' : null }] };
          res.write(`data: ${JSON.stringify(chunk)}\n\n`);
          if (++i === words.length) { clearInterval(timer); res.write('data: [DONE]\n\n'); res.end(); }
        }, 200);
        req.on('close', () => clearInterval(timer));
        return;
      }
      case '/pic.png': return send(404, 'no');
      default: return send(404, '{"error":"not found"}');
    }
  });
  server.log = [];
  return new Promise((ok) => server.listen(port, () => ok(server)));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const s = await netServer(+(process.argv[2] || 8210));
  console.log(`http://localhost:${s.address().port}/`);
}
