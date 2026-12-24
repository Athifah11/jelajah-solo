"""
View-layer aplikasi Jelajah Solo (arsitektur MVT).
"""

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.core.paginator import Paginator
from django.db.models import Avg, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import (
    GaleriForm,
    KontakForm,
    LoginForm,
    RegisterForm,
    UlasanForm,
    WisataForm,
)
from .models import Galeri, Kategori, PesanKontak, Ulasan, Wisata

# ---------------------------------------------------------------------------
# Data statis untuk halaman Tentang -- SILAKAN EDIT BAGIAN INI
# ---------------------------------------------------------------------------

KECAMATAN_INFO = [
    {
        'nama': 'Banjarsari',
        'deskripsi': 'Jantung kota Solo. Terdapat Pura Mangkunegaran, Taman Balekambang, '
                     'dan Masjid Raya Sheikh Zayed.',
        'ikon': 'bi-buildings',
    },
    {
        'nama': 'Jebres',
        'deskripsi': 'Kecamatan timur yang dikenal dengan Solo Safari, Universitas Sebelas '
                     'Maret, dan Stasiun Solo Jebres.',
        'ikon': 'bi-tree',
    },
    {
        'nama': 'Laweyan',
        'deskripsi': 'Kampung batik legendaris. Pusat kerajinan batik tulis dan rumah-rumah '
                     'kolonial bersejarah.',
        'ikon': 'bi-palette',
    },
    {
        'nama': 'Pasar Kliwon',
        'deskripsi': 'Kawasan pasar tradisional dan lokasi Keraton Surakarta Hadiningrat, '
                     'pusat budaya Kesunyanan.',
        'ikon': 'bi-shop',
    },
    {
        'nama': 'Serengan',
        'deskripsi': 'Kecamatan kecil yang kaya akan kuliner khas Solo dan sentra '
                     'kerajinan tradisional. Cocok untuk jalan-jalan santai.',
        'ikon': 'bi-cup-hot',
    },
]

TIM_PENGEMBANG = [
    {
        'nama': 'Liyana',
        'nim': 'A710240113',
        'peran': 'Ketua Kelompok & Fullstack Developer',
    },
    {
        'nama': '[Nama Anggota 2]',
        'nim': '[NIM Anggota 2]',
        'peran': 'UI/UX & Konten Wisata',
    },
    {
        'nama': 'Qusnul Refalina',
        'nim': 'A710240071',
        'peran': 'Database & Testing',
    },
]


# ---------------------------------------------------------------------------
# Fungsi bantuan
# ---------------------------------------------------------------------------

def _bisa_ubah(user, objek, nama_field='penulis'):
    """Cek kepemilikan: pemilik data atau superuser yang boleh mengubah."""
    return (
        user.is_authenticated
        and (user.is_superuser or getattr(objek, nama_field) == user)
    )


# ---------------------------------------------------------------------------
# Halaman umum
# ---------------------------------------------------------------------------

def home(request):
    wisata_terbaru = Wisata.objects.select_related('kategori', 'penulis')[:6]
    galeri_terbaru = Galeri.objects.select_related('pengunggah', 'wisata')[:4]
    konteks = {
        'wisata_terbaru': wisata_terbaru,
        'galeri_terbaru': galeri_terbaru,
        'total_wisata': Wisata.objects.count(),
        'total_kategori': Kategori.objects.count(),
        'total_galeri': Galeri.objects.count(),
        'total_unggulan': Wisata.objects.filter(is_unggulan=True).count(),
    }
    return render(request, 'home.html', konteks)


def about(request):
    return render(request, 'about.html', {
        'kecamatan_info': KECAMATAN_INFO,
        'tim_pengembang': TIM_PENGEMBANG,
    })


def budaya(request):
    return render(request, 'budaya.html')


# ---------------------------------------------------------------------------
# Direktori & detail wisata
# ---------------------------------------------------------------------------

def daftar_wisata(request):
    qs = Wisata.objects.select_related('kategori', 'penulis')

    kategori_filter = request.GET.get('kategori', '').strip()
    kecamatan_filter = request.GET.get('kecamatan', '').strip()
    unggulan_filter = request.GET.get('unggulan', '').strip()

    if kategori_filter:
        qs = qs.filter(kategori__slug=kategori_filter)
    if kecamatan_filter:
        qs = qs.filter(kecamatan=kecamatan_filter)
    if unggulan_filter == '1':
        qs = qs.filter(is_unggulan=True)

    paginator = Paginator(qs, 6)
    page_obj = paginator.get_page(request.GET.get('page'))

    konteks = {
        'page_obj': page_obj,
        'wisata_list': page_obj.object_list,
        'kategori_list': Kategori.objects.all(),
        'kecamatan_list': [pil[0] for pil in Wisata.KECAMATAN_CHOICES],
        'kategori_filter': kategori_filter,
        'kecamatan_filter': kecamatan_filter,
        'unggulan_filter': unggulan_filter,
        'total_hasil': paginator.count,
        'ada_filter': bool(kategori_filter or kecamatan_filter or unggulan_filter == '1'),
    }
    return render(request, 'wisata/list.html', konteks)


