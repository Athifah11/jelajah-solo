# Jelajah Solo

Portal Direktori & Berita Wisata Kota Surakarta berbasis **Python + Django** dengan arsitektur **MVT (Model–View–Template)**.

## Fitur

- Landing page dengan hero foto **Bundaran Gladag & Patung Slamet Riyadi**, pencarian cepat, 6 destinasi terbaru, dan cuplikan galeri.
- Direktori wisata dengan filter **kategori** + **kecamatan** dan pagination 6 item/halaman.
- Detail wisata lengkap (foto, alamat, harga, jam, fasilitas, deskripsi, Google Maps).
- CRUD wisata: tambah, edit, hapus (dengan halaman konfirmasi), proteksi login & kepemilikan (penulis/superuser).
- Pencarian memakai `Q` pada `nama_wisata`, `deskripsi`, `alamat`, dan `kecamatan`.
- Galeri foto dengan unggah untuk user login dan hapus untuk pengunggah/admin.
- Form kontak tersimpan ke database (`PesanKontak`).
- Registrasi, login, logout, dan dashboard pribadi.
- Notifikasi `django.contrib.messages` bergaya Bootstrap.
- Fallback placeholder estetik otomatis (gradasi & ikon berbeda per kartu) saat `foto`/`gambar` kosong.
- Admin site untuk keempat model, dan perintah `seed_wisata`.

## Struktur singkat

```text
jelajah_solo/            -> konfigurasi project (settings, urls, wsgi, asgi)
wisata/
  models.py              -> Kategori, Wisata, Galeri, PesanKontak
  views.py               -> semua view + data Tentang & tim (edit di sini)
  forms.py               -> ModelForm bergaya Bootstrap
  urls.py                -> rute dengan namespace "wisata"
  admin.py               -> pendaftaran model di admin
  management/commands/seed_wisata.py
  templates/             -> base.html, home.html, about.html, wisata/, dll.
  templatetags/          -> foto_wisata (fallback gambar) & dipisah
static/css/style.css     -> tema sogan + emas
static/js/main.js
static/img/              -> hero-solo.jpg (Gladag), rasamadu.jpg, lokananta.jpg, tumurun.jpg
media/                   -> upload gambar (wisata/ & galeri/)
db.sqlite3               -> database SQLite
```

## Menjalankan proyek

```bash
# 1. Instal dependensi
pip install -r requirements.txt

# 2. Buat tabel database
python manage.py makemigrations
python manage.py migrate

# 3. Isi data awal (admin + 6 kategori + 10 wisata 2026 + galeri)
python manage.py seed_wisata

# 4. Jalankan server
python manage.py runserver
```

Buka <http://127.0.0.1:8000/>.

### Akun admin default

| Username | Password     |
|----------|--------------|
| `admin`  | `admin123`   |

Akun admin dibuat hanya jika belum ada. Ganti password setelah login melalui admin panel untuk keperluan produksi.

## Data awal yang di-seed (operasional 2026)

1. Keraton Surakarta Hadiningrat — Pasar Kliwon
2. Pura Mangkunegaran — Banjarsari
3. Solo Safari — Jebres
4. Taman Balekambang — Banjarsari
5. Masjid Raya Sheikh Zayed Solo — Banjarsari
6. Kampung Batik Laweyan — Laweyan
7. Pasar Gede Hardjonagoro — Jebres
8. Tumurun Private Museum — Banjarsari
9. Lokananta Bloc — Laweyan
10. Rasamadu Heritage — Kartasura (Perbatasan Solo)

Dengan 10 destinasi, halaman daftar wisata otomatis memiliki **2 halaman** (6 item per halaman). Kecamatan `Kartasura (Perbatasan Solo)` ditambahkan sebagai opsi `choices` di `wisata/models.py` (migrasi `0003`). Seeder memakai `update_or_create` berdasarkan `nama_wisata`, sehingga data lama ikut terbarui tanpa duplikat.

Seeder aman dijalankan ulang (idempoten). **Rasamadu Heritage, Lokananta Bloc, dan Tumurun Private Museum** otomatis menyalin foto dari `static/img/` ke `media/wisata/` (menimpa foto lama). Untuk 7 destinasi lain, foto di `media/wisata/` dipertahankan. Jika berkas belum ada, perintah tetap berhasil dan kartu menampilkan placeholder unik. Nama berkas lokal yang dikenali seeder: `rasamadu.jpg`, `lokananta.jpg`, `tumurun.jpg`.

## Kustomisasi cepat

- **Nama & NIM tim pengembang**: edit `TIM_PENGEMBANG` di `wisata/views.py` (bagian paling atas). Saat ini: Liyana (`A710240113`) + 2 placeholder anggota yang tinggal diisi.
- **Akses admin cepat**: tautan "Admin Panel" tersedia di footer dan di dropdown akun untuk user staff/admin (`/admin/`).
- **Informasi kecamatan di halaman Tentang**: edit `KECAMATAN_INFO` di `wisata/views.py`.
- **Warna tema**: ubah variabel CSS di awal `static/css/style.css`.
- **Kontak pengelola**: edit blok footer di `wisata/templates/base.html` dan halaman `kontak.html`.

