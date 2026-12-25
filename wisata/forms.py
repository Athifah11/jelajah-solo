"""
Form-form ModelForm dengan gaya Bootstrap 5.

Semua widget secara otomatis diberi kelas Bootstrap agar tampilan konsisten
tanpa harus menuliskan atribut berulang di template.
"""

from pathlib import Path

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Galeri, PesanKontak, Wisata, Ulasan

ALLOWED_IMAGE_EXT = {'.jpg', '.jpeg', '.png', '.webp'}
MAX_IMAGE_BYTES = 2 * 1024 * 1024


def validate_image_upload(file_obj):
    if not file_obj or not hasattr(file_obj, 'name'):
        return file_obj
    ext = Path(file_obj.name).suffix.lower()
    if ext not in ALLOWED_IMAGE_EXT:
        raise forms.ValidationError('Format gambar harus JPG, JPEG, PNG, atau WEBP.')
    if hasattr(file_obj, 'size') and file_obj.size > MAX_IMAGE_BYTES:
        raise forms.ValidationError('Ukuran gambar maksimal 2 MB.')
    return file_obj


class BootstrapFormMixin:
    """Menambahkan kelas Bootstrap pada semua field form."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault('class', 'form-check-input')
            elif isinstance(widget, forms.SelectMultiple):
                widget.attrs.setdefault('class', 'form-select')
            elif isinstance(widget, forms.Select):
                widget.attrs.setdefault('class', 'form-select')
            elif isinstance(widget, forms.Textarea):
                widget.attrs.setdefault('class', 'form-control')
                widget.attrs.setdefault('rows', 4)
            else:
                widget.attrs.setdefault('class', 'form-control')


class WisataForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Wisata
        fields = [
            'nama_wisata', 'kategori', 'kecamatan', 'is_unggulan',
            'deskripsi', 'alamat', 'harga_tiket',
            'jam_operasional', 'fasilitas', 'foto', 'google_maps',
        ]
        widgets = {
            'deskripsi': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Ceritakan sejarah, daya tarik, dan pengalaman wisata di tempat ini...',
            }),
            'alamat': forms.Textarea(attrs={
                'rows': 2,
                'placeholder': 'Alamat lengkap beserta kecamatan dan kota',
            }),
            'fasilitas': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Contoh: parkir, toilet, museum, pemandu wisata, kios suvenir',
            }),
            'nama_wisata': forms.TextInput(attrs={
                'placeholder': 'Contoh: Keraton Surakarta Hadiningrat',
            }),
            'harga_tiket': forms.TextInput(attrs={
                'placeholder': 'Contoh: Rp 15.000 / Gratis',
            }),
            'jam_operasional': forms.TextInput(attrs={
                'placeholder': 'Contoh: Senin - Minggu, 08.00 - 17.00 WIB',
            }),
            'google_maps': forms.URLInput(attrs={
                'placeholder': 'https://www.google.com/maps/...',
            }),
        }
        help_texts = {
            'foto': 'Opsional. Format JPG/PNG/WEBP, maksimal 2 MB.',
            'google_maps': 'Opsional. Tempelkan tautan Google Maps lokasi wisata.',
            'is_unggulan': 'Centang jika destinasi ingin diprioritaskan di urutan atas.',
        }

    def clean_nama_wisata(self):
        nama = ' '.join(self.cleaned_data.get('nama_wisata', '').split())
        if len(nama) < 5:
            raise forms.ValidationError('Nama wisata terlalu singkat (minimal 5 karakter).')
        if nama.isdigit():
            raise forms.ValidationError('Nama wisata tidak boleh hanya berisi angka.')
        return nama

    def clean_fasilitas(self):
        raw = self.cleaned_data.get('fasilitas', '')
        items = [item.strip() for item in raw.split(',') if item.strip()]
        return ', '.join(dict.fromkeys(items))

    def clean_foto(self):
        return validate_image_upload(self.cleaned_data.get('foto'))

    def clean(self):
        cleaned = super().clean()
        nama = cleaned.get('nama_wisata')
        kecamatan = cleaned.get('kecamatan')
        if nama and kecamatan:
            qs = Wisata.objects.filter(nama_wisata__iexact=nama, kecamatan=kecamatan)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError(
                    'Destinasi dengan nama yang sama sudah ada di kecamatan ini.'
                )
        return cleaned


class GaleriForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Galeri
        fields = ['wisata', 'judul', 'keterangan', 'gambar']
        widgets = {
            'judul': forms.TextInput(attrs={'placeholder': 'Judul foto'}),
            'keterangan': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Ceritakan sedikit tentang foto ini...',
            }),
        }
        help_texts = {
            'wisata': 'Opsional. Pilih destinasi jika foto ini terkait wisata tertentu.',
            'gambar': 'Format JPG/PNG/WEBP, maksimal 2 MB.',
        }

    def clean_gambar(self):
        return validate_image_upload(self.cleaned_data.get('gambar'))


class KontakForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = PesanKontak
        fields = ['nama', 'email', 'subjek', 'pesan']
        widgets = {
            'nama': forms.TextInput(attrs={'placeholder': 'Nama lengkap Anda'}),
            'email': forms.EmailInput(attrs={'placeholder': 'nama@email.com'}),
            'subjek': forms.TextInput(attrs={'placeholder': 'Subjek pesan'}),
            'pesan': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Tulis pesan, pertanyaan, atau masukan Anda di sini...',
            }),
        }


class LoginForm(BootstrapFormMixin, AuthenticationForm):
    pass


class RegisterForm(BootstrapFormMixin, UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = (
            'username', 'first_name', 'last_name',
            'email', 'password1', 'password2',
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].help_text = 'Boleh memakai spasi.'

    def _get_validation_exclusions(self):
        # Lewati aturan bawaan Django yang menolak spasi pada nama pengguna.
        # Cek nama yang sudah dipakai tetap dilakukan oleh UserCreationForm.
        exclude = super()._get_validation_exclusions()
        exclude.add('username')
        return exclude

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if email and User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Email ini sudah terdaftar. Silakan gunakan email lain.')
        return email


class UlasanForm(BootstrapFormMixin, forms.ModelForm):
    rating = forms.TypedChoiceField(
        choices=[
            (5, '★★★★★ - Sangat Baik'),
            (4, '★★★★ - Baik'),
            (3, '★★★ - Cukup'),
            (2, '★★ - Kurang'),
            (1, '★ - Sangat Kurang'),
        ],
        coerce=int,
        label='Rating',
    )

    class Meta:
        model = Ulasan
        fields = ['rating', 'komentar']
        widgets = {
            'komentar': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Bagaimana pengalaman kamu mengunjungi tempat ini?',
            }),
        }