def detail_wisata(request, slug):
    wisata = get_object_or_404(
        Wisata.objects.select_related('kategori', 'penulis', 'diperbarui_oleh'),
        slug=slug,
    )

    sudah_memberi_ulasan = False
    form_ulasan = UlasanForm()

    if request.user.is_authenticated:
        sudah_memberi_ulasan = Ulasan.objects.filter(
            wisata=wisata,
            pengguna=request.user,
        ).exists()

    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(
                request,
                'Silakan login terlebih dahulu untuk memberikan ulasan.',
            )
            return redirect('wisata:login')

        if sudah_memberi_ulasan:
            messages.warning(
                request,
                'Kamu sudah memberikan ulasan untuk tempat wisata ini.',
            )
        else:
            form_ulasan = UlasanForm(request.POST)
            if form_ulasan.is_valid():
                ulasan = form_ulasan.save(commit=False)
                ulasan.wisata = wisata
                ulasan.pengguna = request.user
                ulasan.save()

                messages.success(
                    request,
                    'Terima kasih! Rating dan ulasan berhasil dikirim.',
                )
                return redirect(wisata.get_absolute_url())

    ulasan_list = wisata.ulasan.select_related('pengguna').all()
    rata_rata_rating = ulasan_list.aggregate(rata_rata=Avg('rating'))['rata_rata'] or 0
    galeri_terkait = wisata.galeri_foto.select_related('pengunggah')

    return render(request, 'wisata/detail.html', {
        'wisata': wisata,
        'galeri_terkait': galeri_terkait,
        'ulasan_list': ulasan_list,
        'form_ulasan': form_ulasan,
        'jumlah_ulasan': ulasan_list.count(),
        'rata_rata_rating': rata_rata_rating,
        'sudah_memberi_ulasan': sudah_memberi_ulasan,
    })


# ---------------------------------------------------------------------------
# CRUD Wisata
# ---------------------------------------------------------------------------

@login_required
def tambah_wisata(request):
    if request.method == 'POST':
        form = WisataForm(request.POST, request.FILES)
        if form.is_valid():
            wisata = form.save(commit=False)
            wisata.penulis = request.user
            wisata.diperbarui_oleh = request.user
            wisata.save()
            messages.success(
                request,
                f'Wisata "{wisata.nama_wisata}" berhasil ditambahkan.',
            )
            return redirect(wisata.get_absolute_url())
        messages.error(request, 'Gagal menyimpan. Silakan periksa kembali isian form.')
    else:
        form = WisataForm()

    return render(request, 'wisata/form.html', {
        'form': form,
        'judul_halaman': 'Tambah Wisata Baru',
        'sub_judul': 'Bagikan destinasi favorit Anda kepada pengunjung Jelajah Solo.',
        'tombol_submit': 'Simpan Wisata',
        'form_action': None,
    })


@login_required
def edit_wisata(request, slug):
    wisata = get_object_or_404(Wisata, slug=slug)

    if not _bisa_ubah(request.user, wisata):
        messages.error(request, 'Anda tidak memiliki izin untuk mengubah wisata ini.')
        return redirect('wisata:detail', slug=slug)

    if request.method == 'POST':
        form = WisataForm(request.POST, request.FILES, instance=wisata)
        if form.is_valid():
            tersimpan = form.save(commit=False)
            tersimpan.diperbarui_oleh = request.user
            tersimpan.save()
            messages.success(
                request,
                f'Perubahan pada "{tersimpan.nama_wisata}" berhasil disimpan.',
            )
            return redirect(tersimpan.get_absolute_url())
        messages.error(request, 'Gagal menyimpan. Silakan periksa kembali isian form.')
    else:
        form = WisataForm(instance=wisata)

    return render(request, 'wisata/form.html', {
        'form': form,
        'wisata': wisata,
        'judul_halaman': 'Edit Wisata',
        'sub_judul': f'Perbarui informasi "{wisata.nama_wisata}".',
        'tombol_submit': 'Simpan Perubahan',
        'form_action': reverse('wisata:edit', kwargs={'slug': wisata.slug}),
    })


@login_required
def hapus_wisata(request, slug):
    wisata = get_object_or_404(Wisata, slug=slug)

    if not _bisa_ubah(request.user, wisata):
        messages.error(request, 'Anda tidak memiliki izin untuk menghapus wisata ini.')
        return redirect('wisata:detail', slug=slug)

    if request.method == 'POST':
        nama = wisata.nama_wisata
        wisata.delete()
        messages.success(request, f'Wisata "{nama}" berhasil dihapus.')
        return redirect('wisata:dashboard')

    return render(request, 'wisata/confirm_delete.html', {'wisata': wisata})


