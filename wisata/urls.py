"""Rute-url untuk aplikasi wisata (namespace: wisata)."""

from django.urls import path

from . import views

app_name = 'wisata'

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),

    # Direktori & CRUD wisata -- "tambah" sengaja sebelum "<slug:slug>"
    path('wisata/', views.daftar_wisata, name='daftar'),
    path('wisata/tambah/', views.tambah_wisata, name='tambah'),
    path('wisata/<slug:slug>/', views.detail_wisata, name='detail'),
    path('wisata/<slug:slug>/edit/', views.edit_wisata, name='edit'),
    path('wisata/<slug:slug>/hapus/', views.hapus_wisata, name='hapus'),

    path('cari/', views.cari, name='cari'),

    path('galeri/', views.galeri, name='galeri'),
    path('galeri/<int:pk>/hapus/', views.hapus_galeri, name='galeri_hapus'),

    path('kontak/', views.kontak, name='kontak'),

    # Autentikasi
    path('register/', views.register, name='register'),
    path('login/', views.JelajahLoginView.as_view(), name='login'),
    path('logout/', views.JelajahLogoutView.as_view(), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
]
