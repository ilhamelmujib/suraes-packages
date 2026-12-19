# toko-mcp

Server [MCP](https://modelcontextprotocol.io) untuk sebuah toko online. Model AI (Claude
Code, IDE, atau agen buatan sendiri) bisa mengecek pesanan, mencari produk, membaca
kebijakan toko, dan mengajukan retur. Data contohnya toko kecil Indonesia: kaos, batik,
sepatu, kopi Gayo. Dipakai package [`mcp`](../../mcp) dan [`sqlite`](../../sqlite).

- Butuh **suraes 0.4 atau lebih baru**.
- Tanpa server lain. Database SQLite dibuat dan diisi sendiri saat pertama jalan.
- Untuk belajar dan demo, **bukan** untuk data toko sungguhan: tidak ada autentikasi.

## Menjalankan

Lewat stdio, untuk klien di mesin yang sama:

```sh
suraes build
claude mcp add toko -- "$PWD/build/toko_mcp" --db "$PWD/toko.db"
```

Lalu tanyakan ke Claude, misalnya *"Paket INV-1001 saya sudah sampai tapi sepatunya
kekecilan, bisa diretur?"*. Model akan memanggil `cek_pesanan`, membaca kebijakan retur,
lalu `ajukan_retur`.

Lewat HTTP (Streamable HTTP, endpoint `/mcp`):

```sh
suraes run -- --http 127.0.0.1:8080
# di terminal lain: klien contoh dari package mcp
cd ../../mcp && suraes run examples/client.sur -- http://127.0.0.1:8080/mcp
```

## Isi server

| Jenis | Nama | Untuk |
|---|---|---|
| Tool (read-only) | `cek_pesanan(nomor)` | Status, kurir, resi, isi, total, dan apakah masih bisa diretur. Hasilnya JSON terstruktur (`structuredContent` + output schema) |
| Tool (read-only) | `cari_produk(kata, batas)` | Produk yang namanya memuat semua kata; yang stoknya ada di atas |
| Tool | `ajukan_retur(nomor, alasan)` | Mencatat retur bila aturan membolehkan |
| Resource | `toko://kebijakan/retur`, `toko://kebijakan/pengiriman` | Kebijakan dalam Markdown, untuk dibaca model sebelum menjawab |
| Prompt | `balas_pelanggan(pesan)` | Menyusun balasan untuk pesan pelanggan |

Pesanan contoh: `INV-1001` (diterima 2 hari lalu, bisa diretur), `INV-1002` (dalam
pengiriman), `INV-1003` (menunggu pembayaran), `INV-1004` (diterima 25 hari lalu, lewat
batas retur). Tanggalnya dihitung dari hari database dibuat, jadi demonya selalu sama.

## Struktur

```
toko-mcp/
├── src/
│   ├── main.sur      # opsi baris perintah; stdio atau HTTP
│   ├── server.sur    # build(store) -> mcp.Server: tool, resource, prompt
│   ├── shop.sur      # tipe dan aturan (retur 7 hari, format rupiah); tanpa I/O
│   ├── store.sur     # semua SQL
│   ├── schema.sur    # migrasi + data contoh, di-compile ke dalam program
│   └── policy.sur    # teks kebijakan
└── tests/
    ├── shop_test.sur   # aturan, tanpa database
    └── tools_test.sur  # server di port bebas, dipanggil dengan klien MCP sungguhan
```

Struktur ini **datar**: satu file per peran, tanpa folder lapisan. Untuk program sebesar
ini, itulah yang direkomendasikan. Bandingkan dengan [notes-service](../notes-service), yang
memakai folder karena punya beberapa implementasi untuk setiap port.

## Pola yang dipakai, dan alasannya

| Pola | Di mana | Kenapa |
|---|---|---|
| **Tool = satu use case** | `server.sur` | Handler membaca argumen, memanggil store dan aturan, lalu menjawab. Aturan bisnis tidak ditulis di handler |
| **Error yang bisa dibaca model** | `ajukan_retur` | Penolakan dikembalikan sebagai `err(...)`, dan package menjadikannya hasil `isError`. Model melihat alasannya ("batas retur 7 hari") dan bisa menjelaskannya ke pelanggan. Ini sesuai spesifikasi MCP: error tool bukan error protokol |
| **Read-only ditandai** | `readOnly=true` | Klien bisa menjalankan tool baca tanpa minta izin, dan tetap meminta izin untuk tool yang mengubah data |
| **Output terstruktur** | `toolAs` | Tipe `OrderInfo` menjadi output schema. Klien program memakai JSON-nya, model membaca teksnya |
| **Aturan di database bila ada balapan** | `askReturn` | "Satu retur per pesanan" dijaga oleh `unique`, bukan hanya oleh cek sebelumnya, sehingga dua panggilan bersamaan tidak bisa sama-sama lolos |
| **Tanpa protocol** | `store.sur` | Hanya ada satu implementasi penyimpanan, jadi cukup class. Tes memakai SQLite sungguhan di file sementara |
| **Stdout hanya untuk MCP** | `main.sur` | Dalam mode stdio, apa pun yang dicetak ke stdout merusak protokol. Karena itu log hanya muncul di mode HTTP |
| **Migrasi di dalam program** | `schema.sur` | Klien MCP menjalankan server dari folder pilihannya sendiri, jadi server tidak boleh bergantung pada file di sebelahnya |

## Tes

```sh
suraes test     # aturan + server lewat HTTP dengan klien MCP
sh smoke.sh     # build, lalu satu sesi lewat stdio seperti Claude Code
```

## Selanjutnya

Tool `cek_pesanan` ini akan dipakai lagi di contoh besar (AI customer support): agen AI
menjawab pelanggan dengan memanggil server ini.
