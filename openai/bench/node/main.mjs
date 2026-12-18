// openai-node on the workloads of bench/README.md: `node main.mjs <workload>`.
import OpenAI from "openai";

const BASE = process.env.BENCH_URL ?? "http://127.0.0.1:8080/v1";
const MSGS = [{ role: "system", content: "You are a benchmark." }, { role: "user", content: "Say hello." }];
const c = new OpenAI({ baseURL: BASE, apiKey: "sk-bench", maxRetries: 0 });
const now = () => Number(process.hrtime.bigint()) / 1e9;

function emit(name, ops, secs, lat, check) {
  lat.sort((a, b) => a - b);
  const p50 = lat.length ? lat[Math.floor(lat.length / 2)] : 0;
  const p99 = lat.length ? lat[Math.min(lat.length - 1, Math.floor((lat.length * 99) / 100))] : 0;
  console.log(`${name}\t${ops}\t${secs.toFixed(6)}\t${(p50 * 1e6).toFixed(0)}\t${(p99 * 1e6).toFixed(0)}\t${check}`);
}

const one = (model = "bench") => c.chat.completions.create({ model, messages: MSGS, temperature: 0.7, max_tokens: 64 });

async function chat(tasks, each) {
  const t0 = now();
  const worker = async () => {
    const mine = [];
    for (let i = 0; i < each; i++) {
      const a = now();
      const r = await one();
      if (!r.choices[0].message.content) throw new Error("empty");
      mine.push(now() - a);
    }
    return mine;
  };
  const all = await Promise.all(Array.from({ length: tasks }, worker));
  emit(`chat${tasks}`, tasks * each, now() - t0, all.flat(), 0);
}

const what = process.argv[2] ?? "startup";
if (what === "startup") {
  const t0 = now();
  const r = await one();
  emit("startup", 1, now() - t0, [], r.choices[0].message.content.length);
} else if (what === "chat1") await chat(1, 2000);
else if (what === "chat64") await chat(64, 125);
else if (what === "stream") {
  const t0 = now();
  let events = 0, size = 0;
  const s = await c.chat.completions.create({ model: "stream-100000", messages: MSGS, temperature: 0.7, max_tokens: 64, stream: true });
  for await (const ch of s) {
    for (const choice of ch.choices) {
      const t = choice.delta.content;
      if (t) { size += t.length; events++; }
    }
  }
  emit("stream", events, now() - t0, [], size);
} else if (what === "ttft") {
  const lat = [];
  let size = 0;
  const t0 = now();
  for (let i = 0; i < 300; i++) {
    const a = now();
    let first = true;
    const s = await c.chat.completions.create({ model: "stream-20", messages: MSGS, temperature: 0.7, max_tokens: 64, stream: true });
    for await (const ch of s) {
      for (const choice of ch.choices) {
        const t = choice.delta.content;
        if (t) {
          if (first) { lat.push(now() - a); first = false; }
          size += t.length;
        }
      }
    }
  }
  emit("ttft", 300, now() - t0, lat, size);
} else if (what === "embedf" || what === "embedb") {
  // for embedb the SDK is left to choose: it asks for base64 itself and decodes it
  const t0 = now();
  let s = 0;
  for (let i = 0; i < 3; i++) {
    const r = await c.embeddings.create({ model: "embed-2048-1536", input: ["hello"], ...(what === "embedb" ? {} : { encoding_format: "float" }) });
    for (const e of r.data) s += e.embedding[0] + e.embedding[e.embedding.length - 1];
  }
  emit(what, 3, now() - t0, [], Math.trunc(s * 1e6));
} else throw new Error("unknown workload " + what);
