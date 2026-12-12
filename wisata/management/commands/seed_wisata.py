"""
Management command: python manage.py seed_wisata

Menyelaraskan database Jelajah Solo dengan data operasional wisata 2026:
  1. Akun admin default (jika belum ada)
  2. Kategori wisata Solo (versi terbaru)
  3. Sepuluh destinasi wisata di Solo & Solo Raya
  4. Beberapa entri galeri sebagai contoh

Data wisata/galeri memakai ``update_or_create`` berdasarkan nama/judul:
aman diulang, data lama ikut ter-update, tanpa duplikat.

Foto lokal:
  Untuk Rasamadu Heritage, Lokananta Bloc, dan Tumurun Private Museum,
  berkas di static/img/ disalin ke media/wisata/<slug>.jpg (menimpa foto
  lama). Untuk destinasi lain, foto yang sudah ada di media/wisata/ dipertahankan.
"""

import shutil
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from wisata.models import Galeri, Kategori, Wisata

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'
ADMIN_EMAIL = 'admin@jelajahsolo.id'

KATEGORI_DATA = [
    ('Wisata Budaya & Sejarah', 'Keraton, museum, dan situs bersejarah Kota Solo.'),
    ('Wisata Edukasi & Keluarga', 'Wahana edukatif dan rekreasi untuk keluarga.'),
    ('Taman & Ruang Publik', 'Ruang terbuka hijau dan taman kota Solo.'),
    ('Wisata Religi', 'Tempat ibadah dan destinasi wisata religi.'),
    ('Wisata Belanja & Budaya', 'Kampung batik, pasar, dan kerajinan khas Solo.'),
    ('Kuliner Legendaris', 'Pasar dan tempat kuliner warisan Kota Solo.'),
]

KATEGORI_LAMA = [
    'Budaya & Sejarah',
    'Wahana & Hiburan',
    'Taman & Rekreasi',
    'Keagamaan',
    'Belanja & Kerajinan',
]

# Foto lokal di static/img/ yang di-copy ke media/wisata/ saat seeding.
FOTO_LOKAL = {
    'Rasamadu Heritage': 'rasamadu.jpg',
    'Lokananta Bloc': 'lokananta.jpg',
    'Tumurun Private Museum': 'tumurun.jpg',
}

