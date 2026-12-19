# pantau

Program baris perintah untuk memantau situs web dan layanan. Ia memberi tahu saat ada yang
mati dan saat sudah hidup lagi, misalnya situs toko, API, atau port database. Satu file
binary, tanpa server tambahan. Riwayatnya disimpan di SQLite, dan alert dicetak atau
dikirim lewat email. Memakai package [`yaml`](../../yaml), [`sqlite`](../../sqlite), dan
[`smtp`](../../smtp).

- Butuh **suraes 0.4 atau lebih baru**.
- Bisa dijalankan dari cron atau CI (`pantau cek`, exit code 1 bila ada yang mati), atau
  sebagai proses yang terus berjalan (`pantau jalan`).

## Menjalankan

```sh
suraes build
./build/pantau cek           # satu putaran; exit 1 bila ada target yang mati
./build/pantau jalan         # cek setiap `interval` detik, alert hanya saat status berubah
./build/pantau laporan       # uptime, p50, dan p95 per target, 24 jam terakhir
./build/pantau laporan --hours 168 --config prod.yaml --db prod.db
```

Contoh keluaran `cek`:

```
  situs contoh             ok    212 ms  [UP]
  postgres lokal           FAIL  0 ms  [DOWN] cannot connect to 127.0.0.1:5432: Connection refused (os error 61)
```

Apa yang dipantau ditulis di [`pantau.yaml`](pantau.yaml):

```yaml
interval: 30          # detik antar putaran
timeout: 5            # batas waktu satu cek
failures: 2           # gagal berturut-turut sebelum dianggap mati

email:                # opsional; tanpa ini alert hanya dicetak
  smtp: smtp://127.0.0.1:1025?starttls=none
  from: Pantau <pantau@localhost>
  to: [ops@example.com]

targets:
  - name: situs contoh
    url: https://example.com/
    expect: 200                 # status yang diharapkan (default 200)
    contains: Example Domain    # teks yang harus ada di halaman (opsional)
  - name: postgres lokal
    tcp: 127.0.0.1:5432         # cukup bisa tersambung
```

Untuk mencoba email tanpa server sungguhan, jalankan Mailpit dari
[`../compose.yaml`](../compose.yaml), lalu buka kotak masuknya di http://127.0.0.1:8025.

## Struktur

```
pantau/
├── pantau.yaml
├── src/
│   ├── main.sur      # opsi (@derive(Args)) dan subcommand cek / jalan / laporan
│   ├── config.sur    # membaca dan memvalidasi YAML
│   ├── check.sur     # satu cek HTTP atau TCP; satu putaran, semua target sekaligus
│   ├── state.sur     # aturan naik/turun: fungsi murni, tanpa I/O
│   ├── monitor.sur   # merangkai: cek -> state -> simpan -> alert
│   ├── history.sur   # SQLite: hasil cek, status terakhir, ringkasan
│   └── alert.sur     # protocol Alerter: cetak, email, memori (untuk tes)
└── tests/
    ├── state_test.sur    # aturan dan validasi konfigurasi, tanpa jaringan
    └── monitor_test.sur  # server HTTP kecil di port bebas; turun, naik, restart
```

Struktur ini datar: satu file untuk satu peran. Bagian yang paling penting, yaitu kapan
target dianggap mati, ada di `state.sur` sebagai fungsi murni
`next(state, up, reason, failures) -> (State, Change?)`. Bagian itu dites tanpa jaringan
dan tanpa jam.

## Pola yang dipakai, dan alasannya

| Pola | Di mana | Kenapa |
|---|---|---|
| **Inti murni, kulit I/O** | `state.sur` vs `monitor.sur` | Aturannya ("mati setelah N gagal berturut-turut, hidup lagi pada sukses pertama, alert hanya saat berubah") mudah dites dan dibaca. `Monitor` hanya merangkai |
| **Jangan alert untuk satu kedipan** | `failures` | Satu timeout belum berarti mati. Alert yang terlalu sering membuat orang berhenti membacanya |
| **Alert pada perubahan, bukan pada keadaan** | `next` | Target yang mati selama satu jam menghasilkan satu email, bukan 120 |
| **Cek paralel dengan batas waktu** | `check.round` | Setiap target punya task sendiri di dalam `scope`. Target yang lambat hanya memakai timeout-nya sendiri, dan satu putaran tidak lebih lama dari target paling lambat |
| **Status disimpan** | tabel `states` | Setelah restart atau deploy, `pantau` ingat target mana yang sedang mati, jadi tidak ada alert "DOWN" kedua |
| **Gagal alert tidak menghentikan pemantauan** | `Monitor.once` | Bila SMTP mati, error dicatat dan putaran berikutnya tetap berjalan |
| **Protocol untuk yang punya beberapa implementasi** | `Alerter` | Cetak, email, dan memori untuk tes. Penyimpanan cukup class, karena hanya ada SQLite |
| **Exit code untuk otomasi** | `cek` | Cron, CI, atau health check container cukup melihat exit code |
| **Validasi konfigurasi di awal** | `config.check` | Nama ganda, target tanpa `url`/`tcp`, atau `interval` 0 ditolak sebelum mulai, dengan pesan yang menyebut target mana yang salah |

## Tes

```sh
suraes test     # aturan, konfigurasi, dan putaran sungguhan terhadap server tes
sh smoke.sh     # build, memantau ../hello, lalu mematikannya dan menunggu alert
```

## Mengembangkan

- **Notifikasi lain** (Slack, Telegram, webhook): tambahkan class baru yang memenuhi
  `Alerter`, misalnya dengan `std.http.post`.
- **Dijalankan sebagai layanan**: `pantau jalan` di systemd atau container, dengan
  `--db` di volume yang persisten.
- **Halaman status**: baca tabel `states` dan `checks` dari web app. SQLite dalam mode WAL
  aman dibaca saat `pantau` sedang menulis.
