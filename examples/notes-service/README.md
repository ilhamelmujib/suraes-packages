# notes-service

Contoh REST API kecil tapi lengkap: catatan pribadi dengan akun, login, cache, dan `POST`
yang aman dikirim ulang (idempotency key).
Contoh ini memakai enam package resmi sekaligus, yaitu [`web`](../../web),
[`sqlite`](../../sqlite) atau [`postgres`](../../postgres), [`redis`](../../redis),
[`jwt`](../../jwt), dan [`yaml`](../../yaml). Tujuannya bukan aplikasi catatannya,
melainkan **cara menyusun proyek suraes**: di mana SQL ditaruh, di mana aturan bisnis,
bagaimana error menjadi status HTTP, dan bagaimana semuanya dites.

- Butuh **suraes 0.4 atau lebih baru** (`suraes = ">=0.4"`).
- Untuk belajar dan sebagai titik awal, **bukan** produk siap pakai.

## Menjalankan

Mode pengembangan memakai SQLite di file `notes.db`, tanpa cache. Tidak perlu server lain:

```sh
suraes run
```

```sh
# daftar, lalu login (jawabannya berisi token)
curl -X POST localhost:8080/api/auth/register -d '{"email": "ana@example.com", "password": "rahasia123"}'
curl -X POST localhost:8080/api/auth/login    -d '{"email": "ana@example.com", "password": "rahasia123"}'
TOKEN=…   # dari jawaban login

curl -X POST localhost:8080/api/notes -H "authorization: Bearer $TOKEN" -d '{"title": "beli susu"}'
curl localhost:8080/api/notes -H "authorization: Bearer $TOKEN"
curl -X PATCH localhost:8080/api/notes/1 -H "authorization: Bearer $TOKEN" -d '{"done": true}'
curl -X DELETE localhost:8080/api/notes/1 -H "authorization: Bearer $TOKEN"
```

Mode produksi memakai PostgreSQL dan Redis. Secret selalu diambil dari environment:

```sh
NOTES_DATABASE_URL=postgres://notes:notes@127.0.0.1:5432/notes \
NOTES_JWT_SECRET="$(openssl rand -hex 32)" \
suraes run -- --config config.production.yaml
```

## API

| Method | Path | Jawaban |
|---|---|---|
| `GET` | `/api/health` | `200 {"status":"ok"}` |
| `POST` | `/api/auth/register` | `201` profil · `409` e-mail sudah dipakai · `422` input salah |
| `POST` | `/api/auth/login` | `200 {token, expiresAt, user}` · `401` |
| `GET` | `/api/notes?limit=20&offset=0` | `200 {items, limit, offset}`, terbaru dulu |
| `POST` | `/api/notes` | `201` catatan + header `Location` · `422`. Header `Idempotency-Key` opsional (lihat di bawah) |
| `GET` | `/api/notes/:id` | `200` · `404` |
| `PATCH` | `/api/notes/:id` | `200`; hanya field yang dikirim yang berubah |
| `DELETE` | `/api/notes/:id` | `204` · `404` |

Semua route `/api/notes` butuh `Authorization: Bearer <token>`. Setiap error berbentuk
`{"error": "…"}`. Catatan milik orang lain dijawab `404`, bukan `403`, supaya keberadaannya
tidak bocor.

### Request yang dikirim dua kali

Client di jaringan seluler sering mengirim ulang `POST` yang tidak sempat dijawab. Tanpa
perlindungan, hasilnya dua catatan. Dengan header `Idempotency-Key`, ulangan itu aman:

```sh
curl -X POST localhost:8080/api/notes -H "authorization: Bearer $TOKEN" \
     -H "idempotency-key: 7f3a…" -d '{"title": "bayar listrik"}'
```

| Kasus | Jawaban |
|---|---|
| Key baru | Request dijalankan; jawabannya disimpan sehari |
| Key yang sama, request yang sama | Jawaban pertama dikirim lagi, plus header `Idempotent-Replayed: true`; tidak ada yang dijalankan ulang |
| Key yang sama, isi berbeda | `422` |
| Key yang sama, request pertama masih berjalan | `409` |
| Request pertama gagal (`4xx` dari validasi, `5xx`) | Tidak disimpan, jadi boleh dikirim lagi dengan key yang sama |

Aturannya mengikuti Stripe: key milik satu user, maksimal 255 karakter, dan berlaku 24 jam.
"Request yang sama" berarti method, path, dan body-nya sama (hash SHA-256). Key disimpan di
**database** (tabel `idempotency_keys`), bukan di memori proses, supaya tetap benar ketika
service berjalan di beberapa instance. Key diklaim dengan `insert … on conflict do nothing`
sebelum request dijalankan, sehingga dua request yang tiba bersamaan tidak bisa sama-sama
lolos. Kodenya ada di `idempotent` di `api/middleware.sur`, dan `KeyRepo` di `repo/`.

## Struktur

```
notes-service/
├── suraes.toml               # dependency
├── config.yaml               # pengembangan: SQLite, tanpa cache
├── config.production.yaml    # produksi: PostgreSQL + Redis; secret dari env
├── migrations/{sqlite,postgres}/
├── smoke.sh                  # menjalankan service dan mengetes satu sesi dengan curl
├── src/
│   ├── main.sur              # composition root: baca config, pilih adapter, rakit, serve
│   ├── config.sur            # struct Config: YAML, lalu env NOTES_*
│   ├── domain/               # tipe dan aturan; tanpa I/O
│   ├── repo/                 # protocol penyimpanan + adapter sqlite, postgres, memory
│   ├── cache/                # protocol Cache + Redis / NoCache
│   ├── service/              # use case: aturan, cache, repository; tanpa HTTP
│   └── api/                  # route, middleware, error → status HTTP; tanpa SQL
└── tests/
```

