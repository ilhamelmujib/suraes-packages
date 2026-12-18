// The pool workloads with mysql2's pool (Node.js): 16 concurrent callers share 8
// connections. Best of 5 runs, in milliseconds.
import mysql from 'mysql2/promise';

const env = (k, d) => process.env[k] || d;

async function best(name, body) {
  let fastest = Infinity;
  for (let k = 0; k < 5; k++) {
    const t = performance.now();
    await body();
    fastest = Math.min(fastest, performance.now() - t);
  }
  console.log(`${name} ${fastest.toFixed(1)}`);
}

const parallel = (n, body) => Promise.all(Array.from({ length: n }, (_, t) => body(t)));

const db = mysql.createPool({
  host: env('MYSQL_HOST', '127.0.0.1'),
  port: Number(env('MYSQL_PORT', '3306')),
  user: env('MYSQL_USER', 'root'),
  password: env('MYSQL_PASSWORD', ''),
  database: env('MYSQL_DB', 'bench'),
  connectionLimit: 8,
});
await parallel(8, () => db.query('select sleep(0.01)'));

await best('pool-point', () =>
  parallel(16, async (t) => {
    for (let k = 0; k < 2000; k++) {
      const i = t * 2000 + k;
      const [rows] = await db.execute('select ? + 1 as n', [i]);
      if (Number(rows[0].n) !== i + 1) throw new Error('wrong answer');
    }
  }));

await best('pool-rows', () =>
  parallel(16, async () => {
    for (let k = 0; k < 200; k++) {
      const [rows] = await db.execute('select id, name from bench_rows where id <= 100');
      if (rows.length !== 100) throw new Error('wrong count');
    }
  }));

await db.end();
