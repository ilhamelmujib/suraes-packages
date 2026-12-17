// The pool workloads with node-postgres's Pool (Node.js): 16 concurrent callers share 8
// connections. Best of 5 runs, in milliseconds.
//
//     npm install && PG_URL=postgres://user:pass@127.0.0.1:5432/db node pool.js
import pg from "pg";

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

const db = new pg.Pool({ connectionString: process.env.PG_URL, max: 8 });
await parallel(8, () => db.query("select pg_sleep(0.01)"));

await best("pool-point", () =>
  parallel(16, async (t) => {
    for (let k = 0; k < 2000; k++) {
      const i = t * 2000 + k;
      const r = await db.query({ name: "point", text: "select $1::int + 1 as n", values: [i] });
      if (r.rows[0].n !== i + 1) throw new Error("wrong answer");
    }
  }));

await best("pool-rows", () =>
  parallel(16, async () => {
    for (let k = 0; k < 200; k++) {
      const r = await db.query({ name: "rows100", text: "select i as id, 'item ' || i as name from generate_series(1, 100) i" });
      if (r.rows.length !== 100) throw new Error("wrong count");
    }
  }));

await db.end();
