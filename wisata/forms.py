
"""
Form-form ModelForm dengan gaya Bootstrap 5.

Semua widget secara otomatis diberi kelas Bootstrap agar tampilan konsisten
tanpa harus menuliskan atribut berulang di template.
"""

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Galeri, PesanKontak, Wisata, Ulasan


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
            'nama_wisata', 'kategori', 'kecamatan',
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
                'placeholder': 'Contoh: parkir, toilet, museum, pemandu wisata, kiosk suvenir',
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
            'foto': 'Opsional. Jika kosong, akan ditampilkan placeholder otomatis.',
            'google_maps': 'Opsional. Tempelkan tautan Google Maps lokasi wisata.',
        }

    def clean_nama_wisata(self):
        nama = self.cleaned_data.get('nama_wisata', '').strip()
        if len(nama) < 5:
            raise forms.ValidationError('Nama wisata terlalu singkat (minimal 5 karakter).')
        return nama


class GaleriForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Galeri
        fields = ['judul', 'keterangan', 'gambar']
        widgets = {
            'judul': forms.TextInput(attrs={'placeholder': 'Judul foto'}),
            'keterangan': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Ceritakan sedikit tentang foto ini...',
            }),
        }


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

    def clean_email(self):
        email = self.cleaned_data.get('email')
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
