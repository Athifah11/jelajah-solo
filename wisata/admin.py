
from django.contrib import admin

from .models import Galeri, Kategori, PesanKontak, Wisata, Ulasan


@admin.register(Kategori)
class KategoriAdmin(admin.ModelAdmin):
    list_display = ('nama', 'slug', 'jumlah_wisata')
    list_filter = ('nama',)
    search_fields = ('nama', 'deskripsi')
    prepopulated_fields = {'slug': ('nama',)}

    @admin.display(description='Jumlah Wisata')
    def jumlah_wisata(self, obj):
        return obj.wisata.count()


@admin.register(Wisata)
class WisataAdmin(admin.ModelAdmin):
    list_display = (
        'nama_wisata', 'kategori', 'kecamatan', 'penulis',
        'harga_tiket', 'tanggal_dibuat',
    )
    list_filter = ('kategori', 'kecamatan', 'tanggal_dibuat')
    search_fields = ('nama_wisata', 'deskripsi', 'alamat', 'kecamatan')
    prepopulated_fields = {'slug': ('nama_wisata',)}
    readonly_fields = ('tanggal_dibuat', 'tanggal_diperbarui')
    list_per_page = 20
    autocomplete_fields = ('kategori', 'penulis')


@admin.register(Galeri)
class GaleriAdmin(admin.ModelAdmin):
    list_display = ('judul', 'pengunggah', 'tanggal_upload')
    list_filter = ('tanggal_upload', 'pengunggah')
    search_fields = ('judul', 'keterangan')


@admin.register(PesanKontak)
class PesanKontakAdmin(admin.ModelAdmin):
    list_display = ('nama', 'email', 'subjek', 'tanggal_kirim', 'sudah_dibaca')
    list_filter = ('sudah_dibaca', 'tanggal_kirim')
    search_fields = ('nama', 'email', 'subjek', 'pesan')
    list_editable = ('sudah_dibaca',)
    readonly_fields = ('tanggal_kirim',)
    date_hierarchy = 'tanggal_kirim'


@admin.register(Ulasan)
class UlasanAdmin(admin.ModelAdmin):
    list_display = ('wisata', 'pengguna', 'rating', 'tanggal_dibuat')
    list_filter = ('rating', 'tanggal_dibuat')
    search_fields = ('wisata__nama_wisata', 'pengguna__username', 'komentar')
    readonly_fields = ('tanggal_dibuat', 'tanggal_diubah')
