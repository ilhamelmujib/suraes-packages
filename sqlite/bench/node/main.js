// The workloads of ../RESULTS.md with better-sqlite3. One process runs them all and prints
// "name ms checksum".
const Database = require('better-sqlite3');
const fs = require('fs');
const { Worker, isMainThread, parentPort, workerData } = require('worker_threads');

const ROWS = 1000000, POINTS = 100000, INSERTS = 100000, OPENS = 2000, TASKS = 8, PER_TASK = 25000;
const FILL = "with recursive c(i) as (select 1 union all select i+1 from c where i < 1000000) " +
  "insert into t select i, (i*7)%1000, i*0.5, 'row-'||i from c";
const SCHEMA = '(id integer primary key, n integer not null, x real not null, s text not null)';
const PATH = '/tmp/sqlite-bench-node.db';

function byteLen(s) { return Buffer.byteLength(s); }
function report(name, t0, check) {
  console.log(`${name} ${(Number(process.hrtime.bigint() - t0) / 1e6).toFixed(1)} ${check}`);
}
const now = () => process.hrtime.bigint();

if (!isMainThread) {
  const c = new Database(workerData.path, { readonly: true });
  const st = c.prepare('select n, x, s from t where id = ?');
  let sum = 0;
  for (let i = 0; i < PER_TASK; i++) {
    const r = st.get((i * 7919) % ROWS + 1);
    sum += r.n + byteLen(r.s);
  }
  c.close();
  parentPort.postMessage(sum);
} else {
  (async () => {
    const db = new Database(':memory:');
    console.log(`# sqlite ${db.prepare('select sqlite_version() v').get().v} via better-sqlite3`);
    db.exec(`create table t ${SCHEMA}`);
    db.exec(FILL);

    // point
    let t0 = now(), sum = 0;
    const pt = db.prepare('select n, x, s from t where id = ?');
    for (let i = 0; i < POINTS; i++) {
      const r = pt.get((i * 7919) % ROWS + 1);
      sum += r.n + Math.trunc(r.x) + byteLen(r.s);
    }
    report('point', t0, sum);

    // insert
    db.exec(`create table u ${SCHEMA}`);
    t0 = now();
    const ins = db.prepare('insert into u (id, n, x, s) values (?, ?, ?, ?)');
    db.transaction(() => {
      for (let i = 0; i < INSERTS; i++) ins.run(i + 1, i % 1000, i * 0.5, `row-${i}`);
    })();
    report('insert', t0, INSERTS);

    // scan
    t0 = now(); sum = 0;
    for (const r of db.prepare('select id, n, x, s from t').iterate()) {
      sum += r.id + r.n + Math.trunc(r.x) + byteLen(r.s);
    }
    report('scan', t0, sum);

    // structs
    t0 = now();
    let recs = db.prepare('select id, n, x, s from t').all();
    sum = 0;
    for (const r of recs) sum += r.id + r.n + Math.trunc(r.x) + byteLen(r.s);
    recs = null;
    report('structs', t0, sum);

    // aggregate
    t0 = now(); sum = 0;
    for (const r of db.prepare('select n, count(*) c, sum(x) s, avg(id) a from t group by n order by n').iterate()) {
      sum += r.n + r.c + Math.trunc(r.s);
    }
    report('aggregate', t0, sum);
    db.close();

    // open
    for (const f of [PATH, PATH + '-wal', PATH + '-shm']) { try { fs.unlinkSync(f); } catch (e) {} }
    const f = new Database(PATH);
    f.exec(`create table t ${SCHEMA}`);
    f.exec(FILL);
    f.close();
    t0 = now(); sum = 0;
    for (let i = 0; i < OPENS; i++) {
      const c = new Database(PATH, { readonly: true });
      sum += c.prepare('select n from t where id = 500').get().n;
      c.close();
    }
    report('open', t0, sum);

    // concurrent: a worker thread (and connection) for each task
    const w = new Database(PATH);
    w.pragma('journal_mode = wal');
    w.close();
    t0 = now();
    const results = await Promise.all(Array.from({ length: TASKS }, () => new Promise((resolve, reject) => {
      const wk = new Worker(__filename, { workerData: { path: PATH } });
      wk.once('message', resolve);
      wk.once('error', reject);
    })));
    report('concurrent', t0, results.reduce((a, b) => a + b, 0));
    for (const f of [PATH, PATH + '-wal', PATH + '-shm']) { try { fs.unlinkSync(f); } catch (e) {} }
  })();
}
