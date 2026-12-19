// amqplib benchmark client. Usage: node bench.js <workload> <count> <size>
const amqp = require('amqplib');
const { performance } = require('perf_hooks');

const QUEUE = 'bench.q';
const URL = process.env.AMQP_URL || 'amqp://guest:guest@127.0.0.1:35672/%2f';
const [, , w, c, s] = process.argv;
const count = parseInt(c || '0', 10);
const body = Buffer.alloc(parseInt(s || '0', 10), 'x');

function out(n, secs, p50 = 0, p99 = 0) {
  console.log(`ok msgs=${n} secs=${secs.toFixed(4)} rate=${Math.round(n / secs)} p50_us=${Math.round(p50)} p99_us=${Math.round(p99)}`);
}
const now = () => performance.now() / 1000;
const drain = (ch) => new Promise((r) => ch.once('drain', r));

async function declare(ch, name, purge = true) {
  await ch.assertQueue(name, { durable: true });
  if (purge) await ch.purgeQueue(name);
}

async function main() {
  if (w === 'startup') {
    const t = now();
    const conn = await amqp.connect(URL);
    const ch = await conn.createChannel();
    await ch.assertQueue(QUEUE, { durable: true });
    await conn.close();
    return out(1, now() - t);
  }
  const conn = await amqp.connect(URL);
  if (w === 'publish') {
    const ch = await conn.createChannel();
    await declare(ch, QUEUE);
    const t = now();
    for (let i = 0; i < count; i++) {
      if (!ch.sendToQueue(QUEUE, body)) await drain(ch);
    }
    await ch.checkQueue(QUEUE);
    out(count, now() - t);
  } else if (w === 'confirm') {
    const ch = await conn.createConfirmChannel();
    await declare(ch, QUEUE);
    let inflight = 0, acked = 0, wake = null;
    const cb = (err) => {
      if (err) throw err;
      inflight--; acked++;
      if (wake && inflight < 1000) { const f = wake; wake = null; f(); }
    };
    const t = now();
    for (let i = 0; i < count; i++) {
      inflight++;
      const ok = ch.sendToQueue(QUEUE, body, {}, cb);
      if (!ok) await drain(ch);
      if (inflight >= 1000) await new Promise((r) => (wake = r));
    }
    await ch.waitForConfirms();
    out(count, now() - t);
  } else if (w === 'consume' || w === 'consume-auto') {
    const auto = w === 'consume-auto';
    const ch = await conn.createChannel();
    if (!auto) await ch.prefetch(1000);
    const t = now();
    await new Promise((resolve) => {
      let n = 0;
      ch.consume(QUEUE, (m) => {
        n++;
        if (!auto && (n % 100 === 0 || n === count)) ch.ack(m, true);
        if (n === count) resolve();
      }, { noAck: auto });
    });
    out(count, now() - t);
  } else if (w === 'rpc') {
    const ch = await conn.createChannel();
    const rch = await conn.createChannel();
    await declare(rch, 'bench.rpc');
    await rch.consume('bench.rpc', (m) => {
      rch.sendToQueue(m.properties.replyTo, m.content, { correlationId: m.properties.correlationId });
    }, { noAck: true });
    let pending = null;
    await ch.consume('amq.rabbitmq.reply-to', () => { const f = pending; pending = null; f(); }, { noAck: true });
    const lat = [];
    const t = now();
    for (let i = 0; i < count; i++) {
      const s0 = performance.now();
      const p = new Promise((r) => (pending = r));
      ch.sendToQueue('bench.rpc', body, { replyTo: 'amq.rabbitmq.reply-to', correlationId: String(i) });
      await p;
      lat.push((performance.now() - s0) * 1000);
    }
    const el = now() - t;
    lat.sort((a, b) => a - b);
    out(count, el, lat[Math.floor(lat.length / 2)], lat[Math.floor(lat.length * 99 / 100)]);
  } else {
    throw new Error('unknown workload ' + w);
  }
  await conn.close();
}

main().catch((e) => { console.error('error:', e); process.exit(1); });