## Sumber gambar demo

Foto demo di `media/wisata/` dan `media/galeri/` diambil dari **Wikimedia Commons** dan digunakan untuk keperluan demo tugas. Kredit dan lisensi:

| File | Sumber | Lisensi / Penulis |
|------|--------|-------------------|
| `static/img/hero-solo.jpg` (background hero Bundaran Gladag & Patung Slamet Riyadi, 1920 px) | [Patung Slamet Riyadi di Kawasan Gladag](https://commons.wikimedia.org/wiki/File:Patung_Slamet_Riyadi_di_Kawasan_Gladag.jpg) | CC0 — Kiaryabagusadiwardana |
| `static/img/rasamadu.jpg` + `wisata/rasamadu-heritage.jpg` | [Pabrik Gula Colomadu - Sisi Belakang](https://commons.wikimedia.org/wiki/File:Pabrik_Gula_Colomadu_-_Sisi_Belakang.jpg) | CC BY-SA 4.0 — Pinerineks |
| `static/img/lokananta.jpg` + `wisata/lokananta-bloc.jpg` | [Koleksi piringan di Galeri Lokananta](https://commons.wikimedia.org/wiki/File:Koleksi_piringan_di_Galeri_Lokananta,_Surakarta.jpg) | CC BY 4.0 — Annidafattiya |
| `static/img/tumurun.jpg` + `wisata/tumurun-private-museum.jpg` | [Patung kontemporer "Christozen" (ilustrasi seni)](https://commons.wikimedia.org/wiki/File:Patung_Kontemporer_%22Christozen%22.jpg) | CC BY 4.0 — Tafiera |
| `wisata/keraton-surakarta-hadiningrat.jpg` | [Keraton Kasunanan Surakarta 08](https://commons.wikimedia.org/wiki/File:Keraton_Kasunanan_Surakarta_Hadiningrat,_Solo_08.jpg) | CC BY-SA 4.0 — FathanMuh |
| `wisata/pura-mangkunegaran.jpg` | [Mangkunegaran Palace Java351](https://commons.wikimedia.org/wiki/File:Mangkunegaran_Palace_Java351.jpg) | CC BY-SA 4.0 — Arabsalam |
| `wisata/solo-safari.jpg` | [Otter Solo Safari](https://commons.wikimedia.org/wiki/File:Otter_Solo_Safari_Zoo.jpg) | CC0 — Candramawa99 |
| `wisata/taman-balekambang.jpg` | [Balekambang Park - deer feeding](https://commons.wikimedia.org/wiki/File:Balekambang_Park_Surakarta_-_deer_feeding.jpg) | CC BY-SA 4.0 — Aisha Tanduk |
| `wisata/masjid-raya-sheikh-zayed-solo.jpg` | [Masjid Raya Sheikh Zayed](https://commons.wikimedia.org/wiki/File:Masjid_Raya_Sheikh_Zayed_Surakarta_9_Juni_2023.jpg) | CC BY-SA 3.0 — Dani Safa Adi Nugraha |
| `wisata/kampung-batik-laweyan.jpg` | [Becak Kampung Batik Laweyan](https://commons.wikimedia.org/wiki/File:Becak_Kampung_Batik_Laweyan.jpg) | CC BY-SA 4.0 — Herusutimbul |
| `wisata/pasar-gede-hardjonagoro.jpg` | [Fasad Pasar Gedhe](https://commons.wikimedia.org/wiki/File:The_front_facade_of_Pasar_Gedhe_Hardjonagoro_in_2019.jpg) | CC BY-SA 4.0 — Sam Hidayat |
| `galeri/keraton-surakarta.jpg` | [Keraton Kasunanan Surakarta 11](https://commons.wikimedia.org/wiki/File:Keraton_Kasunanan_Surakarta_Hadiningrat,_Solo_11.jpg) | CC BY-SA 4.0 — FathanMuh |
| `galeri/pura-mangkunegaran.jpg` | [Fountain statue, Mangkunegaran](https://commons.wikimedia.org/wiki/File:Fountain_statue,_Mangkunegaran_Palace,_Surakarta,_2016-10-09.jpg) | CC BY-SA 4.0 — Crisco 1492 |
| `galeri/solo-safari.jpg` | [Siamang Solo Safari](https://commons.wikimedia.org/wiki/File:Siamang_Solo_Safari_1.jpg) | CC0 — Candramawa99 |
| `galeri/kampung-batik-laweyan.jpg` | [Laweyan view](https://commons.wikimedia.org/wiki/File:Laweyanview.jpg) | CC BY-SA 4.0 — Bluapplepie |

Untuk penggunaan produksi/komersial, ganti dengan foto sendiri atau pertahankan atribusi sesuai lisensi masing-masing.

## Catatan produksi

Sebelum deploy: matikan `DEBUG`, isi `SECRET_KEY` baru, atur `ALLOWED_HOSTS`, jalankan `python manage.py collectstatic`, dan sajikan file media melalui web server (mis. Nginx).
"# tugas-akhir-pemweb" 
