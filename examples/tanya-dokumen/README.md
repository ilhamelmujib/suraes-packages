# tanya-dokumen

Tanya-jawab atas dokumen sendiri (RAG, *retrieval-augmented generation*). Sistem mencari
bagian dokumen yang relevan, lalu model bahasa menulis jawaban dari bagian itu saja. Jawaban
di-stream ke browser kata demi kata. Pertanyaan yang tidak bisa dijawab dari dokumen ditolak,
bukan ditebak. Dokumen contohnya adalah pusat bantuan sebuah toko online: pengiriman, retur,
pembayaran, dan akun.

Package yang dipakai: [`web`](../../web), [`openai`](../../openai), dan
[`postgres`](../../postgres) dengan pgvector.

- Butuh **suraes 0.4 atau lebih baru**.
- **Jalan offline tanpa API key.** Mode bawaannya memakai model palsu dan penyimpanan di
  memori.
- Untuk belajar dan demo, **bukan** untuk data produksi: tidak ada autentikasi, dan siapa
  pun bisa menambah dokumen.

## Menjalankan

```sh
suraes run          # model palsu, penyimpanan di memori
```

Buka http://127.0.0.1:8080 lalu tanyakan *"Berapa hari batas waktu retur?"*. Atau lewat curl:

```sh
curl -X POST localhost:8080/api/ask -d '{"question": "Apakah bisa cicilan 0%?"}'
curl -N "localhost:8080/api/ask/stream?q=Kapan%20dana%20pengembalian%20masuk%3F"
curl -X POST localhost:8080/api/documents -d '{"name": "jam.md", "text": "# Jam buka\n\nSetiap hari 09.00–21.00 WIB."}'
```

Dengan model sungguhan dan PostgreSQL:

```sh
docker compose -f ../compose.yaml up -d postgres    # image pgvector/pgvector:pg17
TANYA_LLM=openai OPENAI_API_KEY=sk-… \
TANYA_DATABASE_URL=postgres://postgres@127.0.0.1:5432/postgres \
suraes run
```

Server lain yang memakai API OpenAI juga bisa dipakai, misalnya Ollama, llama.cpp, vLLM, atau
`suraes serve`. Caranya dengan `OPENAI_BASE_URL=http://127.0.0.1:11434/v1`, plus
`TANYA_CHAT_MODEL` dan `TANYA_EMBED_MODEL`. Model embedding-nya harus mendukung
`dimensions=256`. Kalau tidak, ubah `DIM` dan `vector(256)` di migrasi.

| Env | Bawaan | |
|---|---|---|
| `TANYA_ADDR` | `127.0.0.1:8080` | |
| `TANYA_LLM` | `fake` | `fake` atau `openai` |
| `TANYA_DATABASE_URL` | kosong: memori | `postgres://…` (butuh pgvector) |
| `TANYA_CHAT_MODEL`, `TANYA_EMBED_MODEL` | `gpt-4o-mini`, `text-embedding-3-small` | |
| `TANYA_MIN_SCORE` | `0.15` (palsu), `0.3` (openai) | Kemiripan minimum agar pertanyaan dianggap bisa dijawab |
| `TANYA_DOCS` | `docs` | Dimuat saat start bila penyimpanan masih kosong |

## API

| Method | Path | Jawaban |
|---|---|---|
| `GET` | `/` | Halaman tanya-jawab |
| `GET` | `/api/documents` | `[{name, chunks}]` |
| `POST` | `/api/documents` | `{name, text}` (Markdown) → `201 {name, chunks}`; dokumen bernama sama diganti |
| `POST` | `/api/ask` | `{question}` → `{text, answered, sources}` |
| `GET` | `/api/ask/stream?q=…` | Server-sent events: `sources`, lalu beberapa `piece` (string JSON), lalu `done` (`true`/`false`) |

## Cara kerjanya

1. **Potong.** Setiap dokumen dipotong per bagian `##` (`chunk.sur`). Setiap potongan diawali
   judul dokumen dan judul bagiannya, supaya tetap jelas konteksnya ketika ditemukan sendirian.