WISATA_DATA = [
    {
        'nama_wisata': 'Keraton Surakarta Hadiningrat',
        'kecamatan': 'Pasar Kliwon',
        'kategori': 'Wisata Budaya & Sejarah',
        'deskripsi': (
            'Keraton Surakarta Hadiningrat adalah istana resmi Kesultanan Surakarta '
            'yang didirikan pada tahun 1745 oleh Pakubuwono II. Kompleks keraton '
            'memadukan arsitektur Jawa klasik dengan pengaruh Eropa, memiliki pendopo '
            'agung, museum koleksi keris, gamelan, dan naskah kuno, serta taman asri. '
            'Pengunjung dapat mengikuti tur pemanduan untuk memahami sejarah dan '
            'tata krama Kesunyanan Solo.'
        ),
        'alamat': 'Jl. Kamandungan, Baluwarti, Kec. Pasar Kliwon, Kota Surakarta',
        'harga_tiket': 'Rp 15.000 (Domestik) / Rp 100.000 (Mancanegara)',
        'jam_operasional': 'Sabtu–Kamis 09.00–14.00 WIB, Jumat 09.00–12.00 WIB',
        'fasilitas': 'Museum, pendopo agung, taman, pemandu wisata, area parkir, toilet, kiosk suvenir',
        'google_maps': 'https://maps.google.com/?q=Keraton+Surakarta+Hadiningrat',
    },
    {
        'nama_wisata': 'Pura Mangkunegaran',
        'kecamatan': 'Banjarsari',
        'kategori': 'Wisata Budaya & Sejarah',
        'deskripsi': (
            'Pura Mangkunegaran merupakan istana Kadipaten Mangkunegaran yang '
            'didirikan pada tahun 1757. Tempat ini terkenal dengan Pendopo Agung, '
            'koleksi wayang dan gamelan kuno, serta taman Jepang dan taman Inggris '
            'yang menawan. Pertunjukan karawitan dan tari tradisional hadir setiap hari.'
        ),
        'alamat': 'Jl. Ronggowarsito No. 83, Keprabon, Kec. Banjarsari, Kota Surakarta',
        'harga_tiket': 'Rp 30.000 (Domestik) / Rp 50.000 (Mancanegara)',
        'jam_operasional': (
            'Setiap hari 09.00–15.00 WIB (Senin Wage & Kamis tutup 14.00 WIB; tutup libur nasional)'
        ),
        'fasilitas': 'Pendopo agung, museum, taman, pertunjukan seni, area parkir, toilet, toko suvenir',
        'google_maps': 'https://maps.google.com/?q=Pura+Mangkunegaran+Surakarta',
    },
    {
        'nama_wisata': 'Solo Safari',
        'kecamatan': 'Jebres',
        'kategori': 'Wisata Edukasi & Keluarga',
        'deskripsi': (
            'Solo Safari adalah taman safari dan wahana keluarga yang menghadirkan '
            'berbagai satwa seperti gajah, jerapah, zebra, dan singa. Tersedia '
            'wahana bermain, kolam renang, area piknik, dan pengalaman bertemu satwa '
            '-- cocok untuk liburan edukatif bersama anak-anak.'
        ),
        'alamat': 'Jl. Ir. Sutami No. 109, Kentingan, Kec. Jebres, Kota Surakarta',
        'harga_tiket': (
            'Reguler Weekday: Dewasa Rp 55.000, Anak Rp 45.000 | Weekend: Dewasa Rp 75.000, Anak Rp 60.000'
        ),
        'jam_operasional': 'Setiap hari 08.30–16.30 WIB',
        'fasilitas': 'Safari satwa, wahana bermain, area piknik, kolam renang, kantin, area parkir, toilet',
        'google_maps': 'https://maps.google.com/?q=Solo+Safari+Surakarta',
    },
    {
        'nama_wisata': 'Taman Balekambang',
        'kecamatan': 'Banjarsari',
        'kategori': 'Taman & Ruang Publik',
        'deskripsi': (
            'Taman Balekambang adalah taman kota tertua di Surakarta (1928) dengan '
            'danau buatan, kolam renang, paviliun, jembatan, dan pepohonan rindang. '
            'Tempat favorit warga Solo untuk berolahraga, piknik, dan bersantai.'
        ),
        'alamat': 'Jl. Balekambang No. 1, Manahan, Kec. Banjarsari, Kota Surakarta',
        'harga_tiket': 'Rp 5.000 (WNI) / Rp 25.000 (WNA) - Pembayaran non-tunai/QRIS',
        'jam_operasional': 'Selasa–Minggu 07.00–18.00 WIB (Senin tutup)',
        'fasilitas': 'Kolam renang, danau, gazebo, taman bermain, area piknik, area parkir, toilet',
        'google_maps': 'https://maps.google.com/?q=Taman+Balekambang+Surakarta',
    },
    {
        'nama_wisata': 'Masjid Raya Sheikh Zayed Solo',
        'kecamatan': 'Banjarsari',
        'kategori': 'Wisata Religi',
        'deskripsi': (
            'Masjid Raya Sheikh Zayed Solo diresmikan tahun 2019 dengan arsitektur '
            'terinspirasi Masjid Sheikh Zayed di Abu Dhabi: kubah utama besar, menara '
            'menjulang, dan ornamen geometris islami. Destinasi wisata religi yang '
            'nyaman dengan taman dan area parkir luas.'
        ),
        'alamat': 'Jl. A. Yani No. 128, Gilingan, Kec. Banjarsari, Kota Surakarta',
        'harga_tiket': 'Gratis',
        'jam_operasional': 'Area luar 03.00–22.00 WIB (Ruang salat mengikuti jadwal ibadah)',
        'fasilitas': 'Tempat ibadah, taman, perpustakaan, area parkir luas, toilet, fasilitas wudhu',
        'google_maps': 'https://maps.google.com/?q=Masjid+Raya+Sheikh+Zayed+Solo',
    },
    {
        'nama_wisata': 'Kampung Batik Laweyan',
        'kecamatan': 'Laweyan',
        'kategori': 'Wisata Belanja & Budaya',
        'deskripsi': (
            'Kampung Batik Laweyan adalah sentra batik tulis legendaris di Solo sejak '
            'awal abad ke-20. Pengunjung dapat melihat proses membatik, berbelanja '
            'batik tulis dan cap, mengunjungi museum batik, serta menjelajahi '
            'rumah-rumah kolonial bersejarah.'
        ),
        'alamat': 'Jl. Dr. Rajiman No. 521, Laweyan, Kec. Laweyan, Kota Surakarta',
        'harga_tiket': 'Gratis masuk kawasan',
        'jam_operasional': 'Setiap hari 08.00–21.00 WIB',
        'fasilitas': 'Toko batik, museum batik, workshop membatik, rumah kolonial, area parkir, toilet',
        'google_maps': 'https://maps.google.com/?q=Kampung+Batik+Laweyan+Surakarta',
    },
    {
        'nama_wisata': 'Pasar Gede Hardjonagoro',
        'kecamatan': 'Jebres',
        'kategori': 'Kuliner Legendaris',
        'deskripsi': (
            'Pasar tradisional tertua dan terbesar di Kota Surakarta yang dirancang '
            'arsitek Belanda Thomas Karsten. Pusat akulturasi budaya Jawa-Tionghoa '
            'dan surga kuliner legendaris seperti Dawet Telasih, Tahok, dan Lenjongan.'
        ),
        'alamat': 'Jl. Jend. Urip Sumoharjo, Sudiroprajan, Kec. Jebres, Kota Surakarta',
        'harga_tiket': 'Gratis',
        'jam_operasional': 'Setiap hari 05.00–21.00 WIB',
        'fasilitas': 'Pusat kuliner legendaris Solo, area parkir, musala, toilet umum',
        'google_maps': 'https://maps.google.com/?q=Pasar+Gede+Hardjonagoro+Surakarta',
    },
    {
        'nama_wisata': 'Tumurun Private Museum',
        'kecamatan': 'Banjarsari',
        'kategori': 'Wisata Budaya & Sejarah',
        'deskripsi': (
            'Museum seni privat milik keluarga Lukminto yang memamerkan koleksi '
            'karya seni modern dan kontemporer dari seniman maestro Indonesia '
            'maupun mancanegara dengan tata ruang pameran yang estetik.'
        ),
        'alamat': 'Jl. Kebangkitan Nasional No. 2/4, Sriwedari, Kec. Banjarsari, Kota Surakarta',
        'harga_tiket': (
            'Rp 25.000/orang atau Gratis kuota terbatas (wajib reservasi Senin 10.00 WIB di tumurunmuseum.org)'
        ),
        'jam_operasional': 'Selasa–Minggu 10.00–16.00 WIB (Senin tutup)',
        'fasilitas': 'Galeri seni modern & kontemporer, pemandu tur, ruang ber-AC, area parkir terbatas',
        'google_maps': 'https://maps.google.com/?q=Tumurun+Private+Museum+Surakarta',
    },
    {
        'nama_wisata': 'Lokananta Bloc',
        'kecamatan': 'Laweyan',
        'kategori': 'Wisata Budaya & Sejarah',
        'deskripsi': (
            'Studio rekaman musik pertama dan tertua di Indonesia (1956) yang kini '
            'direvitalisasi menjadi ruang kreatif publik. Pengunjung dapat menjelajahi '
            'sejarah musik Nusantara, piringan hitam legendaris, pertunjukan seni, '
            'dan kuliner lokal.'
        ),
        'alamat': 'Jl. A. Yani No. 379, Kerten, Kec. Laweyan, Kota Surakarta',
        'harga_tiket': 'Gratis masuk area publik; Rp 30.000 (non-tunai) untuk Galeri/Museum Lokananta',
        'jam_operasional': 'Area publik 10.00–22.00 WIB; Galeri Rabu–Senin 10.00–18.00 WIB (Selasa galeri libur)',
        'fasilitas': (
            'Museum rekaman musik pertama Indonesia, studio rekaman legendaris, '
            'amfiteater terbuka, area kuliner & UMKM kreatif, musala, area parkir'
        ),
        'google_maps': 'https://maps.google.com/?q=Lokananta+Bloc+Surakarta',
    },
    {
        'nama_wisata': 'Rasamadu Heritage',
        'kecamatan': 'Kartasura (Perbatasan Solo)',
        'kategori': 'Wisata Budaya & Sejarah',
        'deskripsi': (
            'Destinasi wisata heritage bergaya arsitektur klasik-modern hasil '
            'revitalisasi kawasan bersejarah di Pabelan, Kartasura (perbatasan barat '
            'Kota Solo). Kini hadir dengan tampilan baru yang jauh lebih estetik dan '
            'modern, menawarkan taman outdoor fotogenik hingga malam hari, ruang '
            'instalasi interaktif Cubic Room, Museum Transportasi klasik, serta area '
            'kuliner Solobium Greenhouse.'
        ),
        'alamat': 'Jl. Permata Raya, Honggobayan, Pabelan, Kec. Kartasura, Kab. Sukoharjo (Perbatasan Barat Solo)',
        'harga_tiket': (
            'Area Outdoor: Rp 30.000 (Weekday) / Rp 35.000 (Weekend); '
            'Paket Terusan (Outdoor + Cubic Room + Museum Transportasi): Rp 50.000–Rp 60.000'
        ),
        'jam_operasional': 'Senin–Kamis 09.00–22.00 WIB, Jumat–Minggu 08.00–22.00 WIB',
        'fasilitas': (
            'Taman Outdoor & Spot Foto Heritage, Cubic Room (Instalasi Seni Cahaya), '
            'Museum Transportasi Klasik, Resto Rasamadu & Solobium Greenhouse, '
            'musala, toilet, area parkir luas'
        ),
        'google_maps': 'https://maps.google.com/?q=Rasamadu+Heritage+Kartasura',
    },
]

