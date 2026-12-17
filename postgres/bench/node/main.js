// The postgres package's workloads with node-postgres (Node.js): best of 5 runs, in
// milliseconds.
//
//     npm install && PG_URL=postgres://user:pass@127.0.0.1:5432/db node main.js
import pg from "pg";
import { from as copyFrom } from "pg-copy-streams";

const ROWS_SQL = "select i as id, 'item ' || i as name, i * 1.5::float8 as price, i % 2 = 0 as ok from generate_series(1, 100000) i";
const INSERT_SQL = "insert into bench_items values ($1, $2, $3, $4)";

async function best(name, body) {
  let fastest = Infinity;
  for (let k = 0; k < 5; k++) {
    const t = performance.now();
    await body();
    fastest = Math.min(fastest, performance.now() - t);
  }
  console.log(`${name} ${fastest.toFixed(1)}`);
}

const db = new pg.Client({ connectionString: process.env.PG_URL });
await db.connect();
await db.query("drop table if exists bench_items");
await db.query("create table bench_items (id int, name text, price float8, ok bool)");

await best("point", async () => {
  for (let i = 0; i < 20000; i++) {
    const r = await db.query({ name: "point", text: "select $1::int + 1 as n", values: [i] });
    if (r.rows[0].n !== i + 1) throw new Error("wrong answer");
  }
});

// rows as they arrive (row events), by position
await best("rows", async () => {
  for (let k = 0; k < 10; k++) {
    let sum = 0;
    await new Promise((resolve, reject) => {
      const q = new pg.Query({ name: "rows", text: ROWS_SQL, rowMode: "array" });
      q.on("row", (r) => {
        sum += r[0];
      });
      q.on("end", resolve);
      q.on("error", reject);
      db.query(q);
    });
    if (sum !== 5000050000) throw new Error("wrong sum");
  }
});

// all rows first, by position
await best("rows-all", async () => {
  for (let k = 0; k < 10; k++) {
    const r = await db.query({ name: "rows", text: ROWS_SQL, rowMode: "array" });
    let sum = 0;
    for (const row of r.rows) {
      sum += row[0];
    }
    if (sum !== 5000050000) throw new Error("wrong sum");
  }
});

// all rows first, by column name
await best("rows-named", async () => {
  for (let k = 0; k < 10; k++) {
    const r = await db.query({ name: "rows-named", text: ROWS_SQL });
    let sum = 0;
    for (const row of r.rows) {
      sum += row.id;
    }
    if (sum !== 5000050000) throw new Error("wrong sum");
  }
});

await best("insert", async () => {
  await db.query("truncate bench_items");
  await db.query("begin");
  for (let i = 0; i < 10000; i++) {
    await db.query({ name: "ins", text: INSERT_SQL, values: [i, `item ${i}`, i * 1.5, i % 2 === 0] });
  }
  await db.query("commit");
});

// 1,000 queries at once: node-postgres queues them and sends each after the last
await best("pipeline", async () => {
  await db.query("truncate bench_items");
  for (let b = 0; b < 10; b++) {
    const all = [];
    for (let j = 0; j < 1000; j++) {
      const i = b * 1000 + j;
      all.push(db.query({ name: "ins", text: INSERT_SQL, values: [i, `item ${i}`, i * 1.5, i % 2 === 0] }));
    }
    await Promise.all(all);
  }
});

await best("copy", async () => {
  await db.query("truncate bench_items");
  const stream = db.query(copyFrom("copy bench_items (id, name, price, ok) from stdin"));
  const done = new Promise((resolve, reject) => {
    stream.on("finish", resolve);
    stream.on("error", reject);
  });
  let chunk = [];
  for (let i = 0; i < 200000; i++) {
    chunk.push(`${i}\titem ${i}\t${i * 1.5}\t${i % 2 === 0 ? "t" : "f"}\n`);
    if (chunk.length === 2000) {
      if (!stream.write(chunk.join(""))) await new Promise((r) => stream.once("drain", r));
      chunk = [];
    }
  }
  stream.end(chunk.join(""));
  await done;
});

await db.query("drop table bench_items");
await db.end();
