# hello

Program web terkecil yang tetap disusun dengan benar: satu app, dua route, tiga tes. Mulai
dari sini kalau baru pertama kali memakai suraes dengan package [`web`](../../web).

- Butuh **suraes 0.3 atau lebih baru** (`suraes = ">=0.3"`).
- Satu-satunya dependensi adalah `web`. Tidak perlu database atau server lain.

## Menjalankan

```sh
suraes run
```

```sh
curl localhost:8080/            # Halo, dunia!
curl localhost:8080/hello/Ana   # {"message":"Halo, Ana!"}
```

Alamatnya bisa diganti lewat environment: `HELLO_ADDR=0.0.0.0:3000 suraes run`.

## Tes

```sh
suraes test      # memanggil route tanpa membuka port
sh smoke.sh      # build, jalankan, lalu cek dengan curl seperti pengguna sungguhan
```

## Isinya

```
hello/
├── suraes.toml          # nama proyek, versi suraes minimum, dependensi
├── src/
│   ├── main.sur         # baca alamat, lalu listen
│   └── app.sur          # build() -> web.App: semua route
├── tests/
│   └── app_test.sur     # app.build().handle(web.request(...))
└── smoke.sh
```

Ada satu keputusan di sini yang layak ditiru, bahkan untuk program sekecil ini:
**`main.sur` dibuat tipis.** Route dirakit di `app.build()`, yang mengembalikan `web.App`
tanpa membuka socket. Karena itu tes cukup memanggil `app.handle(web.request("GET", "/"))`:
cepat, tanpa port, dan tanpa `sleep`. `main` hanya membaca konfigurasi lalu memanggil
`listen`. Ketika aplikasinya tumbuh, `build` akan menerima dependensinya (database, cache)
sebagai argumen, dan `main` menjadi satu-satunya tempat yang memilihnya. Begitulah
[notes-service](../notes-service) disusun.

## Membuat proyek sendiri

```sh
suraes new halo
cd halo
suraes add web      # menulis dependensi git ke suraes.toml
```

Lalu salin `src/app.sur` dan `src/main.sur` dari sini. Di repositori ini `suraes.toml`
memakai `path = "../../web"` supaya contoh selalu dites dengan kode package terbaru. Di
proyekmu, `suraes add` menulis bentuk git yang dikunci ke satu tag.

## Selanjutnya

- [Cookbook](../README.md#cookbook): satu resep untuk setiap package.
- [notes-service](../notes-service): API lengkap dengan akun, database, cache, dan tes.