GALERI_DATA = [
    ('Keraton Surakarta', 'Suasana pendopo agung dan keagungan arsitektur keraton.'),
    ('Pura Mangkunegaran', 'Taman asri di kompleks Pura Mangkunegaran.'),
    ('Solo Safari', 'Momen seru bersama satwa di Solo Safari.'),
    ('Kampung Batik Laweyan', 'Warna-warni kain batik tulis khas Laweyan.'),
]


class Command(BaseCommand):
    help = 'Sinkronisasi final database Jelajah Solo: admin, kategori, 10 wisata 2026, galeri.'

    def handle(self, *args, **options):
        admin = self._pastikan_admin()
        self._seed_kategori()
        self._seed_wisata(admin)
        self._bersihkan_kategori_lama()
        self._seed_galeri(admin)

        self.stdout.write(self.style.SUCCESS('\nSinkronisasi final selesai tanpa error.'))
        self.stdout.write(self.style.WARNING(
            f'Akun admin: {ADMIN_USERNAME} / {ADMIN_PASSWORD} '
            '(jika admin sudah ada, kata sandi lama tetap dipakai).'
        ))
        self.stdout.write('Jalankan server dengan: python manage.py runserver\n')

    # ------------------------------------------------------------------
    def _pastikan_admin(self):
        pengguna, dibuat = User.objects.get_or_create(
            username=ADMIN_USERNAME,
            defaults={
                'email': ADMIN_EMAIL,
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if dibuat:
            pengguna.set_password(ADMIN_PASSWORD)
            pengguna.save()
            self.stdout.write(self.style.SUCCESS('Akun admin default dibuat.'))
        else:
            if not pengguna.is_staff or not pengguna.is_superuser:
                pengguna.is_staff = True
                pengguna.is_superuser = True
                pengguna.save()
            self.stdout.write('Akun admin sudah ada -- dilewati.')
        return pengguna

    def _seed_kategori(self):
        for nama, deskripsi in KATEGORI_DATA:
            _, dibuat = Kategori.objects.get_or_create(
                nama=nama, defaults={'deskripsi': deskripsi}
            )
            if dibuat:
                self.stdout.write(f'  + Kategori: {nama}')

    def _gambar_jika_ada(self, slug, folder):
        """Path relatif jika berkas gambar tersedia di media/, else None."""
        for ekstensi in ('jpg', 'jpeg', 'png', 'webp'):
            berkas = Path(settings.MEDIA_ROOT) / folder / f'{slug}.{ekstensi}'
            if berkas.is_file():
                return f'{folder}/{slug}.{ekstensi}'
        return None

    def _pasang_foto_lokal(self, nama_wisata, slug):
        """Salin static/img/<nama>.jpg ke media/wisata/<slug>.jpg bila tersedia."""
        nama_file = FOTO_LOKAL.get(nama_wisata)
        if nama_file:
            sumber = Path(settings.BASE_DIR) / 'static' / 'img' / nama_file
            if sumber.is_file():
                folder = Path(settings.MEDIA_ROOT) / 'wisata'
                folder.mkdir(parents=True, exist_ok=True)
                tujuan = folder / f'{slug}.jpg'
                shutil.copyfile(sumber, tujuan)
                self.stdout.write(f'    -> foto lokal dipasang: {nama_file}')
                return f'wisata/{slug}.jpg'
        return self._gambar_jika_ada(slug, 'wisata') or ''

    def _seed_wisata(self, admin):
        for data in WISATA_DATA:
            slug = slugify(data['nama_wisata'])
            nilai = {
                'kategori': Kategori.objects.get(nama=data['kategori']),
                'penulis': admin,
                'kecamatan': data['kecamatan'],
                'deskripsi': data['deskripsi'],
                'alamat': data['alamat'],
                'harga_tiket': data['harga_tiket'],
                'jam_operasional': data['jam_operasional'],
                'fasilitas': data['fasilitas'],
                'google_maps': data['google_maps'],
                'foto': self._pasang_foto_lokal(data['nama_wisata'], slug),
            }
            objek, dibuat = Wisata.objects.update_or_create(
                nama_wisata=data['nama_wisata'], defaults=nilai
            )
            tanda = '+' if dibuat else '~'
            self.stdout.write(f'  {tanda} Wisata: {objek.nama_wisata}')

    def _bersihkan_kategori_lama(self):
        for nama in KATEGORI_LAMA:
            Kategori.objects.filter(nama=nama, wisata__isnull=True).delete()

    def _seed_galeri(self, admin):
        for judul, keterangan in GALERI_DATA:
            nilai = {
                'keterangan': keterangan,
                'pengunggah': admin,
                'gambar': self._gambar_jika_ada(slugify(judul), 'galeri') or '',
            }
            _, dibuat = Galeri.objects.get_or_create(judul=judul, defaults=nilai)
            if dibuat:
                self.stdout.write(f'  + Galeri: {judul}')
