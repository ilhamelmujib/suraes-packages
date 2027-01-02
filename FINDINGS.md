# Findings: where each package wins

One entry for every package, new ones too: where it is ahead, how that was measured, and where it is still behind.
Keep it current: a change that moves a number, a new package and a release each update their entry in the same commit.

- Numbers come from the package's `bench/` unless an entry says otherwise. A figure without a measurement does not belong here.
- "Official" is a run of `bench/run.py` on a quiet machine, written to `bench/RESULTS.md`. Cycle counts from a busy machine are marked.
- A package without a benchmark says what it does that others leave to the program; that is a design claim from its README, not a speed claim.

## Measured against others

### amqp

- **Ahead:** Highest throughput in all eight publish, confirm and consume rows (publish 16 B: 255k messages/s, amqplib 203k) and the lowest RPC latency (p50 262 µs, amqprs 265: a tie).
- **Behind:** Consume uses more CPU per message than amqprs (2.99 against 2.12 µs): allocating, counting and freeing a `Delivery` for each message.
- **Measured:** 2026-12-19, RabbitMQ 4.4, five other clients.

### anthropic

- **Ahead:** Against the Rust crate, cycles: batch lines 0.91, long streams 0.60, tool input 0.57, one request at a time 0.67, 64 at a time 0.50. Time to the first text (35 µs against 52), start (3.1 ms), and the least memory.
- **Behind:** No row of the last run.
- **Measured:** Suraes 0.6.0, mock server; the rows against Rust again on 2026-12-29, cycles on a busy machine.

### cache

- **Ahead:** Reads of numbers take no lock: 8 tasks read in 0.06 to 0.08 of the time of quick_cache (Rust) and 0.25 of otter's (Go), and with a quarter of writes in 0.5 and 0.6. One task: level with quick_cache or up to 10% ahead in reads, writes and both replays. 1,000,000 entries in 58 MB (quick_cache 61, otter 138); hit ratio level with quick_cache.
- **Behind:** Keys or values that are not numbers are read behind the lock of their shard: there otter is ahead when many tasks read the same keys.
- **Measured:** 2026-12-29, the bench's own clock, least of 5 to 8 alternating runs on a busy machine; memory and hit ratio from the official run of 0.1.1.

### clickhouse

- **Ahead:** Inserts with LZ4: 0.6 to 0.8 of ch-go's cycles. Ping, plain `UInt64` scans and mixed scans with LZ4 (0.099 s, ch-go 0.132); least memory on every scan.
- **Behind:** `SELECT 1`: klickhouse by 6%.
- **Measured:** ClickHouse 26.12, medians of 5; inserts with LZ4 again on 2026-12-29, on a busy machine.

### grpc

- **Ahead:** Unary client (134,891 calls/s, grpc-go 126,976, tonic 42,417) and client streams (2.18M messages/s, grpc-go 1.32M); a server with the least CPU per call and a third of the memory. Server streams: 2,000,000 messages in 0.51 s with 0.28 s of CPU, tonic 0.55 and 0.32: messages that wait share one DATA frame.
- **Behind:** A server on one CPU ties tonic in calls per second.
- **Measured:** ghz and own clients, a loaded machine; server streams again on 2026-12-29, least of 4 alternating runs on a busy machine.

### hf

- **Ahead:** Start (3 ms), cached lookups (2 µs, Rust 10, Python 40), 61 small files (14 ms, Rust 31), and it checks the SHA-256 of what it downloads.
- **Behind:** One 300 MB file: with that check on 1.8 times the cycles of the Rust crate, which does not check (0.9 with the check off).
- **Measured:** a Hub on the loopback; the 300 MB file again on 2026-12-29, on a busy machine.

### image

- **Ahead:** Fastest in all 15 time rows, from 1.07 times (JPEG 4:4:4) to 5 times and more (JPEG encoding); JPEG pixels are libjpeg-turbo's bit for bit.
- **Behind:** Peak memory: image-rs and zune use a third to two thirds as much on most rows.
- **Measured:** Apple M5, 3 runs, six other libraries.

### jobs

- **Ahead:** Every throughput and latency row: 3,863 single inserts/s (River 1,283), a waiting job starts after 694 µs (River 2,188), 188,178 batch inserts/s.
- **Behind:** Memory while working (22 MB, apalis 11), and CPU per job of batch inserts (1.1 µs, apalis 0.5).
- **Measured:** PostgreSQL 18, against River (Go) and apalis (Rust).

### jwt

- **Ahead:** ES256 verify in half the cycles of Rust and Go, ES256 sign 1.4 times ahead of Rust, HS256 sign 1.2 times.
- **Behind:** HS256 verify, RS256 and key sets are level with Rust (a key set of 6 keys: 13,700 cycles, Rust 13,800 without checking the EC points, which this package does; with the compiler after 2026-12-29); RS256 signing is behind OpenSSL (Node, Python).
- **Measured:** 2026-12-29, least cycles of 2 to 3 alternating runs on a loaded machine; not the official run.

### kafka

- **Ahead:** Every row. Small messages out (7.07M records/s, franz-go 6.79M, librdkafka 3.48M) in 6 MB of memory (franz-go 52), and the lowest latency (p50 183 µs, p99 246). Reading 2 million small records: 53 ms, franz-go 98, with a third of its CPU. 1 KiB records with the compiler after 2026-12-29 (CRC-32C by the processor, three parts at once): reading 300,000 in 102 ms (franz-go 118), writing them in 82 to 85 (franz-go 87 to 88), with 0.6 of its CPU.
- **Behind:** Nothing in those runs. With an older compiler the checksums come from tables and reading 1 KiB records takes 1.7 times as long as with franz-go. The rows of 2026-12-29 have not been run against Apache Kafka.
- **Measured:** Kafka 3.9, medians of 5; consuming and 1 KiB again on 2026-12-29 against franz-go's in-memory broker (kfake), medians of 7 to 11 alternating runs on a busy machine.

### markdown

