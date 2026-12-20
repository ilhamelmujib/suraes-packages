// anthropic-sdk-typescript (@anthropic-ai/sdk) on the workloads of bench/README.md: `node main.mjs <workload>`.
import Anthropic from "@anthropic-ai/sdk";

const BASE = process.env.BENCH_URL ?? "http://127.0.0.1:8080";
const c = new Anthropic({ baseURL: BASE, apiKey: "sk-ant-bench", maxRetries: 0 });
const now = () => Number(process.hrtime.bigint()) / 1e9;
const params = (model) => ({ model, max_tokens: 1024, system: "You are a benchmark.", messages: [{ role: "user", content: "Say hello." }] });
const text = (m) => m.content.filter((b) => b.type === "text").map((b) => b.text).join("");

function emit(name, ops, secs, lat, check) {
  lat.sort((a, b) => a - b);
  const p50 = lat.length ? lat[Math.floor(lat.length / 2)] : 0;
  const p99 = lat.length ? lat[Math.min(lat.length - 1, Math.floor((lat.length * 99) / 100))] : 0;
  console.log(`${name}\t${ops}\t${secs.toFixed(6)}\t${(p50 * 1e6).toFixed(0)}\t${(p99 * 1e6).toFixed(0)}\t${check}`);
}

async function messages(tasks, each) {
  const t0 = now();
  const worker = async () => {
    const mine = [];
    for (let i = 0; i < each; i++) {
      const a = now();
      if (!text(await c.messages.create(params("bench")))) throw new Error("empty");
      mine.push(now() - a);
    }
    return mine;
  };
  const all = await Promise.all(Array.from({ length: tasks }, worker));
  emit(`msg${tasks}`, tasks * each, now() - t0, all.flat(), 0);
}

const isText = (ev) => ev.type === "content_block_delta" && ev.delta.type === "text_delta";
const what = process.argv[2] ?? "startup";
if (what === "startup") {
  const t0 = now();
  const m = await c.messages.create(params("bench"));
  emit("startup", 1, now() - t0, [], text(m).length);
} else if (what === "msg1") await messages(1, 2000);
else if (what === "msg64") await messages(64, 125);
else if (what === "stream") {
  const t0 = now();
  let events = 0, size = 0;
  for await (const ev of await c.messages.create({ ...params("stream-100000"), stream: true })) {
    if (isText(ev)) { events++; size += ev.delta.text.length; }
  }
  emit("stream", events, now() - t0, [], size);
} else if (what === "ttft") {
  const lat = [];
  const t0 = now();
  for (let i = 0; i < 300; i++) {
    const a = now();
    let first = true;
    for await (const ev of await c.messages.create({ ...params("bench"), stream: true })) {
      if (first && isText(ev)) { lat.push(now() - a); first = false; }
    }
  }
  emit("ttft", 300, now() - t0, lat, 0);
} else if (what === "tool") {
  const t0 = now();
  const m = await c.messages.stream(params("tool-100000")).finalMessage();
  let size = 0;
  for (const b of m.content) if (b.type === "tool_use") size = b.input.text.length + 12;
  emit("tool", 100002, now() - t0, [], size);
} else if (what === "batch") {
  const t0 = now();
  const b = await c.messages.batches.retrieve("msgbatch_50000");
  let n = 0, size = 0;
  for await (const r of await c.messages.batches.results(b.id)) {
    if (r.result.type === "succeeded") { n++; size += text(r.result.message).length; }
  }
  emit("batch", n, now() - t0, [], size);
} else throw new Error("unknown workload " + what);
