// A WebSocket test server for the web check, written by hand (no npm package): the handshake and the
// frames of RFC 6455. `/echo` sends back every text and binary message; the text `close-me` makes it
// close with code 4001 and the reason `bye`, `drop` makes it cut the connection, `stream` makes it send
// twelve messages 50 ms apart; `/sub` chooses the subprotocol `chat` when it is offered.
// `node wsserver.mjs [PORT]`; the check script uses `wsServer(port)`.
import http from 'node:http';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const GUID = '258EAFA5-E914-47DA-95CA-C5AB0DC85B11';

function frame(op, payload) {
  const n = payload.length;
  const head = n < 126 ? Buffer.from([0x80 | op, n]) : n < 65536 ? Buffer.from([0x80 | op, 126, n >> 8, n & 255]) : (() => { const b = Buffer.alloc(10); b[0] = 0x80 | op; b[1] = 127; b.writeBigUInt64BE(BigInt(n), 2); return b; })();
  return Buffer.concat([head, payload]);
}

export function wsServer(port = 0) {
  const server = http.createServer((req, res) => { res.writeHead(426); res.end('upgrade'); });
  server.log = [];
  server.sockets = new Set();
  server.on('upgrade', (req, socket) => {
    const url = new URL(req.url, 'http://x');
    const key = req.headers['sec-websocket-key'];
    const offered = (req.headers['sec-websocket-protocol'] || '').split(',').map((s) => s.trim()).filter(Boolean);
    server.log.push(`${url.pathname} ${offered.join(',')}`);
    if (url.pathname === '/refuse') { socket.end('HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n'); return; }
    let head = `HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${crypto.createHash('sha1').update(key + GUID).digest('base64')}\r\n`;
    if (url.pathname === '/sub' && offered.includes('chat')) head += 'Sec-WebSocket-Protocol: chat\r\n';
    socket.write(head + '\r\n');
    server.sockets.add(socket);
    socket.on('close', () => server.sockets.delete(socket));
    socket.on('error', () => {});
    let buf = Buffer.alloc(0), parts = [], first = 0, closing = false;
    socket.on('data', (d) => {
      buf = Buffer.concat([buf, d]);
      for (;;) {
        if (buf.length < 2) return;
        const op = buf[0] & 15, fin = (buf[0] & 128) !== 0;
        let n = buf[1] & 127, at = 2;
        if (n === 126) { if (buf.length < 4) return; n = buf.readUInt16BE(2); at = 4; }
        else if (n === 127) { if (buf.length < 10) return; n = Number(buf.readBigUInt64BE(2)); at = 10; }
        if (buf.length < at + 4 + n) return;
        const mask = buf.subarray(at, at + 4);
        const data = Buffer.from(buf.subarray(at + 4, at + 4 + n));
        for (let i = 0; i < n; i++) data[i] ^= mask[i & 3];
        buf = buf.subarray(at + 4 + n);
        if (op === 8) { if (!closing) socket.write(frame(8, data)); socket.end(); return; }
        if (op === 9) { socket.write(frame(10, data)); continue; }
        // a browser may send a long message in several frames: join them
        if (op === 0 || ((op === 1 || op === 2) && !fin)) {
          if (op) first = op;
          parts.push(data);
          if (!fin) continue;
        }
        if (op === 0 || op === 1 || op === 2) {
          const whole = op === 0 ? Buffer.concat(parts) : fin && !parts.length ? data : Buffer.concat(parts);
          const kind = op === 0 ? first : op;
          parts = [];
          const t = kind === 1 ? whole.toString() : '';
          if (t === 'close-me') { closing = true; socket.write(frame(8, Buffer.concat([Buffer.from([4001 >> 8, 4001 & 255]), Buffer.from('bye')]))); continue; }
          if (t === 'drop') { socket.destroy(); return; }
          if (t === 'stream') { let i = 0; const timer = setInterval(() => { if (socket.destroyed || i === 12) return clearInterval(timer); socket.write(frame(1, Buffer.from(`tick ${i++}`))); }, 50); continue; }
          socket.write(frame(kind, whole));
        }
      }
    });
  });
  return new Promise((ok) => server.listen(port, () => ok(server)));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const s = await wsServer(+(process.argv[2] || 8220));
  console.log(`ws://localhost:${s.address().port}/`);
}