- **Ahead:** Ahead of comrak and goldmark in every row of the official run, with the same bytes as comrak (GitHub's renderer). Against pulldown-cmark (Rust), the fastest one we know: 0.97 of its cycles on small documents, 0.89 on long ones and 0.81 on a page full of inline marks. The stacks of emphasis and links live in the text nodes themselves, so a document costs no lists of its own for them.
- **Behind:** Nothing we have measured. The rows against pulldown-cmark need the compiler of 2026-12-29 or later (with an older one small documents take about 1.2 times its cycles), and have not been run officially.
- **Measured:** official run; pulldown-cmark on 2026-12-29, least cycles of alternating runs on a busy machine.

### mcp

- **Ahead:** Every rate in both protocol versions: 132,818 calls/s piped over stdio (TypeScript 73,319), 96,277 over HTTP with 16 connections (Rust 62,687); starts in 2 ms.
- **Behind:** Nothing in that run; memory of the older protocol ties Rust.
- **Measured:** 2026-12-18, medians of 5, official SDKs of four languages.

### mongodb

- **Ahead:** Inserts, single reads, and rows into flat structs (6.0 ms for 10,000, Rust 8.4) or documents; BSON encoding and decoding of documents.
- **Behind:** Login lost officially for 15 ms of SCRAM hashing; that hashing takes 1.6 ms now, as in OpenSSL, but the row has not been run again. Nested structs lost officially; since 2026-12-26 they are ahead of Rust on a loaded machine (14.6 ms against 16.9).
- **Measured:** MongoDB 7.0, medians of 3.

### mqtt

- **Ahead:** Publishing at every QoS: 2.44M messages/s at QoS 0 (mqtt.js 1.05M, rumqttc 0.80M), 1.69M at QoS 1 (rumqttc 0.63M), with a small part of the CPU. A whole program that connects, publishes at QoS 1 and closes: 1.96 ms, rumqttc 2.76 (with the compiler after 2026-12-29).
- **Behind:** Publish and receive at QoS 1: rumqttc is 2 to 5% ahead (up to 12% with mosquitto). The broker is at 100% of a core there, so the row says what each client costs the broker, not the client: ours uses less CPU itself at 16 bytes.
- **Measured:** rumqttd 0.20, medians of 3; startup again on 2026-12-29, medians of 100 alternating runs on a busy machine.

### mysql

- **Ahead:** First or level in every Linux row: 20,000 point queries in 344 ms (C 626), 10,000 pipelined inserts in 75 ms (C 343), a shared pool in 250 ms (Go 292).
- **Behind:** On macOS the large reads and `LOAD DATA` are ties, where the server is the cost.
- **Measured:** MySQL 8.0 on Linux, medians of 3 rounds.

### nats

- **Ahead:** 1 KB publishing (5.83M/s, nats.go 4.87M), publish and receive, and requests (p50 57 µs, async-nats 65); CPU per message the least or level. A whole program that connects, flushes and closes: 2.2 ms, nats.go 3.9, async-nats 4.2 (with the compiler after 2026-12-29).
- **Behind:** Small publishing ties nats.go, and so does the first connection (about 0.5 ms both).
- **Measured:** nats-server 2.15, medians of 5; startup again on 2026-12-29, medians of 80 alternating runs on a busy machine.

### oauth

- **Ahead:** Checking ID tokens: RS256 46,503/s (go-oidc 35,193, Rust 11,096), ES256 53,503/s (go-oidc 25,600).
- **Behind:** No row lost.
- **Measured:** Apple M5, best of 3.

### openai

- **Ahead:** Embeddings as text of numbers are level with async-openai (856 and 877 million cycles), as base64 0.7 of its cycles, 64 requests at a time 0.7. Streams (796,465 tokens/s, async-openai 663,266), time to the first token (38 µs, 53), least memory.
- **Behind:** No row of the last run.
- **Measured:** mock server on the loopback; embeddings and 64 requests at a time again on 2026-12-29, on a busy machine.

### otel

- **Ahead:** A counter that 8 threads add to at once takes 0.2 of Rust's cycles (each lane has cells of its own), counters on one thread 0.5 to 0.65, a histogram 0.63, a span that is not sampled 0.39, exporting a batch 0.73. Sampled spans on one thread: about 1,650 cycles for each span that is exported, Rust about 2,000. Memory of an export: 108 MB, Rust 194.
- **Behind:** The sampled-span row looks 2.3 times dearer than Rust's as a whole, because Rust's processor drops 128,406 of the 200,000 spans when its queue is full and this one drops 269: compare per exported span.
- **Measured:** OpenTelemetry Go 1.48 and Rust 0.33, medians of 5; against Rust again on 2026-12-29 with the compiler of that day, cycles on a busy machine.

### pgvector

- **Ahead:** Encoding a vector takes a quarter of the cycles of Rust and Go, decoding three quarters of Rust's. COPY, reads and nearest-neighbour searches were ahead in the official run too.
- **Behind:** Single inserts tie; 16 tasks inserting are 7% behind Rust.
- **Measured:** 2026-12-29, least cycles of 3 alternating runs.

### postgres

- **Ahead:** First in all seven rows: 20,000 point queries in 334 ms (psycopg 643, libpq 654), 1,000-insert pipelines, 200,000 rows by COPY in 28.7 ms.
- **Behind:** On macOS pgx or tokio-postgres were 2 to 5% ahead in single runs of the large reads.
- **Measured:** PostgreSQL 17 on Linux, medians of 3 rounds.

### redis

- **Ahead:** First in all seven rows: 20,000 GETs in 271 ms (hiredis 454), pipelines in 17.9 ms (go-redis 25.4), hashes and lists into maps and lists.
- **Behind:** No row lost on Linux.
- **Measured:** Redis 7.0 on Linux, best of 5.

### s3

- **Ahead:** Small objects (32,897 GETs/s with 32 tasks, Rust 18,866), multipart upload (2,261 MB/s, Rust 2,150), start, and CPU per operation. Downloading 100 MB to a file, until the file is closed: 21.7 ms in 6 MB of memory, the Rust SDK 27.0 ms in 202 MB, with a fifth of its cycles.
- **Behind:** Nothing, once the Rust program waits for its file as the others do. The official run has Rust ahead there (5,494 MB/s against 2,499), but that program stopped the clock before its last write and the closing of the file (about 7 ms of 20).
- **Measured:** one machine, best of the runs; the download again on 2026-12-29, medians of 40 alternating runs against a small S3 server in memory, on a busy machine.

### smtp

- **Ahead:** 2 times the messages per second of the next client on one connection and in a pool (62,783/s, lettre 31,336).
- **Behind:** Building rich messages lost to lettre officially (0.66 times); level or ahead since 2026-12-25, not measured officially. The first message ties lettre at 0.37 ms, and the whole program is ahead (1.98 ms, 2.25; with the compiler after 2026-12-29).
- **Measured:** own sink, medians of 3; startup again on 2026-12-29, medians of 60 alternating runs on a busy machine.

### sqlite

- **Ahead:** First or level against every binding that is not raw C: scan 49 ms (rusqlite 87), structs 79 (rusqlite 141), eight readers at once 250.
- **Behind:** The raw C interface is 5 to 20% ahead. The win with eight readers comes from mapping the file by default: C with the same setting is as fast.
- **Measured:** SQLite 3.55, medians of 7.

### templates

- **Ahead:** Ahead of sailfish, the fastest Rust engine, on all three pages: 0.85 of its cycles on a table of numbers, 0.69 on a small page, 0.58 on escaping (with the compiler after 2b6ed9b9). Far ahead of templ and html/template (Go) in the official run.
- **Behind:** The official run is older than this work.
- **Measured:** 2026-12-29, least cycles of 30 alternating runs, busy machine.

### ui

- **Ahead:** Draws all of itself in Suraes, so an app looks the same everywhere; frame times are kept in `bench/`.
- **Behind:** A comparison with Flutter, Compose and React Native has not been made.
- **Measured:** own frame times, no comparison with another toolkit yet.

### web

- **Ahead:** Requests per second level with actix-web and axum (first on JSON and on parameters), the lowest average latency of the Rust and Go servers on JSON at 128 connections; a 0.45 MB program.
- **Behind:** p99 is 0.04 to 0.3 ms behind the Rust servers, and a request costs 10 to 25% more CPU than actix-web.
- **Measured:** wrk, medians of 3.

### zstd

- **Ahead:** Decompressing is ahead of libzstd on every file (0.88 to 0.99 of its cycles) and on small messages (0.97), and ahead of klauspost/compress (Go) on every file. Compressing at level 1 is level with libzstd (0.91 to 1.04) and takes 0.55 to 0.9 of Go's time; small messages 0.93. Far ahead of ruzstd, the other one without C. The frames are the size of libzstd's within 1.3%.
- **Behind:** Level 3 on files takes 1.05 to 1.12 times libzstd's cycles (Go is ahead there on numbers only, by 1.16). Go reads its own small frames faster, which are 11% larger. The official run is older than this work.
- **Measured:** busy machine, least cycles of alternating runs, 2026-12-29, with the compiler of that day.

## No comparison yet

| Package | What it does better, by design |
|---|---|
| access | Who may do what in one place: asked by the server, sent to the app for its buttons, and written as the `where` of a query, so all three agree. 3,000 random sets of rules gave the same rows in SQLite as in the program. What a person lacks is never the same as what a thing lacks: somebody without a team does not get everything without one. In a copy of helpdesk it took over the checks of four use cases, and its 23 tests passed. |
| agent | An assistant with your functions that asks a person before those that matter, and whose state is plain JSON: it was put away while it waited, and gone on with, in tests and in a copy of helpdesk over its own MCP server. After a stop in the middle of a payment it asks and does not pay twice. With a real Qwen3 1.7B it asked before paying back and took a no with its reason. It needed `step` in `llm`: one question at a time, for all four makers. |
| api | A typed client for a JSON API, one line for each thing the server does. Requests that find their token expired wait for one renewal and go out again, never in the name of somebody else who signed in meanwhile. The client of `examples/voice-feed` went from 151 lines to 60 with it. Not yet tried against a server on the internet. |
| audit | Who changed what, in the transaction of the change: without it there is no line, and with it there always is. Only the fields that differ are kept, and named ones without their value. Each line has a seal over the one before, so a changed, removed or added line is found, also by somebody with all rights on the database but without the key; only the newest lines need a mark kept elsewhere. Eight connections wrote 800 lines, each in its own transaction, in 0.2 s in two books, and the check found no fault. In a copy of helpdesk it ran under the row rules of its tenants. |
| auth | Signing in with a password and a second step: passwords stored with Argon2id, the six digits of authenticator apps, and codes on paper for when the phone is gone. No service, no C library, no other package. |
| azblob | A file that is sent again sends only what is not there yet: Azure Blob Storage with your own structs, large files that go on after a break, and writes of which no answer can get lost unnoticed. |
| barcode | Codes made and read by one package without a C library: 279 of 298 photos of the zxing-cpp tests are read right (zxing-cpp: 294), and 25 more that it cannot read; it gave three wrong numbers, this package none. Fitting the lens to the fixed dots reads crumpled codes. Behind zxing-cpp: about five times its processor time, and no Data Matrix, Aztec or PDF417. |
| bigquery | A lost answer never loads or changes anything twice: Google BigQuery with your own structs for rows, a limit on what a query may cost, and structs loaded into tables as Parquet, which BigQuery takes for free. |
| blur | A picture as 28 to 34 letters, shown blurred until the real one is there. On 300 pictures it writes the same text as the program of ThumbHash but for one letter of one, and gives the same pixels; BlurHash is the same for all without wholly clear places. 12 megapixels take about 4 ms and showing it 0.2 ms on an Apple laptop. |
| calendar | Repeating events that stay at their hour when the clocks change, and calendar files both ways. The same times as dateutil for 1,500 random rules; one week of a daily event from 1990 in 15 µs, where recurring-ical-events takes 10,346 µs (one laptop, not idle; no `bench/` yet). Behind: tasks are not read, no CalDAV. |
| cassandra | A client for Apache Cassandra and ScyllaDB. Each statement goes straight to a node that holds the row, and rows come back as your structs. |
| cbor | CBOR both ways, with the fixed order that signatures need, read safely from anybody: the 81 examples of RFC 8949 give what they should and every beginning of them is refused. `passkeys` and `surrealdb` each had a reader; both are gone. Behind: an answer of SurrealDB of 1.1 MB is read in 8.0 ms, where its own reader took 5.9. |
| chart | Line, bar and part-of-a-whole charts as SVG or PNG on a server, without a browser or a screen; names and numbers find their own place. A chart of twelve bars takes about 0.13 ms as SVG and 0.1 s as PNG on an Apple laptop. Charts to touch are in ui. |
| chrome | Google Chrome, worked by your program: tests of a website, what stands on its pages as structs, pictures and PDFs. It does what Puppeteer and Playwright do, without Node. |
| cloudflare | Say how it should be, as often as you like: Cloudflare's DNS, cache, KV, D1, queues, Workers AI and Turnstile. What is so already is left alone, and a lost answer changes nothing twice. |
| config | The settings of a program from the environment into a struct: what is missing or wrong is named all at once, and no value of a secret is in a message. In `examples/helpdesk` a wrong number such as `DB_POOL=abc` stops the start; before, it quietly became the default. |
| consul | Services that find each other, also while Consul is away: HashiCorp Consul with a list of healthy instances in memory, programs that register again when the agent forgot them, your own structs under keys, and locks where Consul itself refuses the write of one who lost them. |
| countries | The countries of ISO 3166 with their names in 26 languages, each list in the order of its own alphabet, with currencies and calling codes. The first choice in a form comes from the languages of the browser, and a search takes names without their accents, in the language of the page or in English. The codes are the same as those in the table of the system, and every currency is one that `money` knows. |
| crop | A picture moved, zoomed, turned and mirrored under a frame, with fingers, mouse or keys; what is cut out is what was seen. What is kept is a few numbers that fit any size of the picture. Showing a 13-megapixel photo at a slant takes about 7 ms on an Apple laptop. Not yet tried on a phone. |
| diagram | Flow charts, sequence and class drawings out of text, in an app's own view or as SVG on a server, without a browser or a script. Of 1,368 drawings from Mermaid's documentation and tests it reads 1,356, half of them in less than 0.2 ms on an Apple laptop. It knows no other kinds of drawings yet. |
| diff | What changed between two texts, lists or values, patches that git reads, and two changed copies made into one. In 1,500 random cases `merge` found conflicts exactly where git does and was the same letter by letter elsewhere; of 200,000 random pairs none had a longer difference than need be. A file of 40,000 lines with 500 edits takes 15 ms, jsdiff 75 ms. `fields` tells what somebody changed in an order, for a history. |
| discord | Apps for Discord: slash commands, buttons, menus and forms, messages with embeds and files, and what happens on a server. It uses the package [websocket](websocket/). |
| discover | programs in the same network find each other in about 0.15 s, and what is not written in Suraes too: names, places and facts are the same as the `dns-sd` tool of macOS shows. iPhones need the system's way for it, which it uses. Not ready on Android, and not run on Linux, Windows or a phone |
| docker | Containers that are ready when you get them, and gone when you are done: a real database for a test, a tool that runs in its own box, images, logs and events. |
| docx | A colleague writes the letter in Word, your program fills it in: Word documents (`.docx`) out of templates, new ones out of code, and the text of any. A template that asks for something you did not give is an error that names every place, not a letter with a hole. No Word, no C library, no other package. |
| dynamodb | A client for Amazon DynamoDB: your structs are the items, and conditions, updates and transactions are written in Suraes, not in JSON. No AWS SDK, no other package. |
| editor | A text field for notes, posts and comments that looks as it will be read: headings, lists, tasks, quotes, code, pictures, links, names after `@`. Markdown signs become what they mean while they are typed. What it has no tool for (a table, HTML) is kept as it was: 153 READMEs read and written again gave the same page in all but 6 small things. A letter takes 0.8 ms in 1,000 paragraphs. |
| elasticsearch | A client for Elasticsearch and OpenSearch: your structs in, your structs back, and queries without writing JSON. No other package. |
| embed | Vectors for sentences, made in your own program: texts that mean the same lie close together, also when they are in different languages. For search by meaning, topics, duplicates and suggestions. No service is asked, and no text leaves the machine. |
| emoji | A picker of 1,600 emoji with a search in eleven languages, those used last, and the tone of the skin. The list is read in about 5 ms and searched in under 1 ms on an Apple laptop; the words add 0.4 MB to an app. Flags are not in it yet. Not yet tried on a phone. |
| epub | Books in EPUB: read them, show them in an app with pages, search and selection, in Arabic and Hebrew too, and make your own out of HTML. The 45 sample books of the format's makers read with 184 of 3.4 million words different from another reader; *Moby-Dick* opens in 0.07 s; books it makes pass the W3C's EPUBCheck. |
| etcd | A lock that a write can prove: etcd with your own structs under its keys, changes of which none is missed, and locks where etcd itself refuses the write of one who lost them. |
| evals | Tests for what a language model answers: checks in code or by a model, and a build that fails when a question that went well does not any more. The kept run has one question on a line, so a change is a readable Git diff. `examples/docs-qa` and `helpdesk` each had a runner of their own; both are gone. |
| fake | Fills a struct by the names of its fields, with nothing to describe first; name, e-mail and username in one struct are of one person, and `updatedAt` never lies before `createdAt`. 1,000 structs of four fields took 16 ms in a debug run. Addresses and phone numbers are only among those kept free, so a demo reaches no stranger. |
| feed | RSS, Atom, JSON Feed and podcasts as one struct, with the usual mistakes mended and dates read that keep to no standard. On eleven public feeds it gives the same key, title, link, date and text for 648 items as the reader of the `headlines` app, and the same 355 episodes as that of `podium`; JSON Feed neither could read. It is what `headlines` reads with since 2027-01-01, also the lists of feeds that other readers export (OPML, 0.1.1). |
| files | Files under a key in a folder, a bucket of S3 or memory, chosen by an address, with the same keys allowed in all three and links that end. A file is there as a whole or not at all. `examples/helpdesk` keeps its attachments with it, and 66 lines of its own went. |
| firestore | Cloud Firestore, the database of Firebase, for programs on a server: documents as your own structs, transactions that run again when others were faster, and changes as they happen. |
| flags | A part of a program that is on for some people first: by person, by group, or for a share of all. The answer is computed from the name and the person, so it is the same on each server and kept nowhere, and who had a thing keeps it when its share grows. The names are an enum, so a misspelt one does not compile, and a misspelt word in the file is refused in place of being on for everybody. A question took 0.4 µs. In a copy of helpdesk a change of the file turned the drafts on for one tenant while it ran. |
| form | A form as one value for a reducer or a signal: what is wrong shows from the first try on, it is sent once, and what the server says stands under its field. Tested without a screen. The sign-in of `examples/helpdesk-mobile` uses it in place of five signals; the file did not get shorter. |
| gcs | An upload goes on where it was, also after the program was killed: Google Cloud Storage with your own structs, files whose checksum is compared on both ways, and writes of which no answer can get lost unnoticed. |
| gemini | Google's Gemini models: questions with pictures and documents, conversations, answers as structs, your functions as tools, streams, pictures, speech and embeddings. It speaks the [Interactions API](https://ai.google.dev/gemini-api/docs/interactions-overview). |
| geo | Distances, directions, areas, inside or not, the nearest place on a route, and GeoJSON, across the 180th meridian too. Of 20,000 distances none was more than 0.1 mm from GeographicLib; areas within 0.0004% where Turf, on a ball, is up to 1% off. No joining or cutting of areas. |
| github | GitHub from a program: issues, pull requests, files, releases and workflows, as a person or as an app, and webhooks. It uses the package [jwt](jwt/). |
| gitlab | Several files in one commit, and nobody's change is lost: GitLab at gitlab.com or on a server of your own, with issues, merge requests, releases, pipelines and their logs, and webhooks whose signature is checked. |
| grafana | Dashboards and alerts as Suraes, which never write over what somebody changed by hand. Also data sources, queries into your own structs, and marks for releases. |
| grid | A table that people work in: thousands of rows of your own structs, columns they order, move, widen and pin, cells they change where they are with the reason below what cannot be, and cells copied to and from a spreadsheet. A frame while scrolling takes 0.9 ms with 100,000 rows and 3 ms with a million; ordering a million by a number takes 0.8 s. |
| health | Whether a server is alive and whether it can work, as two addresses, with checks that run at the same time and each have a limit; why something is away is in the log and not on the page. When the host asks it to end, it first says that it is not ready, then takes no new connection, and answers what is on its way. In a copy of helpdesk a request that came just after the signal was still answered, and the program ended with 0. |
| highlight | Colours code on a server, without a script for the reader: 32 languages as HTML, as pieces for a PDF, or in a page that is already there. Of the 728 blocks in the READMEs and docs of Suraes, `highlight.page(markdown.toHtml(text))` coloured 704 in 90 ms, the pages of `markdown` unchanged otherwise. Comments and strings were as in Pygments in 40 of 40 files each of Go, Java, Swift, C, JavaScript, TypeScript and CSS. |
| html | Any page of the web, read as a browser reads it: all 3,890 page tests of the browsers pass. CSS selectors as fast as a C library, Markdown for a language model a hundred times as fast as the usual tool, and a sanitizer that keeps the attacks of others' test suites out. One package, no C. |
| human | A puzzle that the browser of a visitor solves while filling in a form, checked on your own server, each once. Tried in Chromium: solved 0.65 s after the first letter on a busy laptop, a form sent at once waits for it, and one without a solution is turned away. The script tries 460,000 numbers in a second. Puzzles and solutions go both ways with ALTCHA's own library. It is a price and no lock. |
| ids | Short random ids, ids in the order of time, and numbers as short texts. It says how likely two of so many are the same, and how many letters are enough, where others leave that to a web page. Numbers are hidden as Sqids does it: 3,000 random cases gave the same texts as its own library in JavaScript. A random id took 1.9 µs, a hidden number 1.1 µs. |
| imap | Every new mail once, in order, also when the connection breaks: 150 of 150 with a server stopped four times. 1,480 mails read and taken apart in 110 to 176 ms, where Python's imaplib and email take 2,260 ms (one laptop, not idle; no `bench/` yet). Behind: one file cannot be read without the rest of its mail; no DKIM; not tried with Gmail or Outlook. |
| influxdb | A client for InfluxDB 3: measurements and events with their time, stored and asked for as structs of yours. |
| intake | Takes in CSV and Excel lists with other column names and other ways to write numbers and dates, into your own struct, with a fault for each cell; it finds out from the whole file whether 03/04 is in March or April, and says so when it cannot. 100,000 rows of CSV take 0.8 s on an Apple laptop. Not yet tried with files out of many programs. |
| jira | You read and write Markdown, and Jira gets its own documents: Jira Cloud, with search, a status by its name, your site's own fields by theirs, comments, links, files, and webhooks whose signature is checked. |
| keycloak | Who is this, and what may they do? Checks the tokens of Keycloak without asking it each time, signs people in and out, and keeps users, groups, roles and apps the way you say. It names the traps that Keycloak passes over in silence. |
| kubernetes | A roll-out that says why it does not get ready, and changes that are told once: what runs in a cluster as your own structs, manifests applied, logs, commands in a pod, and watching. |
| ldap | Signs people in with their office account. An empty password, a name with `*)(uid=*` in it and an unencrypted connection, which other clients leave to the program, are refused here. Groups in groups, the primary group and groups of more than 1,500 members of Active Directory come whole. The same 46,366 entries as ldapsearch on OpenLDAP and Samba; 1.0 billion instructions and 12 MB where go-ldap takes 7.8 and 66 (busy machine). Behind: no Kerberos, no following of changes, never tried with Microsoft's own server. |
| lease | One at a time, over all servers: a lock, a number of seats, or a leader, in [Redis](redis/), [PostgreSQL](postgres/) or memory. A holder that dies is followed by the next, and one that lost its lease knows it. |
| live | Live events for apps that keep a WebSocket open. The server tells a topic, and every socket that hears it gets the message, also those at your other servers when they share a [Redis](redis/). |
| llm | One way to ask OpenAI, Anthropic, Gemini, Ollama or a server with OpenAI's API, chosen by an address, and a fake for tests: conversations, streams, structs, functions of the program, vectors. `examples/docs-qa` and `helpdesk` each had a protocol with two implementations for it; both are gone, and any of the makers can be set there now. Tried against pretend servers of all four and with a real model of 2 billion numbers through `suraes serve`; never with a paid service. |
| local | Lists that are there when an app opens without a network, and an outbox: what could not be sent waits in SQLite, also when the app is closed, and goes later with the same key. `examples/voice-feed` keeps its feed with it in place of 65 lines of its own, and a like without a connection is now kept and sent later; before, it was taken back. |
| mail | Mails out of blocks: HTML for mail programs and the same words as plain text, seen in a browser while developing. A name or a subject from a stranger adds no reader, no header field and no tag. The reply mails of `examples/helpdesk` are made with it; before, they were plain text. |
| maps | A map drawn by the app itself: pins that join when they are close, routes, areas with holes, also across the 180th meridian, kept on the device for when there is no network. It brings no map: it shows pictures from a server you choose, or ones you draw. No vector tiles, and not yet tried on a phone or with a public server. |
| math | Formulas in LaTeX in an app's own view, without a script or a web page, and as SVG, MathML and text on a server. Of 2,447 formulas of papers that KaTeX 0.19.6 reads it reads 2,445, half of them within 0.4% of KaTeX's width, at about 0.1 ms each on an Apple laptop. It knows no `\newcommand` and no chemistry. |
| meilisearch | A client for Meilisearch: search that forgives typing mistakes and answers while people type, among things that are structs of yours. |
| merge | Documents that merge without a server, in the bytes of Yjs: 3,000 random histories written by either and read by the other gave the same document, so a server or an app in Suraes can share one with an editor in a browser. The 259,778 keystrokes of `automerge-perf` take 0.2 to 0.6 s, Yjs 1.3 to 2.5 s, on the same busy computer; the merging that jotter has of its own takes 5.5 s. No undo, and no moving in lists |
| money | Amounts that are exact and know their currency: two currencies cannot be added, and parts always add up to the whole, over 20,000 random splits. Written and read as people do in 105 languages and regions; what somebody typed that could be two numbers, such as 1.50 in Indonesian, is asked again and not guessed. The digits are those of ISO 4217, checked against the list in Node. In a copy of the expenses app it took the place of its own code, and the tests of the ledger passed. |
| neo4j | A client for Neo4j, and for Memgraph, which speaks the same protocol. Nodes come back as your structs, and a transaction is tried again when that is safe. |
| nodes | Boxes joined by lines in an app: moved, joined, zoomed, chosen and put in order by themselves, saved as plain data. 1,000 boxes in sight are painted in about 90 ms at 2400 × 1600 on an Apple laptop. It does not run a workflow, and boxes hold no fields. Not yet tried on a phone. |
| notify | One line, in the transaction of what happened, that goes into the app, by mail, as a push or any other way. Several become one mail, and what was seen in the app meanwhile is left out; loud ways wait for the end of a person's night; people choose per kind and way. A kind without a plan does not compile, and what must arrive cannot be turned off. In a copy of helpdesk two messages of customers became one mail to the agent, told from inside the tenant's own role. |
| notion | The pages of a Notion database as your own structs, and what is written in them as Markdown: read all of them, look for some, change those with a key, and hear when people change something. |
| ollama | A client for Ollama: language models on your own computer, without a key, and without your texts going anywhere. |
| once | A request that is sent twice does its work once, and both get the same answer; also of several at the same moment, and with the keys in memory, Redis or PostgreSQL. When a handler failed in the middle, it is not run again unless the program says that this does no harm. Work that is one transaction of PostgreSQL is exact over a crash as well, since the key is written with it. In a copy of payments-webhook it took the place of the hand-written check, and the same webhook twenty times at once was recorded once. |
| openapi | The description of an API out of its routes (OpenAPI 3.1), with a page to read and try them that loads nothing from elsewhere. A route takes and gives your structs, so the description cannot part from what the program does. `examples/helpdesk` describes its API with it. |
| parallel | One line for the work of a whole app that waits for others: so many at a time, the urgent one first, and the same work never twice, also when the one who began it is stopped. The standard library already does a list with a limit; this adds what it leaves out. Tried in podium, where a press on ten episodes no longer begins ten downloads. |
| parquet | Apache Parquet files as lists of your own structs. Write a table that Pandas, DuckDB, Spark and BigQuery read, or read theirs. Only the columns that your struct has are read from the file. |
| passkeys | Signing in without a password: a fingerprint, a face or a PIN on the person's own device. This is the server's part of passkeys (WebAuthn), with the few lines the page needs. |
| pdf | PDF documents: invoices, receipts, reports, tickets. You say what is in them, and the package lays it out on as many pages as it takes. No browser, no C library, no template language. |
| pdfview | A PDF shown in your app: turned, enlarged, searched, its words selected and copied, dark at night. Written in Suraes, with no C and no browser. A manual of 158 pages is read in 0.1 s where PDFKit takes 3.7 s; 232 broken files opened without a crash. |
| phone | Numbers of all countries, in the form that people type them. 101,110 numbers judged by the library of Google and by this one: the same answer for each, in whether it is one, its country, what it is for and how it looks; about 4 µs each. The shape while typing is the same as well for the five countries looked at |
| pptx | PowerPoint decks out of titles, lists, tables and pictures: you say what is on a slide and not where, and what is too long goes on on the next one. The text, notes and tables of any deck: of 150 decks of others none of the 23,322 words that python-pptx finds is missing. |
| pressure | Many people using a server at once, honest when the server falls behind: a round that has to wait counts its waiting. `examples/helpdesk` wrote about 200 lines for its own load test; the same with the package is a dozen. Against helpdesk it told that of 5,000 rounds a second asked for, 2,057 were done. From one computer it makes 28,000 requests a second where wrk makes 42,000. |
| pretend | An HTTP server for tests that answers as told, slowly, in pieces, half or not at all, and plays back a recording that never holds a header of a request. A real server, so the program under test runs as it is. 86 files in this repository open a server of their own; the tests of `examples/uptime` no longer do. |
| prometheus | The labels of a metric are a struct, so a wrong one does not compile: metrics for Prometheus, queries whose answers are structs too, and metrics of jobs that are over in a moment. |
| property | Finds and shrinks to the smallest case in 0.1 to 1.5 s: `[500, 1000]` for a sum below 1500, `Int.MIN` for `abs`, `78` for a loop without an end (7 s). 5,000 cases of three protobuf, html and vector properties each found no mistake; in packages not yet released it found four: capital letters (`Ǵ`, `Ἀ`) and digits (`½`) left in `slug`, and a double key that `cbor` wrote and refused to read. In `std.csv`, a first field that begins with U+FEFF does not come back. No shrinking on Windows and in the browser |
| protobuf | Passes 5,644 of the 5,645 tests of the official conformance suite 36.1 that apply (proto2, proto3 and edition 2023, bytes and JSON); the one left is an extension with a text that is not UTF-8. Messages can be read and turned into JSON without generated code. `grpc` and `prometheus` rest on it; its code reads and writes a 210-byte message as fast as the code of grpc 0.2 or a little faster. No text format |
| pubsub | A message is yours for as long as you work on it: Google Cloud Pub/Sub with your own structs, sending that groups by itself, order by key, and a stop that loses nothing. |
| pulsar | What a broken connection interrupts is neither lost nor done twice. A client for Apache Pulsar in its own binary protocol, without Java and without a C library. |
| push | Push notifications to phones, from a server. Apple's service (APNs) directly, and Firebase Cloud Messaging (FCM, the HTTP v1 API) for Android and, if you like, for iPhones too. One `Message` for both, many at once over one HTTP/2 connection, and errors that say what to do: delete the token, wait so many seconds, or look at the settings. |
| qdrant | A client for Qdrant, the vector database: search by meaning, by words, or by both at once, among things that are structs of yours. |
| rag | Answers from your own texts with their sources, and "not in here" as an answer: when nothing is near enough, and when the model reads the pieces and does not find it (a local model of 2B did so for 2 of 2 questions without an answer). The words of a text and of a question are taken the same way; in `examples/helpdesk` a question about "parcels" never matched them by word before. `examples/docs-qa` went from 622 lines in `src` to 179. |
| ratelimit | So many in so much time: for each caller of a server, or for the calls a program makes. In memory, or in [Redis](redis/) for all servers together, and as middleware for the [web](web/) package with the 429 and the header fields that clients understand. |
| remote | Lists that come page after page: asked for once, old answers dropped, what is there kept when the next page fails, and only the refused change taken back. The same list is a value for a reducer or asks by itself. The feed's reducer in `examples/voice-feed` lost 28 lines to it. |
| retry | One line around a call that may fail for a moment, with the pauses, the time limit and the `Retry-After` that everybody forgets; and a service that is down is left alone, for all tasks at once. Errors keep their type. Tried in a copy of `headlines`: a server that is busy twice no longer fails the feed |
| saml | Signs people in through their company (SAML 2.0). Who somebody is comes only from the bytes that were signed, read anew: the wrapping and two-parser holes of samlify (CVE-2025-47949), ruby-saml (CVE-2025-25291, 25292) and xml-crypto (CVE-2025-29774, 29775) have no place here. 63 forged and wrong answers refused, the same signed form as lxml for 20,000 documents, signing in and out with Keycloak 26.8.4 in a browser. A finding on the way: lxml (libxml2) leaves `&` unescaped in namespace addresses, against the standard. Speed not measured. Behind: no encrypted assertions, not being a provider, no other provider tried, not reviewed by anybody else. |
| sandbox | Runs WebAssembly of others inside a program, with limits on memory, depth and time. All 27,431 core tests of version 2.0 pass (binary form, without vectors) and the 89 old ones for exceptions; 300 damaged modules did no harm. It interprets: `fib(35)` takes 1.7 s, V8 needs 0.09 s (Apple M5, 2027-01-02). Not compared with wasm3 or Wasmtime. |
| scene | A canvas that moves and zooms without a GPU, the same on every system: 10,000 shapes at 2560 × 1600 move in 1.7 ms a picture and are drawn anew in 88 ms (its own `bench`, a busy Apple M5, 2026-12-30). Not compared with Skia or Blend2D. |
| schema | Whether a document is as its JSON Schema says, with faults that a person understands: `items[1].price: must be at least 0`, and where one of several forms is allowed, what the nearest one lacks. It passes all required tests of the official suite in four dialects but those of host names in other scripts. The description that `openapi` writes was checked with it against the official schema of OpenAPI 3.1: no fault. |
| seal | Seals texts and files with a password or for keys, as files of `age`: all 128 public test files of the format that need no post-quantum key come out right, and files went both ways between it and the `age` program. Sealing 16 MB took 0.26 s; its scrypt took as long as OpenSSL's (2.1 s for work 18, on a busy machine). A `box` binds each value of a table to its row, which `age` cannot. Not reviewed by anybody outside yet, and the post-quantum keys that `age-keygen` now makes by itself are not read. |
| search | Finds by endings, beginnings and typing mistakes, in English and Indonesian, in 1 to 20 ms among 20,000 texts. The endings give the same as Snowball for all 64,586 of its Indonesian test words and 42,634 English ones, and besides `menulis` finds `ditulis`, which those rules alone do not. The own tests of `jotter`, `shelves` and `folio` pass with it in place of their three searches. |
| secure | One line, and only the scripts that you put in a page run; those that stand in a file are allowed by their hash, so a page need not change. Tried in Chromium with the three pages of `helpdesk`: all work, and a script that somebody else brings in is stopped and reported at once. `helpdesk` uses it |
| semver | Reads, compares and counts versions, and says which ones a range allows. In 82,834 random cases (60,000 of them ranges) it answered as npm's own `semver` does, without one difference. It says out loud that `1.2` alone means one thing in npm and another in Cargo and Suraes, and reads either. 2.6 µs for a version and a range. |
| sentry | What goes wrong in a program that runs, told to Sentry: errors with what led to them, panics and crashes with the functions they happened in, and jobs that did not run. |
| session | Who is signed in, and signing them out for real: the cookie, the list of devices, "sign out everywhere else", and requests that another site sends refused. In memory, Redis or PostgreSQL. |
| sheets | Google Sheets as a table of your structs: read the rows, add some, change those with a key, while people work in the same spreadsheet. |
| shopify | A shop without writing GraphQL: products, stock that is booked exactly once, orders from paid to sent, exports of everything, carts for customers, and webhooks whose signature is checked. |
| signature | A place to sign with a finger, a pen or the mouse: a smooth line that gets thinner where it goes fast, as SVG, PNG or data that can be drawn again at any size. A signature is painted in about 3 ms and written as PNG in about 50 ms on an Apple laptop. It is a picture of a name and proves nothing to a court. Not yet tried on a phone or with a real pen. |
| sitemap | Sitemaps in parts, robots.txt written and read, and the head of a page for search engines and chats, with a check of what is missing. 120,000 pages are written in under a second. On 60,000 random questions to robots.txt it answers as protego does but for 10; the four of those that were looked at follow RFC 9309. It promises nothing about ranks. |
| slack | Apps for Slack: they send messages and files, and answer mentions, commands and buttons. It uses the package [websocket](websocket/). |
| slug | Addresses out of titles in Latin, Cyrillic, Greek, Arabic, Hebrew, Georgian, Armenian, Korean, Chinese, Japanese kana and nine scripts of India, by the rules of the language where one is given: German ä is ae, Ukrainian г is h. One rule serves all scripts of India, since Unicode lays them out alike. Where no good rule exists, such as for Thai, the letters stay. Making one took 3 to 25 µs. |
| sql | SQL files that become typed functions, checked by PostgreSQL itself against your migrations before the program runs. A column that may be NULL is optional in the code, also on the far side of an outer join. The hand-written queries of `examples/helpdesk` went from 302 lines to 186. PostgreSQL only. |
| sqlserver | A client for Microsoft SQL Server: queries into your structs, bulk loads, transactions and a pool, with no ODBC driver to install. No other package. |
| ssh | Other computers over SSH: commands, files, tunnels. It does what Paramiko and Go's `x/crypto/ssh` do, reads `~/.ssh/config` as `ssh` does, and needs neither OpenSSH nor OpenSSL on this computer. |
| strength | Says how many guesses a password needs, by the rules of zxcvbn. With the same lists both gave the same number for all of 3,912 made-up passwords; this took 0.15 ms each and zxcvbn in Node 2.3 ms. It knows Indonesian and Spanish words and names besides English ones, and says why in those languages. The hardest password we could make up took 77 ms, because only the first 64 letters are looked at. |
| stripe | A client for Stripe: checkout pages, payments, refunds, subscriptions and webhooks. No other package. |
| supabase | All rows means all rows: Supabase with your own structs, people who stay signed in, files that arrive over a bad connection, and tables in memory that are right again after a lost one. |
| surrealdb | Your structs are the records, and a broken connection never does anything twice: SurrealDB with transactions that are tried again when that is safe, relations, and live queries that say when they missed something. |
| tags | Title, artist, cover, length and more of MP3, M4A, FLAC, Ogg Vorbis and Opus, the same fields for all, read without loading the whole file. Held against mutagen 1.48 on its own 48 sample files and on 8 written with every field: the texts and pictures are the same, and where lengths differ it is by less than 0.04 s or the file is damaged. 6,800 damaged files never stopped the program. |
| telegram | Bots for Telegram: they answer messages and buttons, and send texts, pictures and files. No other package. |
| temporal | A function that comes to its end, whatever happens to the program that runs it: Temporal workflows and activities as plain functions with your own structs. And you may change the program while workflows run: steps are found by their names, not by their order. |
| tenant | Many customers in one database, kept apart by the row rules of PostgreSQL, which the package writes for every table with the column, later ones too. A query that forgets to ask whose rows it wants gets only its own, a new row belongs to its tenant by itself, and a table that was forgotten cannot be reached at all. A test finds tables, views, policies and foreign keys that leave a hole. In a copy of helpdesk it took the place of the rules written by hand in three migrations; all 23 tests passed, and it named six foreign keys that may point to another tenant. |
| terminal | Colours, questions, tables and a turning sign for programs in a terminal, quiet in a pipe. The same questions that are answered with the arrow keys are answered by lines from a script, so a program with questions can still be automated. The report of an app (trials) in a window of 64 columns lost nothing: the texts go on in their column. |
| texts | The texts of a server in the language that a browser asks for, from the same files as an app made with `ui`. Plurals, money and dates are as CLDR has them for 105 languages and regions: of 22,200 random values compared with Node's, all were the same but for minus zero and the words for evening in Taiwan. A test finds what a translator forgot, a misspelt `{nam}` and a missing plural form too. |
| tokens | Token by token equal to Hugging Face's `tokenizers` 0.22 for 26 of 27 models and to `tiktoken` for its 4 vocabularies, on 1,537 texts in many scripts (T5 cut one text in another order, into as many tokens). 262 KB in 13 languages counted in 22 ms with o200k_base (`tiktoken` 29 ms). A running Qwen3 1.7B reported our count plus 12 for each question. In `rag`, pieces of 800 characters were too long for multilingual E5 in 7 of 21 Chinese pieces; counted in tokens, in none. Claude and Gemini only as an estimate, never compared with their own counts |
| toml | TOML into structs and back, and one value changed in a file while its notes and order stay. All 720 documents of the official tests for TOML 1.1 give what they should; the 218 right ones also after being written and read again. |
| undo | Steps back and forward for any value, with changes that belong together as one step, a limit, and whether there is something to save. It keeps whole values; lists and maps share what stayed the same. It does not take back only your own changes where several people write. |
| unfurl | The card of a link for chats and notes: title, words, picture. A link into the own network is refused by the address of the connection, a site that answers slowly is left after 8 seconds, and 1 MB is read at most. Tried on twelve public sites on 2027-01-01: each gave a title, nine a picture. Pages that are empty without a browser give little. |
| updates | a new version is started once before it is put in place, so one that lacks a library or is for another processor never replaces the one that works; one that fails later is gone back from at its third start (tried on macOS with real programs, in an `.app` with its signature too) |
| upload | Files of a form are known by their bytes, not by the name or type a client claims; `examples/voice-feed` took the client's word before. Large files come in pieces by tus 1.0 and go on after a break, tried with a connection cut in the middle of a piece, with the client of this package only. The pieces are in `files`, so any server can go on. `examples/helpdesk` and `voice-feed` use it for their forms. |
| validate | Rules for what people type, written once beside the type: the form shows what is wrong under each field, and the server refuses the same. Used by all three helpdesk examples. |
| vault | Passwords that never end while you use them: HashiCorp Vault and OpenBao, with secrets as your own structs, accounts that are renewed and replaced in time, encryption and certificates. |
| vector | Shapes are combined with their curves kept: the union of two circles has at most eight curves. Random pairs are checked by area and by points in the tests. Not compared with Skia's PathOps or Clipper. |
| wave | A sound as bars that is played from where it is touched, and a recording while it goes on. The shape of an hour of stereo WAV is read in half a second on an Apple laptop, with under 3 MB of memory; for eight kinds of WAV the bars are the same as those Python reads. MP3 and M4A files cannot be read for it, only recorded. Not yet tried on a phone. |
| webhooks | Webhooks, both ways: checks those that come in ([Standard Webhooks](https://www.standardwebhooks.com), GitHub, Stripe, Slack, Shopify), and signs and sends your own, without letting anybody reach into your network. |
| websocket | Client and server side of WebSocket in one package, on its own or behind [web](web/), with the close code RFC 6455 names when the other side breaks the protocol. |
| whatsapp | WhatsApp for your business: messages, buttons, menus, files and templates, and what people write back. It speaks with Meta's [Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/) and needs no other package. |
| wordpress | You write Markdown, and WordPress gets the blocks that its own editor would have made. Read a post, change a line and save it: what you did not touch stays as it was, also what Markdown cannot say. With pictures, categories by their names, comments, and anything else of the site's API. |
| xlsx | Excel workbooks (`.xlsx`): exports that look right when they are opened, and uploads read into your structs, with the cell named when something does not fit. No Excel, no C library, no other package. |
| yaml | YAML 1.2 read and written as values or straight into your own structs, with every scalar style, anchors and several documents. |
