// mysql2 on the workloads of bench/README.md: prepared statements (`execute`), one
// connection, and LOAD DATA LOCAL INFILE from a stream.
import mysql from 'mysql2/promise';
import { Readable } from 'node:stream';

const env = (k, d) => process.env[k] || d;
const only = process.env.ONLY || '';

const conn = await mysql.createConnection({
  host: env('MYSQL_HOST', '127.0.0.1'),
  port: Number(env('MYSQL_PORT', '3306')),
  user: env('MYSQL_USER', 'root'),
  password: env('MYSQL_PASSWORD', ''),
  database: env('MYSQL_DB', 'bench'),
  infileStreamFactory: () => rowsStream(),
});

function* feed() {
  let buf = [];
  for (let i = 0; i < 200000; i++) {
    buf.push(`${i}\titem ${i}\t${i * 1.5}\t${i % 2 === 0 ? 1 : 0}\n`);
    if (buf.length === 1000) {
      yield Buffer.from(buf.join(''));
      buf = [];
    }
  }
  if (buf.length) yield Buffer.from(buf.join(''));
}
function rowsStream() {
  return Readable.from(feed());
}

async function best(name, f) {
  if (only && only !== name) return;
  let fastest = Infinity;
  for (let k = 0; k < 5; k++) {
    const t = process.hrtime.bigint();
    await f();
    const d = Number(process.hrtime.bigint() - t) / 1e6;
    if (d < fastest) fastest = d;
  }
  console.log(`${name} ${fastest.toFixed(1)}`);
}

await best('point', async () => {
  for (let i = 0; i < 20000; i++) {
    const [rows] = await conn.execute('select ? + 1 as n', [i]);
    if (Number(rows[0].n) !== i + 1) process.exit(2);
  }
});

const rowsSql = 'select id, name, price, ok from bench_rows';

// rows arrive as one array per statement (mysql2 reads the whole result); read by position
await best('rows', async () => {
  for (let k = 0; k < 10; k++) {
    const [rows] = await conn.execute({ sql: rowsSql, rowsAsArray: true });
    let sum = 0;
    for (const r of rows) {
      sum += r[0];
      void r[1]; void r[2]; void r[3];
    }
    if (sum !== 5000050000) process.exit(3);
  }
});

await best('rows-all', async () => {
  for (let k = 0; k < 10; k++) {
    const [rows] = await conn.execute(rowsSql);
    const items = rows.map((r) => ({ id: r.id, name: r.name, price: r.price, ok: r.ok === 1 }));
    let sum = 0;
    for (const it of items) sum += it.id;
    if (sum !== 5000050000) process.exit(3);
  }
});

await best('rows-named', async () => {
  for (let k = 0; k < 10; k++) {
    const [rows] = await conn.execute(rowsSql);
    let sum = 0;
    for (const r of rows) {
      sum += r['id'];
      void r['name']; void r['price']; void r['ok'];
    }
    if (sum !== 5000050000) process.exit(3);
  }
});

const ins = 'insert into bench_items values (?, ?, ?, ?)';
await best('insert', async () => {
  await conn.query('truncate bench_items');
  await conn.beginTransaction();
  for (let i = 0; i < 10000; i++) {
    await conn.execute(ins, [i, `item ${i}`, i * 1.5, i % 2 === 0 ? 1 : 0]);
  }
  await conn.commit();
});

// mysql2 queues the commands and writes them one after another: all 1,000 at once
await best('batch', async () => {
  await conn.query('truncate bench_items');
  await conn.beginTransaction();
  for (let b = 0; b < 10; b++) {
    const all = [];
    for (let j = 0; j < 1000; j++) {
      const i = b * 1000 + j;
      all.push(conn.execute(ins, [i, `item ${i}`, i * 1.5, i % 2 === 0 ? 1 : 0]));
    }
    await Promise.all(all);
  }
  await conn.commit();
});

await best('load', async () => {
  await conn.query('truncate bench_items');
  const [r] = await conn.query({
    sql: "load data local infile 'rows' into table bench_items character set binary fields terminated by '\\t' lines terminated by '\\n'",
    infileStreamFactory: () => rowsStream(),
  });
  if (r.affectedRows !== 200000) process.exit(6);
});

await conn.end();
