# helpdesk

Helpdesk multi-tenant untuk layanan pelanggan, semacam inbox bersama yang dipakai tim CS
toko online. Contoh **proyek nyata** (flagship) di repo ini: satu aplikasi lengkap dengan
struktur, pola, dan tes yang kami sarankan untuk layanan produksi.

- Tiap perusahaan (*tenant*) mendaftar, lalu menambah agen.
- Pelanggan menulis lewat widget chat di situs perusahaan itu.
- Agen membalas dari kotak masuk bersama.
- Pesan muncul di kedua sisi seketika lewat WebSocket.
- Tiap tenant punya basis pengetahuan (artikel). Dari artikel itu, AI menyusun **draf**
  balasan yang di-stream ke agen. Agen membaca dan mengubahnya sebelum mengirim. Widget
  juga menampilkan artikel yang relevan sebelum pelanggan mulai chat.
- Balasan agen dikirim ke email pelanggan yang sudah meninggalkan halaman, lengkap dengan
  tautan kembali ke percakapan. Pelanggan dan agen bisa mengirim gambar, dan thumbnail-nya
  dibuat di latar belakang oleh *worker*.
- Data satu tenant tidak pernah terlihat oleh tenant lain. Ini dijaga dua lapis: filter di
  query dan *row-level security* PostgreSQL.

Package yang dipakai: [`web`](../../web), [`websocket`](../../websocket),
[`postgres`](../../postgres) dengan pgvector, [`redis`](../../redis), [`jwt`](../../jwt),
[`openai`](../../openai), [`smtp`](../../smtp), [`s3`](../../s3), [`image`](../../image), dan
[`mcp`](../../mcp).

- Butuh **suraes 0.4 atau lebih baru** dan **PostgreSQL dengan pgvector**. Redis opsional.
- **Jalan tanpa API key.** Mode bawaannya memakai model palsu yang deterministik.
- Isinya mengikuti empat versi rencana flagship:
  - v1: akun, percakapan, live;
  - v2: basis pengetahuan dan draf AI;
  - v3: worker, email, lampiran;
  - v4: asisten AI lewat MCP, deploy dengan Docker + Caddy, uji beban.