# ---------------------------------------------------------------------------
# Pencarian
# ---------------------------------------------------------------------------

def cari(request):
    kata_kunci = request.GET.get('q', '').strip()
    hasil = Wisata.objects.select_related('kategori', 'penulis')

    if kata_kunci:
        hasil = hasil.filter(
            Q(nama_wisata__icontains=kata_kunci)
            | Q(deskripsi__icontains=kata_kunci)
            | Q(alamat__icontains=kata_kunci)
            | Q(kecamatan__icontains=kata_kunci)
            | Q(fasilitas__icontains=kata_kunci)
            | Q(kategori__nama__icontains=kata_kunci)
        ).distinct()
    else:
        hasil = hasil.none()

    paginator = Paginator(hasil, 6)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'cari.html', {
        'kata_kunci': kata_kunci,
        'page_obj': page_obj,
        'wisata_list': page_obj.object_list,
        'jumlah_hasil': paginator.count,
    })


# ---------------------------------------------------------------------------
# Galeri
# ---------------------------------------------------------------------------

def galeri(request):
    form = GaleriForm()

    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, 'Silakan login terlebih dahulu untuk mengunggah foto.')
            return redirect('wisata:login')

        form = GaleriForm(request.POST, request.FILES)
        if form.is_valid():
            foto = form.save(commit=False)
            foto.pengunggah = request.user
            foto.save()
            messages.success(request, f'Foto "{foto.judul}" berhasil diunggah.')
            return redirect('wisata:galeri')
        messages.error(request, 'Gagal mengunggah foto. Periksa kembali isian form.')

    foto_list = Galeri.objects.select_related('pengunggah', 'wisata')
    paginator = Paginator(foto_list, 12)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'galeri.html', {
        'page_obj': page_obj,
        'foto_list': page_obj.object_list,
        'form': form,
        'total_foto': paginator.count,
    })


@login_required
@require_POST
def hapus_galeri(request, pk):
    foto = get_object_or_404(Galeri, pk=pk)
    if not _bisa_ubah(request.user, foto, 'pengunggah'):
        messages.error(request, 'Anda tidak memiliki izin untuk menghapus foto ini.')
    else:
        judul = foto.judul
        foto.delete()
        messages.success(request, f'Foto "{judul}" berhasil dihapus.')
    return redirect('wisata:galeri')


# ---------------------------------------------------------------------------
# Kontak
# ---------------------------------------------------------------------------

def kontak(request):
    if request.method == 'POST':
        form = KontakForm(request.POST)
        if form.is_valid():
            pesan = form.save()
            messages.success(
                request,
                f'Terima kasih {pesan.nama}! Pesan Anda sudah kami terima '
                'dan akan segera kami balas.',
            )
            return redirect('wisata:kontak')
        messages.error(request, 'Pesan gagal dikirim. Silakan periksa kembali isian form.')
    else:
        form = KontakForm()

    return render(request, 'kontak.html', {'form': form})


# ---------------------------------------------------------------------------
# Autentikasi & dashboard
# ---------------------------------------------------------------------------

def register(request):
    if request.user.is_authenticated:
        return redirect('wisata:dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            pengguna = form.save()
            login(request, pengguna)
            messages.success(
                request,
                'Selamat datang di Jelajah Solo! Akun Anda berhasil dibuat.',
            )
            return redirect('wisata:dashboard')
        messages.error(request, 'Pendaftaran gagal. Silakan periksa kembali isian form.')
    else:
        form = RegisterForm()

    return render(request, 'registration/register.html', {'form': form})


class JelajahLoginView(LoginView):
    template_name = 'registration/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(
            self.request,
            f'Selamat datang kembali, {form.get_user().username}!',
        )
        return super().form_valid(form)


class JelajahLogoutView(LogoutView):
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.info(request, 'Anda telah keluar. Sampai jumpa lagi!')
        return super().dispatch(request, *args, **kwargs)


@login_required
def dashboard(request):
    q = request.GET.get('q', '').strip()
    all_wisata_saya = Wisata.objects.filter(penulis=request.user)
    wisata_saya = all_wisata_saya.select_related('kategori')
    if q:
        wisata_saya = wisata_saya.filter(
            Q(nama_wisata__icontains=q) | Q(kecamatan__icontains=q)
        )

    pesan_qs = PesanKontak.objects.all() if request.user.is_superuser else PesanKontak.objects.none()

    return render(request, 'dashboard.html', {
        'wisata_saya': wisata_saya,
        'q': q,
        'total_wisata_saya': all_wisata_saya.count(),
        'total_unggulan_saya': all_wisata_saya.filter(is_unggulan=True).count(),
        'total_galeri_saya': Galeri.objects.filter(pengunggah=request.user).count(),
        'pesan_baru': pesan_qs.filter(sudah_dibaca=False).count() if request.user.is_superuser else 0,
        'pesan_terbaca': pesan_qs.filter(sudah_dibaca=True).count() if request.user.is_superuser else 0,
    })