// The workloads of bench/README.md with mqtt.js (MQTT 3.1.1 by default, MQTT_VERSION=5 for 5.0).
'use strict';
const mqtt = require('mqtt');

const [host, port] = (process.env.MQTT_ADDR || '127.0.0.1:1883').split(':');
const WINDOW = 1000;
const proto = process.env.MQTT_VERSION === '5' ? 5 : 4;

function result(w, n, secs, extra = '') {
  console.log(`RESULT workload=${w} n=${n} secs=${secs}${extra}`);
}

function connect(id) {
  return new Promise((resolve, reject) => {
    const c = mqtt.connect({ host, port: Number(port), protocol: 'mqtt', protocolVersion: proto, clientId: id,
      keepalive: 60, clean: true, reconnectPeriod: 0, connectTimeout: 30000 });
    c.once('connect', () => resolve(c));
    c.once('error', reject);
  });
}

const end = (c) => new Promise((r) => c.end(false, {}, r));

async function publish(w, n, size, qos) {
  const c = await connect(`bench-pub-${w}`);
  const data = Buffer.alloc(size, 120);
  const start = process.hrtime.bigint();
  await new Promise((resolve) => {
    if (qos === 0) {
      // the publisher gives the event loop room now and then, as any program that does more than publish does
      let i = 0;
      const pump = () => {
        const stop = Math.min(n, i + 1000);
        for (; i < stop; i++) c.publish('bench/pub', data, { qos: 0 }, i === n - 1 ? () => resolve() : undefined);
        // a producer waits for the socket when it cannot take more
        if (i < n) { if (c.stream.writableNeedDrain) c.stream.once('drain', pump); else setImmediate(pump); }
      };
      pump();
      return;
    }
    // mqtt.js has no in-flight window: the program keeps WINDOW publishes outstanding
    let sent = 0;
    let done = 0;
    const fill = () => {
      while (sent < n && sent - done < WINDOW) {
        sent++;
        c.publish('bench/pub', data, { qos }, () => {
          if (++done === n) resolve();
          else fill();
        });
      }
    };
    fill();
  });
  result(w, n, Number(process.hrtime.bigint() - start) / 1e9);
  await end(c);
}

async function pubsub(w, n, size, qos) {
  const sc = await connect(`bench-sub-${w}`);
  const pc = await connect(`bench-pub-${w}`);
  let got = 0;
  const all = new Promise((resolve) => {
    sc.on('message', () => { if (++got === n) resolve(); });
  });
  await new Promise((res, rej) => sc.subscribe('bench/ps', { qos }, (e) => (e ? rej(e) : res())));
  const data = Buffer.alloc(size, 120);
  const start = process.hrtime.bigint();
  // the publisher gives the event loop room now and then, so that the subscriber can read
  let sent = 0;
  let done = 0;
  const pump = () => {
    const stop = Math.min(n, sent + 1000);
    for (; sent < stop; sent++) {
      if (qos === 0) pc.publish('bench/ps', data, { qos });
      else pc.publish('bench/ps', data, { qos }, () => { done++; });
    }
    if (sent < n) { if (pc.stream.writableNeedDrain) pc.stream.once('drain', pump); else setImmediate(pump); }
  };
  pump();
  await all;
  result(w, n, Number(process.hrtime.bigint() - start) / 1e9);
  await end(sc);
  await end(pc);
}

async function rtt(w, n, qos) {
  const c = await connect(`bench-rtt-${w}`);
  let wake = null;
  c.on('message', () => { if (wake) { const f = wake; wake = null; f(); } });
  await new Promise((res, rej) => c.subscribe('bench/rtt', { qos }, (e) => (e ? rej(e) : res())));
  const data = Buffer.from('0123456789abcdef');
  const one = () => new Promise((r) => { wake = r; c.publish('bench/rtt', data, { qos }); });
  for (let i = 0; i < 1000; i++) await one();
  const lat = [];
  const start = process.hrtime.bigint();
  for (let i = 0; i < n; i++) {
    const t = process.hrtime.bigint();
    await one();
    lat.push(Number(process.hrtime.bigint() - t) / 1000);
  }
  const secs = Number(process.hrtime.bigint() - start) / 1e9;
  lat.sort((a, b) => a - b);
  const mean = lat.reduce((a, b) => a + b, 0) / lat.length;
  result(w, n, secs, ` p50_us=${lat[Math.floor(lat.length * 0.5)]} p99_us=${lat[Math.floor(lat.length * 0.99)]} mean_us=${mean}`);
  await end(c);
}

async function conns(n) {
  const start = process.hrtime.bigint();
  const cs = await Promise.all(Array.from({ length: n }, (_, i) => connect(`bench-conn-${i}`)));
  result('conns', n, Number(process.hrtime.bigint() - start) / 1e9);
  await new Promise((r) => setTimeout(r, 500));
  await Promise.all(cs.map(end));
}

async function startup() {
  const t = process.hrtime.bigint();
  const c = await connect('bench-startup');
  await new Promise((res, rej) => c.publish('bench/first', 'x', { qos: 1 }, (e) => (e ? rej(e) : res())));
  result('startup', 1, Number(process.hrtime.bigint() - t) / 1e9);
  await end(c);
}

const W = {
  'startup': startup,
  'pub-q0-small': () => publish('pub-q0-small', 2000000, 16, 0),
  'pub-q0-1k': () => publish('pub-q0-1k', 500000, 1024, 0),
  'pub-q1-small': () => publish('pub-q1-small', 500000, 16, 1),
  'pub-q1-1k': () => publish('pub-q1-1k', 200000, 1024, 1),
  'pub-q2-small': () => publish('pub-q2-small', 200000, 16, 2),
  'pub-q2-1k': () => publish('pub-q2-1k', 100000, 1024, 2),
  'pubsub-q0-small': () => pubsub('pubsub-q0-small', 500000, 16, 0),
  'pubsub-q0-1k': () => pubsub('pubsub-q0-1k', 200000, 1024, 0),
  'pubsub-q1-small': () => pubsub('pubsub-q1-small', 300000, 16, 1),
  'pubsub-q1-1k': () => pubsub('pubsub-q1-1k', 100000, 1024, 1),
  'rtt-q0': () => rtt('rtt-q0', 20000, 0),
  'rtt-q1': () => rtt('rtt-q1', 20000, 1),
  'conns': () => conns(1000),
};

const w = process.argv[2] || 'startup';
if (!W[w]) { console.error('unknown workload', w); process.exit(1); }
W[w]().then(() => process.exit(0), (e) => { console.error(e); process.exit(1); });
