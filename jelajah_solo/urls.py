"""
URL configuration for jelajah_solo project.

Semua rute aplikasi didelegasikan ke wisata.urls.
File media juga diekspos saat DEBUG = True agar gambar hasil upload tampil.
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('wisata.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
