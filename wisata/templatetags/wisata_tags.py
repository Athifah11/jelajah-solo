"""
Template tags kecil untuk Jelajah Solo.

`foto_wisata` merender <img> jika field gambar terisi, atau placeholder
estetik yang warna & ikonnya berbeda-beda per item jika gambar kosong.
"""

from django import template

register = template.Library()

# (warna gelap, warna hangat, ikon Bootstrap) -- dipilih secara deterministik
# dari slug/pk sehingga tiap kartu selalu konsisten tapi tidak seragam.
PALETTE_PLACEHOLDER = [
    ('#5E3A21', '#C98A3C', 'bi-buildings'),
    ('#254A5D', '#D0A24A', 'bi-palette'),
    ('#3E2A1C', '#C79246', 'bi-tree-fill'),
    ('#4A2E39', '#D2A56B', 'bi-museum'),
    ('#24453A', '#C9A45C', 'bi-cup-hot'),
    ('#3B2D4A', '#CAA36A', 'bi-shop'),
]


@register.filter
def dipisah(nilai, pemisah=','):
    """Memecah teks (misalnya fasilitas) menjadi daftar potongan bersih."""
    if not nilai:
        return []
    return [bag.strip() for bag in str(nilai).split(pemisah) if bag.strip()]


def _variasi(objek):
    kunci = (
        getattr(objek, 'slug', '')
        or getattr(objek, 'pk', '')
        or getattr(objek, 'nama_wisata', '')
        or getattr(objek, 'judul', '')
        or 'jelajah'
    )
    return sum(ord(karakter) for karakter in str(kunci)) % len(PALETTE_PLACEHOLDER)


@register.inclusion_tag('includes/foto.html')
def foto_wisata(objek, css_class='', teks=''):
    gambar = getattr(objek, 'foto', None) or getattr(objek, 'gambar', None)
    nama = (
        getattr(objek, 'nama_wisata', '')
        or getattr(objek, 'judul', '')
        or 'Jelajah Solo'
    )
    warna1, warna2, ikon = PALETTE_PLACEHOLDER[_variasi(objek)]
    return {
        'gambar': gambar,
        'nama': nama,
        'css_class': css_class,
        'teks': teks,
        'warna1': warna1,
        'warna2': warna2,
        'ikon': ikon,
    }