2. **Embed.** Setiap potongan diubah menjadi vektor 256 angka. Dua teks dengan makna serupa
   punya vektor yang searah.
3. **Cari (hibrida).** Pertanyaan dicari dengan dua cara:
   - vektor terdekat (pgvector `<=>`, indeks HNSW), yang menemukan parafrasa;
   - kata kunci (`tsvector`, indeks GIN), yang menemukan nama, angka, dan kode yang kabur di
     vektor.

   Kedua peringkat digabung dengan *reciprocal rank fusion* (`rag.sur`).
4. **Tolak bila jauh.** Bila potongan terdekat kemiripannya di bawah `TANYA_MIN_SCORE`,
   jawabannya "tidak menemukan", dan model tidak dipanggil sama sekali.
5. **Tulis.** Model menerima potongan-potongan itu dengan instruksi untuk menjawab hanya dari
   dokumen dan menyebut sumbernya. Jawabannya di-stream lewat SSE.

### Model palsu

`FakeLlm` (`llm.sur`) membuat vektor dari kata-kata teks. Setiap kata jatuh ke salah satu dari
256 angka, jadi teks yang berbagi kata saling dekat. Jawabannya adalah kalimat dari potongan
yang paling banyak berbagi kata dengan pertanyaan. Model ini menemukan dokumen **lewat kata,
bukan makna**, sehingga parafrasa tanpa kata yang sama tidak akan ketemu. Model sungguhan bisa.
Meski begitu, model palsu cukup untuk tes, CI, dan demo tanpa jaringan, dan hasilnya selalu
sama.

### Eval set

`eval/questions.tsv` berisi 16 pertanyaan: 13 yang jawabannya ada di dokumen dan 3 yang tidak.
`tests/eval_test.sur` memeriksa dua hal: setiap pertanyaan yang bisa dijawab menemukan
dokumennya, dan setiap pertanyaan lain ditolak. Ambang `0.15` dipilih dari sini. Dengan model
palsu, pertanyaan yang tidak bisa dijawab paling tinggi 0,11, dan yang bisa dijawab paling
rendah 0,19. **Ukur lagi dengan model dan dokumen Anda sendiri sebelum memakai angka mana pun.**
Tambahkan pertanyaan ke file itu setiap kali menemukan jawaban yang salah.

## Struktur

```
tanya-dokumen/
├── docs/                    # dokumen contoh (Markdown)
├── eval/questions.tsv       # eval set
├── migrations/              # pgvector: documents, chunks (vector(256), tsvector)
├── src/
│   ├── main.sur             # pilih model dan penyimpanan dari env, muat docs/, serve
│   ├── app.sur              # route, SSE, halaman
│   ├── rag.sur              # potong → embed → cari hibrida → tolak atau tulis
│   ├── llm.sur              # protocol Llm + FakeLlm
│   ├── openai_llm.sur       # Llm lewat pkg.openai
│   ├── store.sur            # protocol Store + MemoryStore
│   ├── pg_store.sur         # Store di PostgreSQL + pgvector
│   ├── chunk.sur, words.sur, vectors.sur
└── tests/
```

`protocol` hanya ada di dua tempat yang memang punya dua implementasi: model (`Llm`: palsu atau
OpenAI) dan penyimpanan (`Store`: memori atau Postgres). Bagian lain berupa fungsi biasa.

## Tes

```sh
suraes test                                                  # tanpa jaringan dan tanpa server
PG_URL=postgres://user:pass@127.0.0.1:5432/db suraes test    # + kontrak Store di pgvector
sh smoke.sh                                                  # jalankan, lalu cek dengan curl
```

| File | Yang dites |
|---|---|
| `tests/eval_test.sur` | Eval set: retrieval dan penolakan |
| `tests/store_test.sur` | **Satu kontrak** untuk setiap `Store`: memori, dan Postgres bila `PG_URL` di-set |
| `tests/openai_test.sur` | Adapter OpenAI terhadap server tiruan dari `pkg.openai` (embedding dan stream) |
| `tests/api_test.sur` | Route lewat `app.handle`, tanpa socket |
| `tests/parts_test.sur` | Kata, vektor, pemotongan dokumen |
