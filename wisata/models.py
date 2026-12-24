
"""
Model-model utama aplikasi Jelajah Solo.

Empat model berelasi:
    Kategori    -> (dipakai oleh) Wisata
    User        -> (penulis, diperbarui_oleh) Wisata, (pengunggah) Galeri
    PesanKontak -> pesan masuk dari pengunjung
    Ulasan    -> rating dan komentar pengunjung
"""

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator


class Kategori(models.Model):
    nama = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    deskripsi = models.TextField(blank=True, help_text='Penjelasan singkat kategori.')

    class Meta:
        ordering = ['nama']
        verbose_name = 'Kategori'
        verbose_name_plural = 'Daftar Kategori'

    def __str__(self):
        return self.nama

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.nama) or 'kategori'
            slug = base_slug
            hitung = 1
            while Kategori.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{hitung}'
                hitung += 1
            self.slug = slug
        super().save(*args, **kwargs)


class Wisata(models.Model):
    KECAMATAN_CHOICES = [
        ('Banjarsari', 'Banjarsari'),
        ('Jebres', 'Jebres'),
        ('Laweyan', 'Laweyan'),
        ('Pasar Kliwon', 'Pasar Kliwon'),
        ('Serengan', 'Serengan'),
        ('Kartasura (Perbatasan Solo)', 'Kartasura (Perbatasan Solo)'),
    ]

    nama_wisata = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    kecamatan = models.CharField(max_length=50, choices=KECAMATAN_CHOICES)
    kategori = models.ForeignKey(
        Kategori, on_delete=models.CASCADE, related_name='wisata'
    )
    penulis = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='wisata_ditulis'
    )
    diperbarui_oleh = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='wisata_diperbarui',
    )
    deskripsi = models.TextField()
    alamat = models.TextField()
    harga_tiket = models.CharField(max_length=150)
    jam_operasional = models.CharField(max_length=150)
    fasilitas = models.TextField()
    foto = models.ImageField(upload_to='wisata/', blank=True, null=True)
    google_maps = models.URLField(max_length=500, blank=True, null=True)
    is_unggulan = models.BooleanField(default=False)
    tanggal_dibuat = models.DateTimeField(auto_now_add=True)
    tanggal_diperbarui = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_unggulan', '-tanggal_dibuat']
        verbose_name = 'Wisata'
        verbose_name_plural = 'Daftar Wisata'

    def __str__(self):
        return self.nama_wisata

    def get_absolute_url(self):
        return reverse('wisata:detail', kwargs={'slug': self.slug})

    def clean(self):
        if self.jam_operasional and len(self.jam_operasional.strip()) < 4:
            raise ValidationError({'jam_operasional': 'Jam operasional terlalu singkat.'})

    @property
    def fasilitas_list(self):
        if not self.fasilitas:
            return []
        return [item.strip() for item in self.fasilitas.split(',') if item.strip()]

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.nama_wisata) or 'wisata'
            slug = base_slug
            hitung = 1
            while Wisata.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{hitung}'
                hitung += 1
            self.slug = slug
        super().save(*args, **kwargs)


class Galeri(models.Model):
    wisata = models.ForeignKey(
        Wisata,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='galeri_foto',
    )
    judul = models.CharField(max_length=200)
    keterangan = models.TextField(blank=True)
    gambar = models.ImageField(upload_to='galeri/')
    pengunggah = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='galeri_diunggah'
    )
    tanggal_upload = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-tanggal_upload']
        verbose_name = 'Foto Galeri'
        verbose_name_plural = 'Galeri Foto'

    def __str__(self):
        return self.judul


class PesanKontak(models.Model):
    nama = models.CharField(max_length=150)
    email = models.EmailField()
    subjek = models.CharField(max_length=200)
    pesan = models.TextField()
    tanggal_kirim = models.DateTimeField(auto_now_add=True)
    sudah_dibaca = models.BooleanField(default=False)

    class Meta:
        ordering = ['-tanggal_kirim']
        verbose_name = 'Pesan Kontak'
        verbose_name_plural = 'Pesan Masuk'

    def __str__(self):
        return f'{self.subjek} -- {self.nama}'
        return f'{self.subjek} -- {self.nama}'


class Ulasan(models.Model):
    wisata = models.ForeignKey(
        Wisata,
        on_delete=models.CASCADE,
        related_name='ulasan'
    )
    pengguna = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='ulasan_wisata'
    )
    rating = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )
    komentar = models.TextField()
    tanggal_dibuat = models.DateTimeField(auto_now_add=True)
    tanggal_diubah = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-tanggal_dibuat']
        constraints = [
            models.UniqueConstraint(
                fields=['wisata', 'pengguna'],
                name='unik_ulasan_per_pengguna_wisata'
            )
        ]

    def __str__(self):
        return f'{self.pengguna} - {self.wisata} ({self.rating}/5)'