- Untuk belajar dan demo. Sebelum dipakai untuk data sungguhan, baca
  [Batasan yang disengaja](#batasan-yang-disengaja).

## Menjalankan

```sh
docker compose -f ../compose.yaml up -d postgres redis    # image pgvector/pgvector:pg17
export HELPDESK_DATABASE_URL=postgres://postgres@127.0.0.1:5432/postgres
export HELPDESK_JWT_SECRET=ganti-dengan-rahasia-minimal-32-karakter

suraes run -- migrate     # tabel dan policy; aman dijalankan berkali-kali
suraes run -- seed        # tenant demo "Toko Contoh" + 4 artikel dari seed/articles
suraes run                # = serve (dengan worker di dalamnya)
```

- Kotak masuk agen: http://127.0.0.1:8080. Masuk sebagai `ana@toko.test` dengan kata sandi
  `rahasia123`.
- Halaman toko dengan widget: http://127.0.0.1:8080/widget.html?key=demo.
- Buka keduanya berdampingan, lalu kirim pesan dari widget, misalnya *"Paling lambat berapa
  hari retur bisa diajukan?"*. Di kotak masuk, klik **Draf AI**.

Dengan model sungguhan:

```sh
HELPDESK_LLM=openai OPENAI_API_KEY=sk-… suraes run -- seed
HELPDESK_LLM=openai OPENAI_API_KEY=sk-… suraes run
```

Vektor dari model palsu dan dari model sungguhan tidak bisa dicampur. Kalau model diganti,
mulai dari database kosong, atau tulis ulang artikelnya. Server lain yang memakai API OpenAI
juga bisa (Ollama, vLLM, `suraes serve`): set `OPENAI_BASE_URL`, `HELPDESK_CHAT_MODEL`, dan
`HELPDESK_EMBED_MODEL`. Model embedding-nya harus mendukung `dimensions=256`.

Tanpa server email, email dicetak ke log. Untuk melihatnya seperti di kotak masuk sungguhan,
pakai Mailpit:

```sh
docker compose -f ../compose.yaml up -d mailpit
HELPDESK_SMTP_URL='smtp://127.0.0.1:1025?starttls=none' HELPDESK_EMAIL_DELAY=5 suraes run
# email terlihat di http://127.0.0.1:8025
```

Untuk beberapa instance di belakang load balancer:
- Set `HELPDESK_REDIS_URL`. Event lalu lewat Redis, sehingga agen di instance A melihat pesan
  yang masuk ke instance B.
- Simpan lampiran di S3 (`HELPDESK_S3_BUCKET`), bukan di folder lokal.
- Jalankan worker sebagai proses tersendiri:

```sh
docker compose -f ../compose.yaml up -d s3
export HELPDESK_REDIS_URL=redis://127.0.0.1:6379 HELPDESK_S3_BUCKET=helpdesk HELPDESK_WORKER=off
export S3_ENDPOINT=http://127.0.0.1:9000 AWS_ACCESS_KEY_ID=minio AWS_SECRET_ACCESS_KEY=minio123
HELPDESK_ADDR=127.0.0.1:8081 suraes run &
HELPDESK_ADDR=127.0.0.1:8082 suraes run &
suraes run -- worker &       # boleh lebih dari satu: job yang sama tidak pernah diambil dua kali
```

| Env | Bawaan | |
|---|---|---|
| `HELPDESK_DATABASE_URL` | (wajib) | `postgres://…` |
| `HELPDESK_JWT_SECRET` | (wajib) | Minimal 32 karakter |
| `HELPDESK_ADDR` | `127.0.0.1:8080` | |
| `HELPDESK_DB_POOL` | `16` | Koneksi per instance |
| `HELPDESK_REDIS_URL` | kosong: satu instance | `redis://…` untuk beberapa instance |
| `HELPDESK_TOKEN_TTL` | `43200` | Umur token, dalam detik |
| `HELPDESK_LLM` | `fake` | `fake` atau `openai` (`OPENAI_API_KEY`, `OPENAI_BASE_URL`) |
| `HELPDESK_CHAT_MODEL`, `HELPDESK_EMBED_MODEL` | `gpt-4o-mini`, `text-embedding-3-small` | |
| `HELPDESK_MIN_SCORE` | `0.15` (palsu), `0.3` (openai) | Kemiripan minimum agar pesan dianggap bisa dijawab |
| `HELPDESK_WORKER` | `inline` | `inline`: `serve` juga menjalankan worker; `off`: hanya `helpdesk worker` |
| `HELPDESK_SMTP_URL` | kosong: dicetak ke log | `smtp://user:pass@host:587` |
| `HELPDESK_MAIL_FROM` | `Helpdesk <helpdesk@localhost>` | |
| `HELPDESK_EMAIL_DELAY` | `60` | Detik sebelum balasan agen diemail |
| `HELPDESK_PUBLIC_URL` | `http://` + `HELPDESK_ADDR` | Alamat tautan di email |
| `HELPDESK_FILES` | `files` | Folder lampiran bila tanpa bucket |
| `HELPDESK_S3_BUCKET` | kosong: folder | Bucket lampiran; plus `S3_ENDPOINT`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` |

Semua pengaturan datang dari environment, tidak ada file konfigurasi. Build yang sama
dipakai di laptop dan di produksi, dan rahasia tidak pernah tersimpan di repo.

### Perintah

| Perintah | Butuh | |
|---|---|---|
| `helpdesk` atau `helpdesk serve` | database | API, kotak masuk, widget; plus worker bila `HELPDESK_WORKER=inline` |
| `helpdesk worker` | database | Hanya menjalankan job |
| `helpdesk migrate` | database | Menerapkan migrasi lalu berhenti (langkah deploy) |
| `helpdesk seed` | database | Tenant demo dan artikelnya |
| `helpdesk token EMAIL [HARI]` | database | Token agen untuk asisten (bawaan 30 hari) |
| `helpdesk mcp` | `HELPDESK_URL`, `HELPDESK_TOKEN` | Server MCP lewat stdio, untuk asisten AI |
| `helpdesk load URL [--customers N] [--seconds S] [--token T]` | helpdesk yang berjalan | Uji beban |

### Docker, Caddy, dan beberapa instance

`deploy/compose.yaml` menjalankan semuanya seperti di produksi, tapi di satu mesin:
- dua instance app di belakang Caddy;
- satu worker;
- PostgreSQL + pgvector, Redis, S3 (SeaweedFS), dan Mailpit.

```sh
sh deploy/build.sh                                   # object file Linux untuk image
docker compose -f deploy/compose.yaml up --build     # http://localhost:8080, email di :8025
docker compose -f deploy/compose.yaml up --scale app=4   # lebih banyak instance
```

- **Image.** Satu image untuk semua perintah; yang membedakan hanya `command`.
  `deploy/build.sh` meminta suraes mengompilasi untuk Linux (`--target aarch64-linux` atau
  `x86_64-linux`, `--emit=obj`), lalu tahap pertama Dockerfile menautkannya dengan `cc`
  dari image `gcc:14`. Image akhirnya `debian:trixie-slim`, Debian yang sama dengan
  `gcc:14`, supaya versi glibc-nya cocok. Proses berjalan sebagai user non-root.
- **Setup.** Service `setup` menjalankan `seed` sekali (migrasi + data demo). App dan
  worker baru start setelah setup selesai.
- **Caddy.** Caddy mencari semua container `app` lewat DNS (`dynamic a`), membagi request
  secara round robin (WebSocket juga), dan melewati instance yang `/api/health`-nya gagal.
  `flush_interval -1` memastikan draf AI (SSE) terkirim sepotong-sepotong. Untuk domain
  sungguhan, ganti `:80` dengan nama domainnya, dan Caddy mengurus sertifikat HTTPS.

### Asisten AI di komputer agen (MCP)

`helpdesk mcp` memberi asisten seperti Claude Code, Claude Desktop, atau IDE akses ke
kotak masuk lewat MCP.
- **Tool baca:** `daftar_percakapan`, `baca_percakapan`, `cari_artikel`.
- **Tool ubah:** `balas`, `ubah_status`. Klien MCP meminta persetujuan orangnya sebelum
  memanggil tool yang mengubah.
- **Lainnya:** resource `helpdesk://artikel` dan prompt `ringkas_antrean`.

```sh
helpdesk token ana@toko.test 30        # dijalankan oleh pengelola server
claude mcp add helpdesk -e HELPDESK_URL=https://help.example.com -e HELPDESK_TOKEN=eyJ… \
    -- /path/ke/helpdesk mcp
```

Server MCP ini **klien dari API HTTP**, bukan dari database. Ia hanya bisa melakukan apa
yang boleh dilakukan agen pemilik token (tenant dan peran tetap berlaku), dan komputer
agen tidak menyimpan password database.

### Uji beban

```sh
helpdesk load http://localhost:8080 --customers 30 --seconds 10 --token "$(helpdesk token ana@toko.test 1)"
```

Setiap pelanggan membuka percakapan lewat widget, lalu menulis dan membaca bergantian
sampai waktunya habis. Dengan `--token`, satu koneksi live agen menghitung event yang
sampai. Hasil di laptop Apple Silicon, dengan compose di atas (2 instance, Caddy, Redis,
semuanya di Docker pada mesin yang sama):

```
30 customers for 10.5 s against http://127.0.0.1:8080
  open a conversation: 30 × p50 38.6 ms, p95 50.7 ms, p99 52.6 ms
  write a message: 18460 × p50 7.5 ms, p95 17.2 ms, p99 25.9 ms
  read the conversation: 18460 × p50 6.3 ms, p95 16.0 ms, p99 23.8 ms
36950 requests, 3516/s, 0 errors
36950 live events reached the inbox
```

Beban terbagi rata ke dua instance (9.215 dan 9.245 pesan). Jumlah event live cocok
dengan yang diharapkan: 30 percakapan baru + 18.460 pesan × 2 event (`message.created`
dan `conversation.updated`). Artinya, setiap event sampai ke agen lewat Redis, dari
instance mana pun asalnya. Angka ini contoh, bukan patokan: ukur di mesin dan deploy
Anda sendiri.

## API

Semua di bawah `/api`. Body dan jawaban berupa JSON, dan error berbentuk `{"error": "…"}`.

| Method | Path | Siapa | |
|---|---|---|---|
| `POST` | `/auth/signup` | publik | `{company, name, email, password}` → `{token, agent, tenant}`; pendaftar menjadi admin |
| `POST` | `/auth/login` | publik | `{email, password}` → `{token, agent, tenant}` |
| `GET` | `/me` | agen | Agen dan tenant-nya |
| `GET`, `POST` | `/agents` | agen; `POST` khusus admin | Tim; `{name, email, password, role}` |
| `GET` | `/conversations?status=` | agen | Kotak masuk, terbaru dulu |
| `GET` | `/conversations/:id` | agen | `{conversation, messages}` |
| `POST` | `/conversations/:id/messages` | agen | `{body}`; agen pertama yang membalas menjadi penanggung jawab |
| `PATCH` | `/conversations/:id` | agen | `{status?, assigneeId?}` |
| `POST` | `/widget/:key/conversations` | publik (kunci widget) | `{name, email, message}` → `{thread, token}` |
| `GET` | `/widget/conversation` | pelanggan | Percakapannya sendiri |
| `POST` | `/widget/conversation/messages` | pelanggan | `{body}` |
| `GET` | `/live?token=` | agen, pelanggan | WebSocket; event `{kind, conversation, data}` |
| `GET`, `POST` | `/articles` | agen | Basis pengetahuan; `{title, body}` (Markdown, dipotong per `##`) |
| `DELETE` | `/articles/:id` | admin | |
| `GET` | `/articles/search?q=` | agen | `{sources, nearest, answerable}` |
| `GET` | `/drafts/:conversation?token=` | agen | Server-sent events: `sources`, `piece`…, lalu `done` (`true`/`false`) atau `error` |
| `GET` | `/help/:key?q=` | publik (kunci widget) | Artikel yang cukup dekat dengan pertanyaan, atau `[]` |
| `GET` | `/attachments?conversation=` | agen, pelanggan | Lampiran percakapan; pelanggan selalu mendapat percakapannya sendiri |
| `POST` | `/attachments?conversation=` | agen, pelanggan | `multipart/form-data`, field `file`: PNG, JPEG, atau GIF, maks. 5 MB |
| `GET` | `/attachments/:id`, `/attachments/:id/thumb` | agen, pelanggan (`?token=` untuk `<img>`) | Byte gambar; thumbnail JPEG 320 px setelah worker selesai, sebelumnya aslinya |
| `GET` | `/health` | publik | |

Status percakapan dihitung dari siapa yang terakhir menulis:

- pelanggan menulis → `open` (giliran agen);
- agen membalas → `pending` (menunggu pelanggan);
- `resolved` hanya diset oleh agen, dan pesan baru dari pelanggan membukanya lagi.

Aturan ini ada di `modules/conversations/model.sur` dan dites tanpa database.

## Struktur

```
helpdesk/
├── suraes.toml
├── migrations/                  SQL berurutan, dijalankan saat start dan oleh `migrate`
│   ├── 001_accounts.up.sql      tenants, agents
│   ├── 002_conversations.up.sql customers, conversations, messages
│   ├── 003_row_level_security.up.sql
│   ├── 004_knowledge.up.sql     articles, chunks (vector + tsvector), RLS
│   └── 005_jobs_and_attachments.up.sql
├── seed/articles/               artikel demo (Markdown)
├── eval/questions.tsv           eval set: pesan pelanggan → artikel yang seharusnya ditemukan
├── public/                      kotak masuk, artikel, demo widget (HTML + JS biasa)
├── deploy/                      Dockerfile, compose.yaml, Caddyfile, build.sh
├── src/
│   ├── main.sur                 composition root + subcommand serve | worker | migrate | seed
│   ├── app.sur                  merakit semua service dan route menjadi satu web.App
│   ├── worker.sur               menjalankan job: klaim, jalankan, ulangi bila gagal
│   ├── load.sur                 `helpdesk load`: uji beban
│   ├── assistant/               `helpdesk mcp`: api.sur (klien HTTP) + server.sur (tool MCP)
│   ├── seed.sur                 data demo
│   ├── platform/                hal teknis yang dipakai semua modul
│   │   ├── config.sur           env → Config
│   │   ├── errors.sur           AppError dan pemetaannya ke HTTP
│   │   ├── db.sur               Db.tenant / Db.system (transaksi + RLS)
│   │   ├── auth.sur             token, peran, middleware, Caller
│   │   ├── events.sur           Event, Bus, Hub, MemoryBus
│   │   ├── redis_bus.sur        Bus lewat Redis pub/sub
│   │   ├── llm.sur              port Llm (embed, answer) + FakeLlm
│   │   ├── openai_llm.sur       Llm lewat pkg.openai
│   │   ├── text.sur             kata dan vektor
│   │   ├── jobs.sur             antrean job di PostgreSQL (outbox)
│   │   ├── mail.sur             port Mailer + LogMailer, MemoryMailer
│   │   ├── smtp_mailer.sur      Mailer lewat pkg.smtp
│   │   ├── files.sur            port Files + DiskFiles, MemoryFiles
│   │   └── s3_files.sur         Files lewat pkg.s3
│   └── modules/                 satu folder per bagian bisnis
│       ├── accounts/            model · store · service · routes
│       ├── conversations/       model · store · service · routes · jobs (email balasan)
│       ├── knowledge/           model · chunk · store · service · routes
│       ├── attachments/         model · store · service · routes · jobs (thumbnail)
│       └── live/                routes (WebSocket)
├── tests/
│   ├── rules_test.sur           aturan bisnis murni
│   ├── flow_test.sur            alur lewat HTTP, Postgres sungguhan
│   ├── tenancy_test.sur         isolasi tenant, termasuk RLS
│   ├── live_test.sur            WebSocket ujung ke ujung, Redis antar instance
│   ├── knowledge_test.sur       eval set, draf, widget, isolasi artikel
│   ├── openai_test.sur          adapter OpenAI terhadap mock pkg.openai
│   ├── jobs_test.sur            email, retry, lease, lampiran + thumbnail
│   ├── adapters_test.sur        satu kontrak Files (memori, folder, S3) + SMTP
│   └── assistant_test.sur       klien MCP → server MCP → API sungguhan; uji beban
└── smoke.sh
```

Ini **modular monolith**: satu program dan satu database, dibagi per bagian bisnis
(`modules/`), bukan per lapisan teknis. Tiap modul memiliki empat file dengan peran tetap:

| File | Isi | Boleh tahu |
|---|---|---|
| `model.sur` | Tipe dan aturan murni (status, validasi) | tidak ada I/O |
| `store.sur` | SQL modul ini; fungsi yang menerima `postgres.Client` | database |
| `service.sur` | Use case: izin, transaksi, event | model, store, platform |
| `routes.sur` | HTTP ↔ service | web, service |

Modul tidak membaca tabel modul lain. `conversations` memanggil `Accounts`, tidak
langsung ke query `agents`. `knowledge` mengambil pesan pelanggan lewat
`Conversations.thread`, sehingga izin yang sama ikut berlaku. Kalau suatu saat satu modul perlu dipisah menjadi layanan
sendiri, batasnya sudah ada.

Untuk proyek yang lebih kecil, struktur `notes-service` (folder per lapisan) lebih cocok.
Folder per modul baru terasa manfaatnya setelah ada beberapa bagian bisnis.

## Pola yang dipakai

**Dua dinding antar tenant.** Setiap query sudah menulis `where tenant_id = $1`. Itu dinding
pertama. Dinding kedua ada di `Db.tenant`:

- tiap request dijalankan dalam satu transaksi dengan `set local role helpdesk_app`;
- `app.tenant_id` diset di transaksi itu;
- policy di migrasi 003 menyembunyikan semua baris tenant lain dari role tersebut.

Jadi query yang lupa filternya tetap hanya melihat data tenant sendiri.
`tenancy_test.sur` membuktikannya dengan query tanpa `where`. Ada beberapa hal yang perlu
diketahui:

- Pemilik tabel dan superuser **tidak** terikat RLS. Karena itu, policy hanya berlaku untuk
  role `helpdesk_app`, dan aplikasi selalu berpindah ke role itu.
- `Db.system` (tanpa pindah role) hanya dipakai untuk yang terjadi sebelum tenant diketahui:
  mendaftar, masuk, dan mencari tenant dari kunci widget.
- `set local` dan `set_config(…, true)` hanya berlaku untuk transaksi itu, jadi koneksi yang
  kembali ke pool bersih.

**Peran dari token, bukan dari body.** Middleware `authenticated(tokens, roles)` memeriksa
JWT dan menaruh `Caller {id, tenant, role, conversation}` di request. Service hanya menerima
`Caller` dan tidak pernah membaca `tenant_id` dari body. Token pelanggan terikat ke satu
percakapan, dan dari situlah widget tahu percakapan mana yang miliknya.

**Event setelah commit.** Service menulis ke database dalam transaksi. Setelah commit
berhasil, service memberi tahu `Bus`. Event tidak pernah mengabarkan sesuatu yang
akhirnya di-rollback.

**Bus dan Hub.**
- `Hub` menyimpan koneksi live milik *instance ini*: agen melihat semua percakapan
  tenant-nya, pelanggan hanya percakapannya.
- `Bus` adalah protokol dengan dua implementasi. `MemoryBus` langsung ke Hub (satu
  instance). `RedisBus` mengirim lewat pub/sub, lalu tiap instance meneruskan ke Hub-nya.
- Kode service sama persis di kedua mode. Pilihannya dibuat sekali, di `main.sur`.

**WebSocket satu arah.** Pesan dikirim lewat HTTP biasa (`POST …/messages`), yang punya
validasi, status code, dan log. Socket `/api/live` hanya membawa kabar dari server ke
browser, dan browser lalu memuat ulang yang perlu. Ini lebih sederhana daripada protokol
dua arah, dan reconnect cukup dengan membuka socket lagi.

**Satu binary, beberapa perintah.** `helpdesk migrate` dipakai di langkah deploy,
`helpdesk seed` untuk demo, `helpdesk worker` untuk job, dan `helpdesk` (serve) untuk server.
Image dan konfigurasinya sama; yang berbeda hanya perintahnya. Migrasi juga jalan saat
start, di bawah advisory lock, sehingga beberapa instance boleh start bersamaan.

**AI menyusun draf, manusia yang mengirim.** Model tidak pernah menulis langsung ke
pelanggan.
- `/api/drafts/:id` menulis draf dari artikel tenant ke kotak balasan agen. Agen
  membacanya, mengubahnya, lalu mengirim lewat route biasa.
- Kalau tidak ada bagian artikel yang cukup dekat (`HELPDESK_MIN_SCORE`), model **tidak
  dipanggil**. Agen menerima teks tetap: belum ada artikel untuk ini.

Ini titik awal yang aman untuk AI di layanan pelanggan: salah jawab tidak sampai ke
pelanggan, dan kesenjangan basis pengetahuan jadi terlihat.

**Pencarian hibrida.** Pencarian menggabungkan dua daftar dengan *reciprocal rank fusion*
(skor 1/(60 + peringkat)):
- kedekatan vektor (pgvector, HNSW), untuk parafrase;
- kecocokan kata (tsvector, GIN), untuk nama, angka, dan kode yang kabur di vektor.

Urutannya dibuat deterministik agar hasil tes stabil.

**HNSW dan tenant.** Satu index HNSW dipakai bersama semua tenant. Tanpa *iterative scan*,
index memberi 40 tetangga terdekat dari **semua** tenant, lalu filter `tenant_id` membuang
yang bukan milik tenant ini. Hasilnya bisa kosong untuk tenant kecil. Kami mengukurnya: 0
dari 8 baris untuk tenant dengan 1 bagian di antara 1000. Karena itu `store.nearest`
menjalankan `set local hnsw.iterative_scan = strict_order` (pgvector 0.8+).

**Eval set dan model palsu.**
- `eval/questions.tsv` berisi 13 pesan yang bisa dijawab dan 3 yang tidak.
- `knowledge_test.sur` memeriksa bahwa setiap pesan menemukan artikel yang benar, atau
  ditolak.
- Ambang 0,15 untuk model palsu dipilih dari eval ini: skor tertinggi untuk pesan yang tidak
  bisa dijawab adalah 0,11, dan skor terendah untuk yang bisa dijawab adalah 0,19.
- Ukur ulang dengan model sungguhan sebelum mengubah `HELPDESK_MIN_SCORE`.

**Antrean di PostgreSQL, bukan broker.** Pekerjaan lambat (email, thumbnail) ditulis
sebagai baris `jobs`, **di transaksi yang sama** dengan perubahan yang memicunya (pola
*transactional outbox*):
- balasan yang batal (rollback) tidak pernah mengirim email;
- balasan yang tersimpan tidak pernah kehilangan email-nya.

Worker mengambil job dengan `for update skip locked` dan sebuah *lease*. Beberapa worker
tidak pernah mengambil job yang sama, dan job milik worker yang mati diambil lagi setelah
lease-nya habis. Kalau job gagal, ia dicoba lagi setelah 2, 4, 8, … detik, sampai 6 kali.
Setelah itu job disimpan dengan `failed_at` dan `last_error`, dan `/api/health`
melaporkannya.

Kenapa tidak NATS atau RabbitMQ? Job tetap harus ditulis di transaksi database (outbox).
Broker hanya menambah satu server dan satu proses pemindah dari outbox ke broker. Pada skala
ini, PostgreSQL sudah cukup. Broker baru layak dipakai saat banyak layanan lain perlu
mendengar event yang sama (lihat cookbook [nats](../../nats) dan [amqp](../../amqp)).

**Job harus aman dijalankan dua kali.** Lease bisa habis di tengah pekerjaan, jadi setiap
handler memeriksa dulu apakah pekerjaannya masih perlu: thumbnail yang sudah ada dilewati.
Email balasan ditunda (`HELPDESK_EMAIL_DELAY`) dan dibatalkan kalau sudah ada pesan
sesudahnya. Pelanggan yang membalas berarti sudah membaca, dan rentetan balasan agen hanya
menghasilkan satu email.

**Gagal sementara vs gagal permanen.** Server email atau S3 yang mati layak dicoba lagi.
Gambar yang rusak tidak akan pulih, jadi job thumbnail mencatatnya lalu selesai, dan
gambar asli tetap ditampilkan. `smoke.sh` menemukan kasus ini: PNG dengan checksum salah
lolos dari `sniff` (yang hanya membaca header), lalu dicoba ulang tanpa henti.

**File yang tidak dipercaya.**
- Jenis file ditentukan dari isinya (`image.sniff`), bukan dari nama atau content-type
  kiriman browser.
- Jumlah piksel dibatasi, untuk menahan *decompression bomb*.
- Nama file dibersihkan dari path.
- Key penyimpanan acak.
- File disajikan dengan `x-content-type-options: nosniff`.
- Akses selalu lewat aplikasi, dengan izin yang sama seperti membaca percakapan.

**Token di fragment URL.** Tautan di email berbentuk `…/widget.html?key=demo#token=…`.
Bagian setelah `#` tidak pernah dikirim browser ke server, jadi token tidak tercatat di log
server atau proxy.

**Error terpusat.** Service mengembalikan `AppError` (`notFound`, `forbidden`, `invalid`, …).
Hanya `errors.sur` yang tahu status HTTP-nya. Error database menjadi 500 tanpa teksnya,
dan teks itu hanya masuk ke log.

## Batasan yang disengaja

Agar tetap terbaca, v1 belum memiliki:

- **Batas laju (rate limit) di widget.** Endpoint `/widget/:key/conversations` publik.
  `web.Request` saat ini belum memberi alamat IP klien. Di produksi, pasang batas di proxy
  depan (nginx, Caddy, Cloudflare).
- **Kehadiran (siapa sedang online) dan indikator "sedang mengetik".**
- **Antrean event yang terbatas.** Channel per koneksi tidak dibatasi. Browser yang sangat
  lambat bisa menumpuk pesan di memori server.
- **Event yang hilang saat koneksi putus.** Browser memuat ulang daftar setelah reconnect,
  jadi tampilan tetap benar, tapi event di antaranya tidak diputar ulang.
- **Pemberitahuan ke agen, unsubscribe, dan bounce email.** Hanya pelanggan yang menerima
  email balasan.
- **Pemindaian virus dan format lain selain gambar.**
- **Worker terpisah tanpa Redis.** Event `attachment.ready` dari worker yang berjalan
  sebagai proses lain hanya sampai ke browser lewat Redis. Tanpa Redis, thumbnail baru
  muncul saat halaman dimuat ulang.
- **Embedding di dalam request.** Menambah artikel memanggil model embedding saat itu juga.
  Untuk artikel panjang atau impor massal, pekerjaan ini sebaiknya pindah ke antrean (v3).
- **Prompt injection.** Isi artikel dan pesan pelanggan masuk ke prompt model sungguhan.
  Draf tetap dibaca agen sebelum dikirim, tapi jangan beri model alat (*tool*) yang bisa
  mengubah data tanpa pengawasan.
- **Email masuk (membalas lewat email) dan SLA.**
- **Mencabut token.** Token JWT, termasuk token asisten 30 hari, berlaku sampai
  kedaluwarsa. Untuk mencabut semuanya, ganti `HELPDESK_JWT_SECRET`. Daftar token yang
  bisa dicabut satu per satu adalah langkah berikutnya.
- **Image tanpa compiler di dalamnya.** Sampai suraes dirilis untuk Linux, object file
  dibuat di host (`deploy/build.sh`).

## Tes

```sh
suraes test                                                      # aturan murni saja
PG_URL=postgres://postgres@127.0.0.1:5432/postgres suraes test   # + alur, tenant, live
PG_URL=… REDIS_ADDR=127.0.0.1:6379 suraes test                   # + Redis antar instance
S3_ENDPOINT=http://127.0.0.1:9000 AWS_ACCESS_KEY_ID=minio AWS_SECRET_ACCESS_KEY=minio123 \
SMTP_URL='smtp://127.0.0.1:1025?starttls=none' suraes test        # + S3 dan SMTP sungguhan
HELPDESK_DATABASE_URL=… sh smoke.sh                              # binary sungguhan + curl
```

- Tes yang butuh database membuat schema sendiri (`hd_flow`, `hd_rls`, `hd_live`,
  `hd_eval`, …) dan tidak menyentuh data lain. PostgreSQL-nya harus punya pgvector.
- `openai_test.sur` menguji adapter OpenAI terhadap mock dari `pkg.openai`, tanpa jaringan
  dan tanpa kunci.
- `live_test.sur` menjalankan server di port acak dan membuka WebSocket sungguhan sebagai
  agen dan pelanggan.
- Tanpa `PG_URL`, tes-tes itu tidak melakukan apa pun, jadi `suraes test` tetap hijau di
  laptop tanpa Postgres.