Dependency hanya mengalir satu arah: `api → service → domain`. Service hanya mengenal
**protocol** (`any NoteRepo`, `any Cache`), tidak pernah adapternya. Hanya `main.sur` yang
tahu database dan cache apa yang dipakai.

**Ini satu pilihan, bukan aturan.** Aplikasi yang lebih kecil cukup memakai beberapa file
datar per fitur (`notes.sur`, `store.sur`, `app.sur`). Pisahkan folder ketika ada alasan:
saat fitur bertambah, atau saat ada lebih dari satu implementasi yang perlu ditukar.

## Pola yang dipakai, dan alasannya

| Pola | Di mana | Kenapa |
|---|---|---|
| **Protocol hanya di batas I/O** | `repo/repo.sur`, `cache/cache.sur` | Hanya bagian yang memang berganti implementasi (SQLite/Postgres/memory, Redis/tanpa cache) yang diberi protocol. Service biasa cukup class biasa |
| **Repository** | `repo/` | Semua SQL di satu tempat. `@derive(Record)` mengisi struct **berdasarkan nama kolom**, jadi kolom `owner_id` diberi alias `as "ownerId"` |
| **Service layer** | `service/` | Satu method mewakili satu use case. Handler cukup membaca request, memanggil service, lalu menulis jawaban |
| **Error terpusat** | `domain/errors.sur`, `api/errors.sur` | Service mengembalikan `AppError` (`notFound`, `invalid`, …). Hanya `api/errors.sur` yang tahu statusnya. Error `internal` (SQL, jaringan) menjadi `500` tanpa pesan, sehingga detail database tidak bocor |
| **Composition root** | `main.sur` | Dependency dirakit dengan konstruktor biasa, tanpa container DI |
| **Cache-aside** | `service/notes.sur` | Baca cache dulu; kalau tidak ada, ambil dari database lalu isi cache. Ubah atau hapus menghapus key-nya. Cache yang gagal dianggap tidak ada, jadi Redis yang mati tidak menjatuhkan request |
| **Config dari env** | `config.sur` | YAML untuk nilai bawaan, env `NOTES_*` untuk tiap mesin dan untuk secret. Service menolak start kalau secret JWT kurang dari 32 karakter |
| **Idempotency key** | `api/middleware.sur`, `repo/` | Middleware, karena yang diputar ulang adalah jawaban HTTP. Penyimpanannya lewat repository, karena harus dibagi antar-instance dan dites seperti SQL lainnya |
| **Password dan token** | `service/auth.sur` | `crypto.hashPassword` (PBKDF2) dan JWT HS256 dengan `exp`. Login menjawab sama untuk e-mail tak dikenal dan password salah |

## Tes

```sh
suraes test                                       # tanpa server apa pun
PG_URL=postgres://user:pass@127.0.0.1:5432/db suraes test   # + adapter PostgreSQL
sh smoke.sh                                       # jalankan service, satu sesi lewat curl
```

| File | Yang dites | Dengan |
|---|---|---|
| `tests/service_test.sur` | Aturan, kepemilikan catatan, cache-aside, register/login/token | Repository in-memory dan cache palsu yang menghitung hit |
| `tests/api_test.sur` | Route, auth, JSON, status error, `Idempotency-Key` | `app.handle(web.request(...))`, tanpa socket |
| `tests/repo_test.sur` | **Satu kontrak** yang dijalankan ke setiap adapter | Memory, SQLite di file sungguhan, PostgreSQL bila `PG_URL` di-set (dalam schema sendiri) |

Logika bisnis dites dengan implementasi palsu yang cepat, sedangkan SQL selalu dites
terhadap database sungguhan. Setiap tes suraes juga memeriksa **kebocoran memori**: tes
yang meninggalkan nilai tak terbebaskan langsung gagal.

Di CI, [`.ci/examples.sh`](../../.ci/examples.sh) menjalankan semua ini untuk setiap
contoh, termasuk `smoke.sh` terhadap SQLite dan terhadap PostgreSQL + Redis.

## Menambah fitur

Misalnya tag pada catatan:

1. **domain**: tipe `Tag` dan aturannya di `domain/`.
2. **migrasi**: `004_tags.up.sql` di kedua folder `migrations/`.
3. **repo**: method baru di protocol `NoteRepo`, lalu implementasinya di ketiga adapter.
   Tambahkan kasusnya ke `contract` di `tests/repo_test.sur`, sehingga ketiganya ikut dites.
4. **service**: use case-nya di `service/notes.sur`, dengan tes di `tests/service_test.sur`.
5. **api**: route di `api/note_routes.sur`. Kalau ada error baru, petakan statusnya di
   `api/errors.sur`.

## Konfigurasi

| Kunci YAML | Env | Bawaan |
|---|---|---|
| `addr` | `NOTES_ADDR` | `127.0.0.1:8080` |
| `database.url` | `NOTES_DATABASE_URL` | `sqlite:notes.db`; atau `postgres://…` |
| `database.pool` | | `8` |
| `cache.url` | `NOTES_CACHE_URL` | `""` (tanpa cache); atau `redis://…` |
| `cache.ttl` | | `60` detik |
| `auth.secret` | `NOTES_JWT_SECRET` | wajib, minimal 32 karakter |
| `auth.ttl` | | `3600` detik |
| `debug` | | `false`; `true` mengirim pesan error 500 ke client |

Di proyek Anda sendiri, `suraes add web` (dan package lain) menulis dependency dalam bentuk
git. Contoh ini membacanya langsung dari folder package di repositori ini.
