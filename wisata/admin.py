
from django.contrib import admin
from django.db.models import Count

from .models import Galeri, Kategori, PesanKontak, Wisata, Ulasan


class GaleriInline(admin.TabularInline):
    model = Galeri
    fk_name = 'wisata'
    extra = 0
    fields = ('judul', 'gambar', 'pengunggah', 'keterangan')
    readonly_fields = ('tanggal_upload',)
    show_change_link = True


@admin.register(Kategori)
class KategoriAdmin(admin.ModelAdmin):
    list_display = ('nama', 'slug', 'jumlah_wisata')
    list_filter = ('nama',)
    search_fields = ('nama', 'deskripsi')
    prepopulated_fields = {'slug': ('nama',)}

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(_jumlah_wisata=Count('wisata'))

    @admin.display(description='Jumlah Wisata', ordering='_jumlah_wisata')
    def jumlah_wisata(self, obj):
        return obj._jumlah_wisata


@admin.register(Wisata)
class WisataAdmin(admin.ModelAdmin):
    list_display = (
        'nama_wisata',
        'kategori',
        'kecamatan',
        'harga_tiket',
        'is_unggulan',
        'penulis',
        'diperbarui_oleh',
        'tanggal_dibuat',
    )
    list_filter = ('is_unggulan', 'kategori', 'kecamatan', 'tanggal_dibuat')
    search_fields = ('nama_wisata', 'deskripsi', 'alamat', 'kecamatan', 'fasilitas')
    prepopulated_fields = {'slug': ('nama_wisata',)}
    readonly_fields = ('tanggal_dibuat', 'tanggal_diperbarui')
    list_editable = ('is_unggulan',)
    list_per_page = 20
    autocomplete_fields = ('kategori', 'penulis', 'diperbarui_oleh')
    inlines = [GaleriInline]
    actions = ['tandai_unggulan', 'hapus_unggulan']
    fieldsets = (
        ('Informasi Utama', {
            'fields': ('nama_wisata', 'slug', 'kategori', 'kecamatan', 'is_unggulan', 'foto')
        }),
        ('Lokasi & Operasional', {
            'fields': ('alamat', 'harga_tiket', 'jam_operasional', 'google_maps')
        }),
        ('Konten', {
            'fields': ('deskripsi', 'fasilitas')
        }),
        ('Audit & Metadata', {
            'fields': ('penulis', 'diperbarui_oleh', 'tanggal_dibuat', 'tanggal_diperbarui')
        }),
    )

    @admin.action(description='Tandai destinasi terpilih sebagai unggulan')
    def tandai_unggulan(self, request, queryset):
        updated = queryset.update(is_unggulan=True)
        self.message_user(request, f'{updated} destinasi ditandai sebagai unggulan.')

    @admin.action(description='Hapus status unggulan dari destinasi terpilih')
    def hapus_unggulan(self, request, queryset):
        updated = queryset.update(is_unggulan=False)
        self.message_user(request, f'Status unggulan dihapus dari {updated} destinasi.')


@admin.register(Galeri)
class GaleriAdmin(admin.ModelAdmin):
    list_display = ('judul', 'wisata', 'pengunggah', 'tanggal_upload')
    list_filter = ('tanggal_upload', 'pengunggah', 'wisata__kecamatan')
    search_fields = ('judul', 'keterangan', 'wisata__nama_wisata')
    autocomplete_fields = ('wisata', 'pengunggah')
    readonly_fields = ('tanggal_upload',)


@admin.register(PesanKontak)
class PesanKontakAdmin(admin.ModelAdmin):
    list_display = ('nama', 'email', 'subjek', 'tanggal_kirim', 'sudah_dibaca')
    list_filter = ('sudah_dibaca', 'tanggal_kirim')
    search_fields = ('nama', 'email', 'subjek', 'pesan')
    list_editable = ('sudah_dibaca',)
    readonly_fields = ('tanggal_kirim',)
    date_hierarchy = 'tanggal_kirim'
    actions = ['tandai_sudah_dibaca']

    @admin.action(description='Tandai pesan terpilih sebagai sudah dibaca')
    def tandai_sudah_dibaca(self, request, queryset):
        updated = queryset.update(sudah_dibaca=True)
        self.message_user(request, f'{updated} pesan ditandai sudah dibaca.')


@admin.register(Ulasan)
class UlasanAdmin(admin.ModelAdmin):
    list_display = ('wisata', 'pengguna', 'rating', 'tanggal_dibuat')
    list_filter = ('rating', 'tanggal_dibuat')
    search_fields = ('wisata__nama_wisata', 'pengguna__username', 'komentar')
    readonly_fields = ('tanggal_dibuat', 'tanggal_diubah')
