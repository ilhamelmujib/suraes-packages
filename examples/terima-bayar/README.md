# terima-bayar

Layanan yang menerima webhook pembayaran dari payment gateway. Ia memperbarui status
pesanan, lalu mengabari layanan lain (gudang, email, akuntansi) lewat NATS JetStream.
Webhook pembayaran itu sulit karena datangnya bisa terlambat, dua kali, tidak berurutan,
atau dipalsukan, sementara uang tidak boleh hilang atau terhitung dua kali. Contoh ini
menunjukkan cara menanganinya. Memakai package [`web`](../../web),
[`postgres`](../../postgres), dan [`nats`](../../nats).

- Butuh **suraes 0.4 atau lebih baru**, PostgreSQL, dan (opsional) NATS dengan JetStream.
- Gateway-nya fiktif. Format tanda tangannya mengikuti
  [Standard Webhooks](https://www.standardwebhooks.com), spesifikasi terbuka yang dipakai
  banyak penyedia. Untuk gateway sungguhan, sesuaikan `signature.sur` dan `payment.decode`
  dengan dokumentasinya. Polanya tetap sama.

## Alurnya

```
gateway ──POST /webhooks/pembayaran──▶ terima-bayar ──▶ PostgreSQL, satu transaksi:
          webhook-id, -timestamp,       cek tanda        1. webhook_events (id unik)
          -signature                    tangan           2. orders (status baru)
          ◀── 200 {"outcome":"paid"}                     3. outbox (kabar untuk yang lain)
                                                                │
                                        relay ◀─────────────────┘  for update skip locked
                                          │ Nats-Msg-Id = outbox-<id>
                                          ▼
                                   JetStream "PEMBAYARAN"  ──▶ gudang, email, akuntansi…
                                   pembayaran.paid / .refunded / .review / …
```

## Menjalankan

```sh
docker compose -f ../compose.yaml up -d postgres nats
export TERIMA_DATABASE_URL=postgres://postgres@127.0.0.1:5432/postgres
export TERIMA_WEBHOOK_SECRET=whsec_c2VjcmV0LWRhcmktZGFzaGJvYXJkLWdhdGV3YXk=
export NATS_URL=nats://127.0.0.1:4222     # tanpa ini, kabar hanya dicetak

suraes build
./build/terima_bayar pesanan INV-1001 150000   # pesanan dari checkout toko
./build/terima_bayar &                          # serve: endpoint webhook + relay
./build/terima_bayar dengar &                   # layanan lain yang mendengarkan
./build/terima_bayar kirim http://127.0.0.1:8090/webhooks/pembayaran INV-1001 150000
```

`kirim` berperan sebagai gateway. Ia mengirim lima webhook bertanda tangan, dengan
cara yang biasa dilakukan gateway sungguhan:

```
the payment: payment.succeeded msg_3f2a_1 -> 200 {"outcome":"paid"}
the gateway sends it again: payment.succeeded msg_3f2a_1 -> 200 {"outcome":"duplicate"}
an older attempt, late: payment.failed msg_3f2a_0 -> 200 {"outcome":"ignored: late: the order is paid"}
a forged refund: refund.succeeded msg_3f2a_x -> 401 {"error":"no signature matches"}
the refund: refund.succeeded msg_3f2a_2 -> 200 {"outcome":"refunded"}
```

Lalu `dengar` mencetak dua kabar, `pembayaran.paid` dan `pembayaran.refunded`. Satu
event bisa juga dikirim sendirian:
`kirim URL INV-1001 150000 payment.expired`.

| Perintah | Untuk |
|---|---|
| `serve` (default) | Endpoint webhook, `GET /orders/:id`, `GET /health`, dan relay (kecuali `TERIMA_RELAY=off`) |
| `relay` | Hanya relay. Boleh dijalankan beberapa, karena tidak pernah mengambil baris yang sama |
| `migrate` | Memperbarui tabel lalu berhenti (langkah deploy) |
| `pesanan INV JUMLAH` | Pesanan baru yang menunggu pembayaran |
| `kirim URL INV JUMLAH [TIPE]` | Menjadi gateway: skenario demo, atau satu event |
| `dengar [--nama N] [--subjek S] [--batas N]` | Consumer durable: mencetak kabar lalu ack |
| `mati` | Daftar dead letter di outbox |
| `ulang [ID]` | Mengirim ulang dead letter (tanpa ID: semuanya) |

## Struktur

```
terima-bayar/
├── migrations/001_payments.up.sql   # orders, webhook_events, outbox
├── src/
│   ├── main.sur        # subcommand
│   ├── config.sur      # dari environment saja
│   ├── signature.sur   # Standard Webhooks: sign, verify; fungsi murni
│   ├── payment.sur     # aturan: event apa mengubah pesanan menjadi apa; fungsi murni
│   ├── store.sur       # semua SQL; receive = satu transaksi
│   ├── outbox.sur      # antrean outbox: claim, sent, failed, dead, revive
│   ├── relay.sur       # outbox -> publisher, dengan retry dan dead letter
│   ├── publisher.sur   # protocol Publisher: NATS, cetak, memori (tes)
│   ├── app.sur         # route HTTP
│   ├── kirim.sur       # gateway palsu, untuk mencoba dan smoke test
│   └── testkit.sur     # bantuan tes: skema baru, request bertanda tangan
└── tests/
    ├── signature_test.sur  # test vector dari spesifikasinya, replay, rotasi secret
    ├── payment_test.sur    # setiap urutan event, tanpa database
    ├── webhook_test.sur    # PostgreSQL: duplikat, 20 kiriman sekaligus, ditolak
    └── relay_test.sur      # retry, dead letter, ulang; JetStream menyimpan sekali
```

Strukturnya datar seperti [pantau](../pantau) dan [toko-mcp](../toko-mcp). Bagian yang
paling sering salah (tanda tangan dan aturan status) berupa fungsi murni yang dites tanpa
database.

## Pola yang dipakai, dan alasannya

| Pola | Di mana | Kenapa |
|---|---|---|
| **Cek tanda tangan atas byte mentah** | `app.receive` | Tanda tangan dihitung dari body persis seperti yang datang. Mendecode JSON lalu meng-encode-nya lagi mengubah spasi dan urutan, sehingga tanda tangannya tidak cocok lagi |
| **Bandingkan dalam waktu konstan** | `crypto.equal` | Dengan `==`, lama perbandingan membocorkan berapa byte tebakan yang benar |
| **Batas waktu ±5 menit** | `TOLERANCE` | Request yang direkam lalu dikirim ulang ditolak walaupun tanda tangannya utuh |
| **Idempotent lewat `webhook-id`** | `webhook_events` + `on conflict do nothing` | Gateway mengirim ulang bila tidak mendapat 2xx. Kiriman kedua tidak mengubah apa pun. Yang menjaga adalah `unique` di database, bukan cek sebelumnya, sehingga dua kiriman bersamaan pun aman (dites dengan 20 sekaligus) |
| **Status sebagai state machine** | `payment.decide` | Event yang terlambat (gagal setelah lunas) diabaikan dan dicatat. Uang yang tidak jelas pemiliknya (jumlah beda, bayar setelah kedaluwarsa, bayar dua kali) masuk `review` untuk ditangani manusia, tidak ditebak |
| **Kunci per pesanan** | `select … for update` | Dua event berbeda untuk satu pesanan diproses bergantian, tidak saling menimpa |
| **Transactional outbox** | `store.receive` | Perubahan pesanan dan kabarnya ditulis dalam satu transaksi. Tidak mungkin pesanan lunas tetapi gudang tidak pernah dikabari, atau sebaliknya |
| **Jawab cepat, kirim belakangan** | handler tidak memanggil NATS | Gateway mendapat 200 dalam hitungan milidetik. Bila NATS mati, pembayaran tetap diterima dan outbox menunggu (dicoba: NATS dimatikan, webhook tetap 200, relay mengirim setelah NATS hidup) |
| **Status HTTP yang memberi tahu gateway** | `app.receive` | 2xx: jangan kirim ulang, termasuk untuk duplikat dan event yang diabaikan. 401/400: ada yang salah, perlu dilihat. 5xx: coba lagi nanti |
| **Dedup di broker** | `Nats-Msg-Id = outbox-<id>` | Bila relay mati setelah publish tetapi sebelum menandai baris terkirim, ia akan publish ulang. JetStream mengenali id-nya dan menyimpan satu salinan (dalam *duplicate window*, default 2 menit) |
| **Retry, lalu dead letter** | `relay.sur` | Backoff 2, 4, 8 … detik, maksimal 5 menit. Setelah 8 kali gagal, baris menjadi dead letter dan tidak dicoba terus. `mati` menampilkannya, `ulang` mengirimnya lagi |
| **Consumer juga idempotent** | `dengar` | JetStream menjamin *at-least-once*: pesan yang belum di-ack dikirim lagi. Field `event` membedakan satu perubahan dari yang lain |

### Kenapa ada broker di sini, padahal helpdesk tidak memakainya?

[helpdesk](../helpdesk) memakai antrean di tabel PostgreSQL. Pekerjaannya (email,
thumbnail) dikerjakan oleh program itu sendiri, jadi tabel `jobs` sudah cukup dan tidak
perlu server tambahan. Di sini, yang perlu tahu bahwa pesanan sudah lunas adalah
**layanan lain**: gudang, email, akuntansi, analitik. Jumlahnya bertambah tanpa
terima-bayar perlu diubah. Itulah gunanya broker: satu publish, banyak consumer, dan
masing-masing punya posisi baca sendiri (consumer durable). Outbox tetap dipakai, karena
broker tidak bisa ikut dalam transaksi database.

## Tes

```sh
suraes test                                   # tanda tangan dan aturan (tanpa server)
PG_URL=postgres://… NATS_URL=nats://… suraes test   # + PostgreSQL dan JetStream
TERIMA_DATABASE_URL=postgres://… NATS_URL=nats://… sh smoke.sh
```

## Sebelum dipakai sungguhan

- **HTTPS** di depan (Caddy, seperti di [helpdesk/deploy](../helpdesk/deploy)), dan
  secret dari secret manager.
- **Rotasi secret**: gateway mengirim dua tanda tangan selama masa rotasi, dan `verify`
  menerima salah satunya. Untuk menerima secret lama dan baru sekaligus di sisi ini,
  coba kedua key.
- **Rekonsiliasi**: webhook bisa tidak pernah datang. Jalankan job berkala yang menanyakan
  status pesanan `pending` yang sudah lama ke API gateway.
- **`/orders/:id`** di sini tanpa autentikasi. Batasi ke jaringan internal, atau
  tambahkan token seperti di helpdesk.
