// ioredis on the workloads of bench/README.md.
const Redis = require("ioredis");

async function best(name, body) {
  let fastest = Infinity;
  for (let r = 0; r < 5; r++) {
    const t = process.hrtime.bigint();
    await body();
    fastest = Math.min(fastest, Number(process.hrtime.bigint() - t) / 1e6);
  }
  console.log(`${name} ${fastest.toFixed(1)}`);
}

(async () => {
  const [host, port] = (process.env.REDIS_ADDR || "127.0.0.1:6379").split(":");
  const db = new Redis({ host, port: Number(port), enableAutoPipelining: false });
  await db.flushdb();
  const value = "0123456789abcdef";
  const v32 = value + value;
  const keys = [];
  const pairs = [];
  for (let i = 0; i < 1000; i++) { keys.push(`m${i}`); pairs.push(`m${i}`, v32); }
  await db.mset(...pairs);
  await db.set("big", Buffer.alloc(1048576, "x"));
  const h = {};
  for (let i = 0; i < 100; i++) h[`f${i}`] = `value ${i}`;
  await db.hset("h", h);
  const l = [];
  for (let i = 0; i < 1000; i++) l.push(`item ${i}`);
  await db.rpush("l", ...l);

  await best("set", async () => { for (let i = 0; i < 20000; i++) await db.set(`k${i % 100}`, value); });
  await best("get", async () => { for (let i = 0; i < 20000; i++) if ((await db.get(`k${i % 100}`)) === null) throw 1; });
  await best("mget", async () => { for (let i = 0; i < 200; i++) if ((await db.mget(keys)).length !== 1000) throw 1; });
  await best("pipeline", async () => {
    for (let r = 0; r < 10; r++) {
      const p = db.pipeline();
      for (let i = 0; i < 10000; i++) p.incr("counter");
      if ((await p.exec()).length !== 10000) throw 1;
    }
  });
  await best("big", async () => { for (let i = 0; i < 200; i++) if ((await db.getBuffer("big")).length !== 1048576) throw 1; });
  await best("hgetall", async () => { for (let i = 0; i < 2000; i++) if (Object.keys(await db.hgetall("h")).length !== 100) throw 1; });
  await best("lrange", async () => { for (let i = 0; i < 1000; i++) if ((await db.lrange("l", 0, -1)).length !== 1000) throw 1; });
  db.disconnect();
})();
