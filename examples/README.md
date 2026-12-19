# Contoh

Contoh untuk package resmi suraes, disusun seperti anak tangga. Mulai dari bawah, naik
seperlunya.

| Tingkat | Apa | Untuk |
|---|---|---|
| 0 | [hello](hello) | Program web pertama: satu app, dua route, tes tanpa port |
| 1 | [Cookbook](#cookbook) | Satu resep pendek untuk setiap tugas umum, per package |
| 2 | [pantau](pantau) | Program CLI: memantau situs dan port, alert lewat email saat status berubah, riwayat di SQLite, konfigurasi YAML, cek paralel, exit code untuk cron/CI |
| 2 | [notes-service](notes-service) | API lengkap: akun, JWT, SQLite/PostgreSQL, cache Redis, idempotency key, tes, struktur proyek |
| 3 | [tanya-dokumen](tanya-dokumen) | Tanya-jawab dokumen (RAG): pgvector, pencarian hibrida, jawaban di-stream lewat SSE, eval set, mode LLM palsu tanpa API key |
| 3 | [terima-bayar](terima-bayar) | Webhook pembayaran: tanda tangan Standard Webhooks, idempotent terhadap kiriman ulang dan kiriman bersamaan, state machine status, transactional outbox ke NATS JetStream, retry dan dead letter |
| 3 | [toko-mcp](toko-mcp) | Server MCP untuk toko online: tool, resource, prompt, lewat stdio (Claude Code) dan HTTP |
| 4 | [helpdesk](helpdesk) | Proyek nyata: helpdesk multi-tenant dengan draf balasan AI. Modular monolith, row-level security, JWT dengan peran, WebSocket live, Redis untuk beberapa instance, basis pengetahuan per tenant (pgvector + pencarian hibrida), draf AI di-stream lewat SSE dengan manusia yang mengirim, eval set, antrean job di PostgreSQL (outbox, retry, lease) dengan worker, email lewat SMTP, lampiran gambar di folder atau S3 dengan thumbnail, asisten AI lewat MCP (klien dari API), Docker + Caddy dengan beberapa instance, uji beban, subcommand serve/worker/migrate/seed/token/mcp/load |

Setiap proyek di folder ini dicek CI pada setiap perubahan: terformat, terkompilasi, tesnya
lulus, dan `smoke.sh` menjalankannya seperti pengguna sungguhan (lihat
[`.ci/examples.sh`](../.ci/examples.sh)).

## Cookbook

Resep-resepnya tinggal di dalam package masing-masing, di folder `examples/`. Setiap file
adalah program utuh yang berdiri sendiri, dan baris komentar di atasnya menyebut cara
menjalankannya. Jalankan dari folder package-nya:

```sh
cd postgres
suraes run examples/todos.sur -- "tulis dokumentasi"
```

Contoh mengimpor package seperti penggunanya (`import pkg.postgres`). Butuh
**suraes 0.4 atau lebih baru**. Dengan suraes 0.3, buat proyek baru, jalankan
`suraes add postgres`, lalu salin filenya menjadi `src/main.sur`. CI memastikan setiap
contoh ter-build dengan cara itu.

### Server untuk dicoba

Resep yang butuh server memakai alamat lokal yang biasa bila tidak diberi URL.
[`compose.yaml`](compose.yaml) menyalakan semuanya di alamat itu. Nyalakan hanya yang
dipakai:

```sh
docker compose -f examples/compose.yaml up -d postgres redis
docker compose -f examples/compose.yaml down
```

| Server | Layanan di compose | Alamat bawaan contoh |
|---|---|---|
| PostgreSQL (+ pgvector) | `postgres` | `postgres://postgres@127.0.0.1:5432/postgres` |
| MySQL | `mysql` | `mysql://root@127.0.0.1:3306/test` |
| Redis | `redis` | `127.0.0.1:6379` |
| MongoDB | `mongodb` | `mongodb://127.0.0.1:27017` (replica set `rs0`) |
| NATS + JetStream | `nats` | `nats://127.0.0.1:4222` |
| MQTT | `mqtt` | `mqtt://127.0.0.1:1883`, `ws://127.0.0.1:9001` |
| RabbitMQ | `rabbitmq` | `amqp://guest:guest@127.0.0.1:5672/` |
| S3 (SeaweedFS) | `s3` | `S3_ENDPOINT=http://127.0.0.1:9000 AWS_ACCESS_KEY_ID=minio AWS_SECRET_ACCESS_KEY=minio123` |
| SMTP (Mailpit) | `mailpit` | `smtp://127.0.0.1:1025`; surat terlihat di http://127.0.0.1:8025 |

S3 harus diberi `S3_ENDPOINT`. Tanpa itu, contohnya berbicara dengan AWS S3.

### Web dan API

| Resep | File | Butuh |
|---|---|---|
| API JSON di memori: route, middleware, CORS, file statis | [web/examples/notes.sur](../web/examples/notes.sur) | — |
| Server-sent events: halaman yang menerima jam tiap detik | [web/examples/events.sur](../web/examples/events.sur) | — |
| Server WebSocket (echo) | [websocket/examples/echo_server.sur](../websocket/examples/echo_server.sur) | — |
| Klien WebSocket | [websocket/examples/echo_client.sur](../websocket/examples/echo_client.sur) | server di atas |
| Server dan klien gRPC: unary, stream, metadata, deadline | [grpc/examples/greeter.sur](../grpc/examples/greeter.sur) | — |
| Kode suraes dari file `.proto` | [grpc/examples/generate.sur](../grpc/examples/generate.sur) | — |

### Login dan konfigurasi

| Resep | File | Butuh |
|---|---|---|
| Token login HS256: buat saat login, cek di setiap request | [jwt/examples/hs256_login.sur](../jwt/examples/hs256_login.sur) | — |
| RS256 dengan JWKS: kunci privat hanya di penerbit | [jwt/examples/rs256_jwks.sur](../jwt/examples/rs256_jwks.sur) | — |
| Memverifikasi token Auth0/Keycloak/Cognito/Google lewat JWKS | [jwt/examples/jwks_client.sur](../jwt/examples/jwks_client.sur) | internet |
| Config YAML ke struct, dan kembali | [yaml/examples/config.sur](../yaml/examples/config.sur) | — |
| YAML tanpa struct; beberapa dokumen dalam satu file | [yaml/examples/values.sur](../yaml/examples/values.sur) | — |

### Database

| Resep | File | Butuh |
|---|---|---|
| To-do di file: migrasi, perintah `add`/`list`/`done` | [sqlite/examples/todo.sur](../sqlite/examples/todo.sur) | — |
| 200.000 baris dalam satu transaksi | [sqlite/examples/bulk.sur](../sqlite/examples/bulk.sur) | — |
| Fungsi suraes yang dipanggil dari SQL | [sqlite/examples/functions.sur](../sqlite/examples/functions.sur) | — |
| Pool: satu penulis, banyak pembaca (WAL) | [sqlite/examples/workers.sur](../sqlite/examples/workers.sur) | — |
| To-do dengan migrasi dan transaksi | [postgres/examples/todos.sur](../postgres/examples/todos.sur) | PostgreSQL |
| COPY 100.000 baris, pipeline, log query lambat | [postgres/examples/bulk.sur](../postgres/examples/bulk.sur) | PostgreSQL |
| Pool koneksi dipakai bersama banyak task | [postgres/examples/workers.sur](../postgres/examples/workers.sur) | PostgreSQL |
| To-do dengan migrasi dan transaksi | [mysql/examples/todos.sur](../mysql/examples/todos.sur) | MySQL |
| LOAD DATA 100.000 baris, pipeline, log query lambat | [mysql/examples/bulk.sur](../mysql/examples/bulk.sur) | MySQL |
| Pool koneksi dipakai bersama banyak task | [mysql/examples/workers.sur](../mysql/examples/workers.sur) | MySQL |
| Insert, find, update, count | [mongodb/examples/quickstart.sur](../mongodb/examples/quickstart.sur) | MongoDB |
| Dokumen sebagai struct (`@derive(Json)`) | [mongodb/examples/typed.sur](../mongodb/examples/typed.sur) | MongoDB |
| Transaksi dan bulk write | [mongodb/examples/transfer.sur](../mongodb/examples/transfer.sur) | MongoDB (replica set) |
| Penghitung, daftar, dan masa berlaku key | [redis/examples/visits.sur](../redis/examples/visits.sur) | Redis |
| Antrean job dengan blocking pop | [redis/examples/queue.sur](../redis/examples/queue.sur) | Redis |

### Pesan dan antrean

| Resep | File | Butuh |
|---|---|---|
| Publish/subscribe | [nats/examples/pubsub.sur](../nats/examples/pubsub.sur) | NATS |
| Layanan request/reply dengan queue group | [nats/examples/service.sur](../nats/examples/service.sur) | NATS |
| JetStream: stream, pull consumer, key-value | [nats/examples/jetstream.sur](../nats/examples/jetstream.sur) | NATS (`-js`) |
| Publish/subscribe lewat topic exchange | [amqp/examples/pubsub.sur](../amqp/examples/pubsub.sur) | RabbitMQ |
| Work queue: queue durable, publisher confirm, ack | [amqp/examples/workqueue.sur](../amqp/examples/workqueue.sur) | RabbitMQ |
| RPC dengan direct reply-to | [amqp/examples/rpc.sur](../amqp/examples/rpc.sur) | RabbitMQ |
| Publish/subscribe dengan wildcard | [mqtt/examples/pubsub.sur](../mqtt/examples/pubsub.sur) | MQTT |
| QoS 0, 1, dan 2 | [mqtt/examples/qos.sur](../mqtt/examples/qos.sur) | MQTT |
| Request/response MQTT 5.0 | [mqtt/examples/request.sur](../mqtt/examples/request.sur) | MQTT |
| Last will, sesi yang bertahan, reconnect | [mqtt/examples/session.sur](../mqtt/examples/session.sur) | MQTT |
| MQTT lewat WebSocket dan TLS | [mqtt/examples/websocket.sur](../mqtt/examples/websocket.sur) | MQTT (`ws://`) |

### File, gambar, dan email

| Resep | File | Butuh |
|---|---|---|
| Upload file ke bucket, lalu link sementara | [s3/examples/backup.sur](../s3/examples/backup.sur) | S3 |
| Menelusuri bucket seperti folder | [s3/examples/browse.sur](../s3/examples/browse.sur) | S3 |
| Update aman bersamaan dengan If-Match | [s3/examples/conditional.sur](../s3/examples/conditional.sur) | S3 |
| Thumbnail foto | [image/examples/thumbnail.sur](../image/examples/thumbnail.sur) | — |
| Konversi format (PNG, JPEG, …) | [image/examples/convert.sur](../image/examples/convert.sur) | — |
| Menggambar piksel langsung | [image/examples/draw.sur](../image/examples/draw.sur) | — |
| Gambar menjadi tensor untuk model vision | [image/examples/tensor.sur](../image/examples/tensor.sur) | — |
| Kirim email teks dan HTML | [smtp/examples/send.sur](../smtp/examples/send.sur) | SMTP |
| Lampiran dan gambar di badan HTML | [smtp/examples/attachments.sur](../smtp/examples/attachments.sur) | SMTP |
| Banyak email dari beberapa task lewat pool | [smtp/examples/bulk.sur](../smtp/examples/bulk.sur) | SMTP |
| Membaca error SMTP | [smtp/examples/errors.sur](../smtp/examples/errors.sur) | SMTP |

### AI

| Resep | File | Butuh |
|---|---|---|
| Tanpa jaringan dan tanpa kunci: server tiruan, juga untuk tes | [openai/examples/mock.sur](../openai/examples/mock.sur) | — |
| Satu pertanyaan ke model (OpenAI atau server lokal) | [openai/examples/chat.sur](../openai/examples/chat.sur) | kunci API atau server lokal |
| Jawaban di-stream | [openai/examples/stream.sur](../openai/examples/stream.sur) | kunci API atau server lokal |
| JSON yang pas dengan struct | [openai/examples/structured.sur](../openai/examples/structured.sur) | kunci API atau server lokal |
| Tool calling: tanya, panggil fungsi, jawab | [openai/examples/tools.sur](../openai/examples/tools.sur) | kunci API atau server lokal |
| Embedding dan kemiripan kosinus | [openai/examples/embeddings.sur](../openai/examples/embeddings.sur) | kunci API atau server lokal |
| Server MCP lewat stdio untuk Claude Code dan klien lain | [mcp/examples/weather.sur](../mcp/examples/weather.sur) | — |
| Server MCP lewat Streamable HTTP: progress, pembatalan | [mcp/examples/http_server.sur](../mcp/examples/http_server.sur) | — |
| Klien MCP: daftar tool, panggil satu | [mcp/examples/client.sur](../mcp/examples/client.sur) | server MCP |
| Unduh file model dari Hugging Face ke cache | [hf/examples/download.sur](../hf/examples/download.sur) | internet |
| Snapshot repositori tanpa bobot; header safetensors | [hf/examples/snapshot.sur](../hf/examples/snapshot.sur) | internet |
| Isi cache Hugging Face | [hf/examples/cache.sur](../hf/examples/cache.sur) | — |

### Menambah resep

Tulis satu file di `<package>/examples/`, berupa program utuh dengan komentar di atas yang
menyebut apa yang ditunjukkan dan cara menjalankannya. Pakai alamat bawaan seperti di tabel
server di atas, lalu tambahkan satu baris di sini.
